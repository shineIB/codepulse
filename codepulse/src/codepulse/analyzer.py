"""
Code analyzer - scans codebase and extracts statistics.
"""
import ast
import os
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from collections import defaultdict
import json


@dataclass
class FileStats:
    """Statistics for a single file."""
    path: str
    language: str
    lines_total: int = 0
    lines_code: int = 0
    lines_comment: int = 0
    lines_blank: int = 0
    functions: int = 0
    classes: int = 0
    imports: int = 0
    complexity: float = 0.0


@dataclass
class ProjectStats:
    """Statistics for entire project."""
    name: str
    path: str
    total_files: int = 0
    total_lines: int = 0
    code_lines: int = 0
    comment_lines: int = 0
    blank_lines: int = 0
    total_functions: int = 0
    total_classes: int = 0
    languages: Dict[str, int] = field(default_factory=dict)
    files: List[FileStats] = field(default_factory=list)
    complexity_score: float = 0.0
    largest_files: List[Dict] = field(default_factory=list)
    structure: Dict = field(default_factory=dict)


class CodeAnalyzer:
    """Analyzes codebase and extracts statistics."""
    
    LANGUAGE_EXTENSIONS = {
        ".py": "Python",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".jsx": "JavaScript",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".h": "C/C++ Header",
        ".hpp": "C++ Header",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".scala": "Scala",
        ".r": "R",
        ".sql": "SQL",
        ".html": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sass": "Sass",
        ".less": "Less",
        ".json": "JSON",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".xml": "XML",
        ".md": "Markdown",
        ".sh": "Shell",
        ".bash": "Bash",
        ".zsh": "Zsh",
        ".ps1": "PowerShell",
        ".dockerfile": "Dockerfile",
    }
    
    EXCLUDE_DIRS = {
        "node_modules", "venv", ".venv", "env", ".env",
        "__pycache__", ".git", ".svn", ".hg",
        "dist", "build", ".next", ".nuxt",
        "vendor", "packages", ".idea", ".vscode",
        "coverage", ".pytest_cache", ".mypy_cache",
        "target", "bin", "obj", ".gradle",
    }
    
    EXCLUDE_FILES = {
        "package-lock.json", "yarn.lock", "poetry.lock",
        "Cargo.lock", "composer.lock", "Gemfile.lock",
    }
    
    COMMENT_PATTERNS = {
        "Python": (r'#.*$', r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\''),
        "JavaScript": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "TypeScript": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "Java": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "C++": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "C": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "Go": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "Rust": (r'//.*$', r'/\*[\s\S]*?\*/'),
        "Ruby": (r'#.*$', r'=begin[\s\S]*?=end'),
        "PHP": (r'//.*$|#.*$', r'/\*[\s\S]*?\*/'),
        "HTML": (None, r'<!--[\s\S]*?-->'),
        "CSS": (None, r'/\*[\s\S]*?\*/'),
        "Shell": (r'#.*$', None),
    }
    
    def __init__(self, path: Path):
        self.path = Path(path).resolve()
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from .codepulse.toml if exists."""
        config_path = self.path / ".codepulse.toml"
        if config_path.exists():
            try:
                import toml
                return toml.load(config_path)
            except Exception:
                pass
        return {}
    
    def analyze(self) -> ProjectStats:
        """Run full analysis on the project."""
        stats = ProjectStats(
            name=self.path.name,
            path=str(self.path)
        )
        
        languages = defaultdict(int)
        all_files = []
        
        for file_path in self._walk_files():
            file_stats = self._analyze_file(file_path)
            if file_stats:
                all_files.append(file_stats)
                languages[file_stats.language] += 1
                
                stats.total_lines += file_stats.lines_total
                stats.code_lines += file_stats.lines_code
                stats.comment_lines += file_stats.lines_comment
                stats.blank_lines += file_stats.lines_blank
                stats.total_functions += file_stats.functions
                stats.total_classes += file_stats.classes
        
        stats.total_files = len(all_files)
        stats.languages = dict(sorted(languages.items(), key=lambda x: -x[1]))
        stats.files = all_files
        
        # Calculate complexity score (simplified)
        if stats.total_files > 0:
            avg_file_size = stats.code_lines / stats.total_files
            func_ratio = stats.total_functions / max(stats.total_files, 1)
            
            # Score from 1-10 based on various factors
            size_score = min(avg_file_size / 50, 5)  # Larger files = higher complexity
            func_score = min(func_ratio / 5, 3)  # More functions per file = higher
            class_score = min(stats.total_classes / stats.total_files, 2) if stats.total_files > 0 else 0
            
            stats.complexity_score = round(size_score + func_score + class_score, 1)
        
        # Find largest files
        stats.largest_files = sorted(
            [{"path": f.path, "lines": f.lines_code, "language": f.language} for f in all_files],
            key=lambda x: -x["lines"]
        )[:10]
        
        # Build structure
        stats.structure = self._build_structure()
        
        return stats
    
    def _walk_files(self):
        """Walk through files, excluding configured directories."""
        exclude_dirs = self.EXCLUDE_DIRS.copy()
        if "analysis" in self.config and "exclude" in self.config["analysis"]:
            exclude_dirs.update(self.config["analysis"]["exclude"])
        
        for root, dirs, files in os.walk(self.path):
            # Modify dirs in-place to skip excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
            
            for file in files:
                if file in self.EXCLUDE_FILES:
                    continue
                if file.startswith('.'):
                    continue
                    
                file_path = Path(root) / file
                
                # Check file size
                max_size = self.config.get("analysis", {}).get("max_file_size", 1048576)
                try:
                    if file_path.stat().st_size > max_size:
                        continue
                except OSError:
                    continue
                
                yield file_path
    
    def _analyze_file(self, file_path: Path) -> Optional[FileStats]:
        """Analyze a single file."""
        ext = file_path.suffix.lower()
        
        # Handle special cases
        if file_path.name.lower() == "dockerfile":
            language = "Dockerfile"
        elif ext not in self.LANGUAGE_EXTENSIONS:
            return None
        else:
            language = self.LANGUAGE_EXTENSIONS[ext]
        
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None
        
        lines = content.splitlines()
        
        stats = FileStats(
            path=str(file_path.relative_to(self.path)),
            language=language,
            lines_total=len(lines)
        )
        
        # Count line types
        for line in lines:
            stripped = line.strip()
            if not stripped:
                stats.lines_blank += 1
            elif self._is_comment(stripped, language):
                stats.lines_comment += 1
            else:
                stats.lines_code += 1
        
        # Language-specific analysis
        if language == "Python":
            stats.functions, stats.classes, stats.imports = self._analyze_python(content)
        elif language in ("JavaScript", "TypeScript"):
            stats.functions, stats.classes, stats.imports = self._analyze_js(content)
        else:
            stats.functions = self._count_functions_generic(content, language)
        
        # Simple complexity based on nesting and conditionals
        stats.complexity = self._calculate_complexity(content, language)
        
        return stats
    
    def _is_comment(self, line: str, language: str) -> bool:
        """Check if a line is a comment."""
        patterns = self.COMMENT_PATTERNS.get(language, (None, None))
        single_line, _ = patterns
        
        if single_line:
            if re.match(single_line, line):
                return True
        
        # Simple check for common patterns
        if line.startswith("#") and language in ("Python", "Ruby", "Shell", "YAML"):
            return True
        if line.startswith("//") and language in ("JavaScript", "TypeScript", "Java", "C++", "C", "Go", "Rust"):
            return True
        if line.startswith("/*") or line.startswith("*"):
            return True
        if line.startswith("<!--"):
            return True
        
        return False
    
    def _analyze_python(self, content: str) -> tuple:
        """Analyze Python code using AST."""
        try:
            tree = ast.parse(content)
            
            functions = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)))
            classes = sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
            imports = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom)))
            
            return functions, classes, imports
        except SyntaxError:
            return 0, 0, 0
    
    def _analyze_js(self, content: str) -> tuple:
        """Analyze JavaScript/TypeScript code using regex."""
        # Function patterns
        func_patterns = [
            r'\bfunction\s+\w+\s*\(',
            r'\bconst\s+\w+\s*=\s*(?:async\s*)?\(',
            r'\blet\s+\w+\s*=\s*(?:async\s*)?\(',
            r'\bvar\s+\w+\s*=\s*(?:async\s*)?\(',
            r'\w+\s*:\s*(?:async\s*)?function\s*\(',
            r'\w+\s*\([^)]*\)\s*{',
            r'=>\s*{',
        ]
        
        functions = 0
        for pattern in func_patterns:
            functions += len(re.findall(pattern, content))
        
        # Class pattern
        classes = len(re.findall(r'\bclass\s+\w+', content))
        
        # Import pattern
        imports = len(re.findall(r'\b(?:import|require)\s*\(?\s*[\'"]', content))
        
        return functions, classes, imports
    
    def _count_functions_generic(self, content: str, language: str) -> int:
        """Count functions using generic patterns."""
        patterns = {
            "Java": r'\b(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+\w+\s*\([^)]*\)\s*(?:throws\s+\w+(?:\s*,\s*\w+)*)?\s*{',
            "C++": r'\b\w+(?:\s*<[^>]+>)?\s+\w+\s*\([^)]*\)\s*(?:const)?\s*{',
            "C": r'\b\w+\s+\w+\s*\([^)]*\)\s*{',
            "Go": r'\bfunc\s+(?:\([^)]+\)\s*)?\w+\s*\(',
            "Rust": r'\bfn\s+\w+\s*(?:<[^>]+>)?\s*\(',
            "Ruby": r'\bdef\s+\w+',
            "PHP": r'\bfunction\s+\w+\s*\(',
        }
        
        pattern = patterns.get(language)
        if pattern:
            return len(re.findall(pattern, content))
        return 0
    
    def _calculate_complexity(self, content: str, language: str) -> float:
        """Calculate cyclomatic complexity approximation."""
        complexity = 1.0
        
        # Count decision points
        decision_keywords = ['if', 'elif', 'else', 'for', 'while', 'case', 'catch', 'except', 'and', 'or', '&&', '||', '?']
        
        for keyword in decision_keywords:
            complexity += content.lower().count(f' {keyword} ') * 0.5
            complexity += content.lower().count(f' {keyword}(') * 0.5
        
        # Normalize
        lines = len(content.splitlines())
        if lines > 0:
            complexity = complexity / (lines / 100)
        
        return min(round(complexity, 2), 100.0)
    
    def _build_structure(self) -> Dict:
        """Build a tree structure of the project."""
        structure = {"name": self.path.name, "type": "directory", "children": []}
        
        def add_path(parts, current, is_file=False):
            if not parts:
                return
            
            name = parts[0]
            
            # Find or create child
            child = None
            for c in current.get("children", []):
                if c["name"] == name:
                    child = c
                    break
            
            if child is None:
                child = {
                    "name": name,
                    "type": "file" if is_file and len(parts) == 1 else "directory",
                    "children": [] if not (is_file and len(parts) == 1) else None
                }
                current.setdefault("children", []).append(child)
            
            if len(parts) > 1:
                add_path(parts[1:], child, is_file)
        
        for file_path in self._walk_files():
            rel_path = file_path.relative_to(self.path)
            add_path(list(rel_path.parts), structure, is_file=True)
        
        return structure
    
    def check_dependencies(self) -> Dict[str, Any]:
        """Check project dependencies."""
        deps = {
            "manager": None,
            "packages": [],
            "outdated": [],
            "vulnerable": [],
        }
        
        # Python - requirements.txt or pyproject.toml
        req_file = self.path / "requirements.txt"
        if req_file.exists():
            deps["manager"] = "pip"
            deps["packages"] = self._parse_requirements(req_file)
        
        pyproject = self.path / "pyproject.toml"
        if pyproject.exists():
            deps["manager"] = "pip/poetry"
            deps["packages"].extend(self._parse_pyproject(pyproject))
        
        # Node.js - package.json
        package_json = self.path / "package.json"
        if package_json.exists():
            deps["manager"] = "npm" if deps["manager"] is None else f"{deps['manager']}/npm"
            deps["packages"].extend(self._parse_package_json(package_json))
        
        return deps
    
    def _parse_requirements(self, path: Path) -> List[Dict]:
        """Parse requirements.txt."""
        packages = []
        try:
            for line in path.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    # Parse package==version or package>=version
                    match = re.match(r'([a-zA-Z0-9_-]+)(?:[=<>!]+)?([0-9.]*)?', line)
                    if match:
                        packages.append({
                            "name": match.group(1),
                            "version": match.group(2) or "latest",
                            "type": "python"
                        })
        except Exception:
            pass
        return packages
    
    def _parse_pyproject(self, path: Path) -> List[Dict]:
        """Parse pyproject.toml dependencies."""
        packages = []
        try:
            import toml
            data = toml.load(path)
            
            # Poetry format
            if "tool" in data and "poetry" in data["tool"]:
                for name, version in data["tool"]["poetry"].get("dependencies", {}).items():
                    if name != "python":
                        packages.append({"name": name, "version": str(version), "type": "python"})
            
            # PEP 621 format
            if "project" in data:
                for dep in data["project"].get("dependencies", []):
                    match = re.match(r'([a-zA-Z0-9_-]+)', dep)
                    if match:
                        packages.append({"name": match.group(1), "version": "specified", "type": "python"})
        except Exception:
            pass
        return packages
    
    def _parse_package_json(self, path: Path) -> List[Dict]:
        """Parse package.json dependencies."""
        packages = []
        try:
            data = json.loads(path.read_text())
            
            for dep_type in ["dependencies", "devDependencies"]:
                for name, version in data.get(dep_type, {}).items():
                    packages.append({
                        "name": name,
                        "version": version.lstrip("^~"),
                        "type": "node",
                        "dev": dep_type == "devDependencies"
                    })
        except Exception:
            pass
        return packages
