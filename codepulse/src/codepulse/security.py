"""
Security scanner - finds vulnerabilities, secrets, and risky patterns.
"""
import re
from pathlib import Path
from typing import Dict, List, Any
from dataclasses import dataclass, field


@dataclass
class SecurityFinding:
    """A security issue found in the code."""
    severity: str  # critical, high, medium, low, info
    category: str  # secret, injection, xss, etc.
    file: str
    line: int
    code: str
    message: str
    suggestion: str


class SecurityScanner:
    """Scans codebase for security vulnerabilities."""
    
    # Patterns for detecting secrets
    SECRET_PATTERNS = [
        # API Keys
        (r'(?i)(api[_-]?key|apikey)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', "API Key", "critical"),
        (r'(?i)(secret[_-]?key|secretkey)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', "Secret Key", "critical"),
        
        # AWS
        (r'AKIA[0-9A-Z]{16}', "AWS Access Key", "critical"),
        (r'(?i)aws[_-]?secret[_-]?access[_-]?key\s*[=:]\s*["\']([a-zA-Z0-9/+=]{40})["\']', "AWS Secret Key", "critical"),
        
        # Database
        (r'(?i)(password|passwd|pwd)\s*[=:]\s*["\']([^"\']{8,})["\']', "Hardcoded Password", "critical"),
        (r'(?i)mongodb(\+srv)?://[^:]+:([^@]+)@', "MongoDB Connection String with Password", "critical"),
        (r'(?i)postgres://[^:]+:([^@]+)@', "PostgreSQL Connection String with Password", "critical"),
        (r'(?i)mysql://[^:]+:([^@]+)@', "MySQL Connection String with Password", "critical"),
        
        # Tokens
        (r'(?i)(auth[_-]?token|access[_-]?token|bearer)\s*[=:]\s*["\']([a-zA-Z0-9_\-\.]{20,})["\']', "Auth Token", "high"),
        (r'ghp_[a-zA-Z0-9]{36}', "GitHub Personal Access Token", "critical"),
        (r'github_pat_[a-zA-Z0-9]{22}_[a-zA-Z0-9]{59}', "GitHub Fine-grained Token", "critical"),
        (r'xox[baprs]-[0-9a-zA-Z\-]{10,}', "Slack Token", "critical"),
        
        # Private Keys
        (r'-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----', "Private Key", "critical"),
        (r'-----BEGIN PGP PRIVATE KEY BLOCK-----', "PGP Private Key", "critical"),
        
        # JWT
        (r'eyJ[a-zA-Z0-9_-]*\.eyJ[a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]*', "JWT Token", "medium"),
        
        # Generic secrets
        (r'(?i)(client[_-]?secret)\s*[=:]\s*["\']([a-zA-Z0-9_\-]{20,})["\']', "Client Secret", "high"),
    ]
    
    # SQL Injection patterns
    SQL_INJECTION_PATTERNS = [
        # String formatting in SQL
        (r'(?i)(execute|cursor\.execute|query)\s*\(\s*["\'][^"\']*%s[^"\']*["\']', "SQL Injection via string formatting", "high"),
        (r'(?i)(execute|cursor\.execute|query)\s*\(\s*f["\'][^"\']*{[^}]+}[^"\']*["\']', "SQL Injection via f-string", "critical"),
        (r'(?i)(execute|cursor\.execute|query)\s*\(\s*["\'][^"\']*\+\s*\w+\s*\+[^"\']*["\']', "SQL Injection via concatenation", "critical"),
        
        # Raw SQL in ORM
        (r'\.raw\s*\(\s*f["\']', "Raw SQL with f-string (Django/SQLAlchemy)", "high"),
        (r'\.raw\s*\(\s*["\'][^"\']*%', "Raw SQL with formatting (Django/SQLAlchemy)", "high"),
    ]
    
    # XSS patterns
    XSS_PATTERNS = [
        (r'innerHTML\s*=\s*[^;]+(?:input|request|params|query)', "Potential XSS via innerHTML", "high"),
        (r'document\.write\s*\([^)]*(?:input|request|params|query)', "Potential XSS via document.write", "high"),
        (r'\.html\s*\([^)]*(?:input|request|params|query)', "Potential XSS via jQuery .html()", "medium"),
        (r'\{\{[^}]*\|safe[^}]*\}\}', "Unescaped output in template (safe filter)", "medium"),
        (r'v-html\s*=', "Vue.js v-html directive (XSS risk)", "medium"),
        (r'dangerouslySetInnerHTML', "React dangerouslySetInnerHTML", "medium"),
    ]
    
    # Command Injection patterns
    COMMAND_INJECTION_PATTERNS = [
        (r'(?i)os\.system\s*\([^)]*(?:input|request|params|args)', "Command Injection via os.system", "critical"),
        (r'(?i)subprocess\.(?:call|run|Popen)\s*\([^)]*shell\s*=\s*True', "Shell=True with subprocess", "high"),
        (r'(?i)eval\s*\([^)]*(?:input|request|params)', "Code Injection via eval()", "critical"),
        (r'(?i)exec\s*\([^)]*(?:input|request|params)', "Code Injection via exec()", "critical"),
    ]
    
    # Path Traversal patterns
    PATH_TRAVERSAL_PATTERNS = [
        (r'open\s*\([^)]*(?:input|request|params|filename)', "Potential Path Traversal", "high"),
        (r'\.\./', "Directory traversal pattern", "info"),
    ]
    
    # Insecure configurations
    INSECURE_CONFIG_PATTERNS = [
        (r'(?i)debug\s*=\s*True', "Debug mode enabled", "medium"),
        (r'(?i)verify\s*=\s*False', "SSL verification disabled", "high"),
        (r'(?i)CORS.*allow.*\*', "CORS allows all origins", "medium"),
        (r'(?i)secure\s*=\s*False', "Insecure cookie setting", "medium"),
        (r'(?i)httponly\s*=\s*False', "HTTPOnly cookie disabled", "medium"),
    ]
    
    EXCLUDE_DIRS = {
        "node_modules", "venv", ".venv", "__pycache__", ".git",
        "dist", "build", "vendor", ".idea", ".vscode",
    }
    
    EXCLUDE_FILES = {
        "package-lock.json", "yarn.lock", "poetry.lock",
    }
    
    def __init__(self, path: Path):
        self.path = Path(path).resolve()
        self.findings: List[SecurityFinding] = []
    
    def scan(self, verbose: bool = False) -> Dict[str, Any]:
        """Run full security scan."""
        self.findings = []
        
        for file_path in self._walk_files():
            self._scan_file(file_path)
        
        # Categorize findings
        results = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0,
            "warnings": 0,
            "findings": [],
            "summary": {},
        }
        
        categories = {}
        for finding in self.findings:
            results[finding.severity] += 1
            categories[finding.category] = categories.get(finding.category, 0) + 1
            
            if verbose or finding.severity in ("critical", "high"):
                results["findings"].append({
                    "severity": finding.severity,
                    "category": finding.category,
                    "file": finding.file,
                    "line": finding.line,
                    "message": finding.message,
                    "suggestion": finding.suggestion,
                    "code": finding.code[:100] + "..." if len(finding.code) > 100 else finding.code,
                })
        
        results["warnings"] = results["critical"] + results["high"] + results["medium"]
        results["summary"] = categories
        
        return results
    
    def _walk_files(self):
        """Walk through scannable files."""
        import os
        
        for root, dirs, files in os.walk(self.path):
            dirs[:] = [d for d in dirs if d not in self.EXCLUDE_DIRS and not d.startswith('.')]
            
            for file in files:
                if file in self.EXCLUDE_FILES or file.startswith('.'):
                    continue
                
                file_path = Path(root) / file
                
                # Only scan text-like files
                ext = file_path.suffix.lower()
                if ext in ('.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.php', 
                          '.rb', '.go', '.rs', '.c', '.cpp', '.h', '.cs',
                          '.yaml', '.yml', '.json', '.xml', '.html', '.env',
                          '.sh', '.bash', '.sql', '.config', '.conf', '.ini'):
                    yield file_path
                elif file.lower() in ('dockerfile', '.env', '.env.local', '.env.development'):
                    yield file_path
    
    def _scan_file(self, file_path: Path):
        """Scan a single file for security issues."""
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            lines = content.splitlines()
        except Exception:
            return
        
        rel_path = str(file_path.relative_to(self.path))
        
        # Skip test files for some checks
        is_test = 'test' in rel_path.lower() or 'spec' in rel_path.lower()
        
        # Check each line
        for i, line in enumerate(lines, 1):
            # Skip comments (simple check)
            stripped = line.strip()
            if stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('*'):
                continue
            
            # Secret patterns
            for pattern, name, severity in self.SECRET_PATTERNS:
                if re.search(pattern, line):
                    # Skip if it looks like an example/placeholder
                    if any(x in line.lower() for x in ['example', 'placeholder', 'your-', 'xxx', 'change-me', '<your']):
                        continue
                    if is_test and severity != 'critical':
                        continue
                    
                    self.findings.append(SecurityFinding(
                        severity=severity,
                        category="Hardcoded Secret",
                        file=rel_path,
                        line=i,
                        code=line.strip(),
                        message=f"Potential {name} found",
                        suggestion="Move secrets to environment variables or a secure vault"
                    ))
            
            # SQL Injection
            for pattern, message, severity in self.SQL_INJECTION_PATTERNS:
                if re.search(pattern, line):
                    self.findings.append(SecurityFinding(
                        severity=severity,
                        category="SQL Injection",
                        file=rel_path,
                        line=i,
                        code=line.strip(),
                        message=message,
                        suggestion="Use parameterized queries instead of string formatting"
                    ))
            
            # XSS
            for pattern, message, severity in self.XSS_PATTERNS:
                if re.search(pattern, line):
                    self.findings.append(SecurityFinding(
                        severity=severity,
                        category="Cross-Site Scripting (XSS)",
                        file=rel_path,
                        line=i,
                        code=line.strip(),
                        message=message,
                        suggestion="Sanitize and escape user input before rendering"
                    ))
            
            # Command Injection
            for pattern, message, severity in self.COMMAND_INJECTION_PATTERNS:
                if re.search(pattern, line):
                    self.findings.append(SecurityFinding(
                        severity=severity,
                        category="Command Injection",
                        file=rel_path,
                        line=i,
                        code=line.strip(),
                        message=message,
                        suggestion="Avoid using shell=True and validate/sanitize input"
                    ))
            
            # Path Traversal
            for pattern, message, severity in self.PATH_TRAVERSAL_PATTERNS:
                if re.search(pattern, line):
                    if severity != 'info':  # Skip info level for ../ patterns
                        self.findings.append(SecurityFinding(
                            severity=severity,
                            category="Path Traversal",
                            file=rel_path,
                            line=i,
                            code=line.strip(),
                            message=message,
                            suggestion="Validate file paths and use secure path joining"
                        ))
            
            # Insecure Config
            for pattern, message, severity in self.INSECURE_CONFIG_PATTERNS:
                if re.search(pattern, line):
                    if is_test:
                        continue
                    self.findings.append(SecurityFinding(
                        severity=severity,
                        category="Insecure Configuration",
                        file=rel_path,
                        line=i,
                        code=line.strip(),
                        message=message,
                        suggestion="Review and secure configuration settings"
                    ))
        
        # Check .env files specifically
        if file_path.name.startswith('.env'):
            self._scan_env_file(file_path, rel_path)
    
    def _scan_env_file(self, file_path: Path, rel_path: str):
        """Special scanning for .env files."""
        try:
            content = file_path.read_text()
            lines = content.splitlines()
            
            for i, line in enumerate(lines, 1):
                if '=' in line and not line.strip().startswith('#'):
                    key, _, value = line.partition('=')
                    key = key.strip()
                    value = value.strip().strip('"\'')
                    
                    # Check if value looks like a real secret (not a placeholder)
                    if value and len(value) > 8:
                        if any(x in key.upper() for x in ['KEY', 'SECRET', 'PASSWORD', 'TOKEN', 'CREDENTIAL']):
                            if not any(x in value.lower() for x in ['your', 'example', 'change', 'xxx', 'placeholder']):
                                self.findings.append(SecurityFinding(
                                    severity="high",
                                    category="Exposed Secret",
                                    file=rel_path,
                                    line=i,
                                    code=f"{key}=***",
                                    message=f"Secret '{key}' found in .env file",
                                    suggestion="Ensure .env is in .gitignore and never committed"
                                ))
        except Exception:
            pass
