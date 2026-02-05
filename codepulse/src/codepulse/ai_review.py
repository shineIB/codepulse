"""
AI-powered code review using Google Gemini.
"""
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

# Optional Gemini import
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


@dataclass
class ReviewResult:
    """Result of AI code review."""
    summary: str
    issues: List[Dict]
    suggestions: List[str]
    score: int  # 1-10
    strengths: List[str]
    focus_area: Optional[str] = None


class AIReviewer:
    """AI-powered code reviewer using Google Gemini."""
    
    def __init__(self):
        self.api_key = os.environ.get("GOOGLE_API_KEY", "")
        self.model = None
        
        if GEMINI_AVAILABLE and self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
    
    @property
    def is_available(self) -> bool:
        """Check if AI review is available."""
        return self.model is not None
    
    def review_project(
        self,
        path: Path,
        stats: Any,
        focus: Optional[str] = None
    ) -> Dict[str, Any]:
        """Review entire project and provide suggestions."""
        if not self.is_available:
            return self._mock_review(stats, focus)
        
        try:
            # Build context from project stats
            context = self._build_project_context(path, stats)
            
            focus_instruction = ""
            if focus:
                focus_instruction = f"\n\nFocus especially on: {focus}"
            
            prompt = f"""You are an expert code reviewer. Analyze this project and provide actionable feedback.

PROJECT ANALYSIS:
{context}
{focus_instruction}

Provide your review in this exact format:

SUMMARY:
(2-3 sentences about overall code quality)

SCORE: X/10

STRENGTHS:
- strength 1
- strength 2
- strength 3

ISSUES:
- [SEVERITY] issue description | file or location | suggestion
- [SEVERITY] issue description | file or location | suggestion
(SEVERITY can be: CRITICAL, HIGH, MEDIUM, LOW)

TOP SUGGESTIONS:
1. First improvement suggestion
2. Second improvement suggestion
3. Third improvement suggestion

Be specific, actionable, and constructive. Focus on real improvements, not nitpicks."""

            response = self.model.generate_content(prompt)
            return self._parse_review_response(response.text, focus)
            
        except Exception as e:
            print(f"AI review error: {e}")
            return self._mock_review(stats, focus)
    
    def review_file(
        self,
        file_path: Path,
        focus: Optional[str] = None
    ) -> Dict[str, Any]:
        """Review a single file."""
        if not self.is_available:
            return self._mock_file_review(file_path, focus)
        
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            # Truncate if too long
            if len(content) > 10000:
                content = content[:10000] + "\n\n... (truncated)"
            
            focus_instruction = ""
            if focus:
                focus_instruction = f"\n\nFocus especially on: {focus}"
            
            prompt = f"""You are an expert code reviewer. Review this code file and provide feedback.

FILE: {file_path.name}

```
{content}
```
{focus_instruction}

Provide your review in this exact format:

SUMMARY:
(2-3 sentences about the code quality)

SCORE: X/10

ISSUES:
- [LINE X] [SEVERITY] description | suggestion
- [LINE X] [SEVERITY] description | suggestion

SUGGESTIONS:
1. First improvement
2. Second improvement
3. Third improvement

Be specific with line numbers when possible. Focus on real issues, not style nitpicks."""

            response = self.model.generate_content(prompt)
            return self._parse_file_review_response(response.text, file_path.name, focus)
            
        except Exception as e:
            print(f"AI file review error: {e}")
            return self._mock_file_review(file_path, focus)
    
    def _build_project_context(self, path: Path, stats: Any) -> str:
        """Build context string from project stats."""
        lines = [
            f"Project: {stats.name}",
            f"Total Files: {stats.total_files}",
            f"Total Lines: {stats.total_lines} ({stats.code_lines} code, {stats.comment_lines} comments, {stats.blank_lines} blank)",
            f"Functions: {stats.total_functions}",
            f"Classes: {stats.total_classes}",
            f"Complexity Score: {stats.complexity_score}/10",
            "",
            "Languages:",
        ]
        
        for lang, count in list(stats.languages.items())[:5]:
            lines.append(f"  - {lang}: {count} files")
        
        lines.append("")
        lines.append("Largest Files:")
        for f in stats.largest_files[:5]:
            lines.append(f"  - {f['path']}: {f['lines']} lines")
        
        # Add sample code from key files
        key_files = self._find_key_files(path)
        if key_files:
            lines.append("")
            lines.append("Key Files Sample:")
            for kf in key_files[:3]:
                try:
                    content = kf.read_text(encoding='utf-8', errors='ignore')[:1000]
                    lines.append(f"\n--- {kf.name} ---")
                    lines.append(content)
                    if len(content) >= 1000:
                        lines.append("... (truncated)")
                except Exception:
                    pass
        
        return "\n".join(lines)
    
    def _find_key_files(self, path: Path) -> List[Path]:
        """Find key files that represent the project."""
        key_files = []
        
        # Look for main entry points
        patterns = [
            "main.py", "app.py", "index.py", "__main__.py",
            "main.js", "index.js", "app.js",
            "main.ts", "index.ts", "app.ts",
            "Main.java", "App.java",
            "main.go", "main.rs",
        ]
        
        for pattern in patterns:
            matches = list(path.rglob(pattern))
            for m in matches[:1]:
                if "node_modules" not in str(m) and "venv" not in str(m):
                    key_files.append(m)
        
        return key_files[:5]
    
    def _parse_review_response(self, text: str, focus: Optional[str]) -> Dict[str, Any]:
        """Parse AI response into structured review."""
        result = {
            "summary": "",
            "score": 5,
            "strengths": [],
            "issues": [],
            "suggestions": [],
            "focus_area": focus,
            "raw_response": text,
        }
        
        lines = text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("SUMMARY:"):
                current_section = "summary"
                continue
            elif line.startswith("SCORE:"):
                try:
                    score_text = line.replace("SCORE:", "").strip()
                    result["score"] = int(score_text.split("/")[0].strip())
                except Exception:
                    pass
                current_section = None
                continue
            elif line.startswith("STRENGTHS:"):
                current_section = "strengths"
                continue
            elif line.startswith("ISSUES:"):
                current_section = "issues"
                continue
            elif line.startswith("TOP SUGGESTIONS:") or line.startswith("SUGGESTIONS:"):
                current_section = "suggestions"
                continue
            
            if not line:
                continue
            
            if current_section == "summary":
                result["summary"] += line + " "
            elif current_section == "strengths" and line.startswith("-"):
                result["strengths"].append(line[1:].strip())
            elif current_section == "issues" and line.startswith("-"):
                issue = self._parse_issue(line[1:].strip())
                if issue:
                    result["issues"].append(issue)
            elif current_section == "suggestions" and (line[0].isdigit() or line.startswith("-")):
                suggestion = line.lstrip("0123456789.-) ").strip()
                if suggestion:
                    result["suggestions"].append(suggestion)
        
        result["summary"] = result["summary"].strip()
        
        return result
    
    def _parse_issue(self, text: str) -> Optional[Dict]:
        """Parse an issue line into structured format."""
        severity = "medium"
        
        for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            if f"[{sev}]" in text:
                severity = sev.lower()
                text = text.replace(f"[{sev}]", "").strip()
                break
        
        parts = text.split("|")
        
        return {
            "severity": severity,
            "message": parts[0].strip() if parts else text,
            "location": parts[1].strip() if len(parts) > 1 else "",
            "suggestion": parts[2].strip() if len(parts) > 2 else "",
        }
    
    def _parse_file_review_response(self, text: str, filename: str, focus: Optional[str]) -> Dict[str, Any]:
        """Parse file review response."""
        result = self._parse_review_response(text, focus)
        result["file"] = filename
        return result
    
    def _mock_review(self, stats: Any, focus: Optional[str]) -> Dict[str, Any]:
        """Generate mock review when AI is not available."""
        issues = []
        suggestions = []
        score = 7
        
        # Generate feedback based on stats
        if stats.total_files > 0:
            avg_file_size = stats.code_lines / stats.total_files
            
            if avg_file_size > 300:
                issues.append({
                    "severity": "medium",
                    "message": f"Average file size is {avg_file_size:.0f} lines, consider splitting large files",
                    "location": "Multiple files",
                    "suggestion": "Break down files over 300 lines into smaller modules"
                })
                score -= 1
            
            if stats.complexity_score > 7:
                issues.append({
                    "severity": "high",
                    "message": f"High complexity score ({stats.complexity_score}/10)",
                    "location": "Project-wide",
                    "suggestion": "Refactor complex functions and reduce nesting"
                })
                score -= 1
            
            comment_ratio = stats.comment_lines / max(stats.code_lines, 1)
            if comment_ratio < 0.05:
                issues.append({
                    "severity": "low",
                    "message": "Low comment ratio in codebase",
                    "location": "Project-wide",
                    "suggestion": "Add documentation for complex functions and modules"
                })
        
        for f in stats.largest_files[:3]:
            if f["lines"] > 400:
                issues.append({
                    "severity": "medium",
                    "message": f"Large file with {f['lines']} lines",
                    "location": f["path"],
                    "suggestion": "Consider splitting into smaller modules"
                })
        
        # Generic suggestions
        suggestions = [
            "Add unit tests for critical business logic",
            "Consider adding type hints for better code documentation",
            "Implement error handling for edge cases",
            "Review and update dependencies regularly",
        ]
        
        return {
            "summary": f"Project contains {stats.total_files} files with {stats.code_lines} lines of code. "
                      f"Complexity score: {stats.complexity_score}/10. "
                      f"{'Consider refactoring large files and reducing complexity.' if stats.complexity_score > 6 else 'Code structure looks reasonable.'}",
            "score": max(1, min(10, score)),
            "strengths": [
                f"Well-organized with {len(stats.languages)} language(s)",
                f"Contains {stats.total_functions} functions and {stats.total_classes} classes",
                "Proper project structure detected",
            ],
            "issues": issues,
            "suggestions": suggestions,
            "focus_area": focus,
            "note": "Connect GOOGLE_API_KEY for AI-powered analysis",
        }
    
    def _mock_file_review(self, file_path: Path, focus: Optional[str]) -> Dict[str, Any]:
        """Generate mock file review."""
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            lines = content.splitlines()
            loc = len(lines)
        except Exception:
            loc = 0
        
        return {
            "summary": f"File contains {loc} lines. Connect GOOGLE_API_KEY for detailed AI analysis.",
            "score": 7,
            "file": file_path.name,
            "strengths": ["File analyzed successfully"],
            "issues": [],
            "suggestions": [
                "Add docstrings to functions",
                "Consider adding type hints",
                "Add error handling where appropriate"
            ],
            "focus_area": focus,
            "note": "Connect GOOGLE_API_KEY for AI-powered analysis",
        }
