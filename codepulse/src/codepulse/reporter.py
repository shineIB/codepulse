"""
Report generator - exports analysis to MD, PDF, or JSON.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any


class ReportGenerator:
    """Generates reports in various formats."""
    
    def generate(
        self,
        data: Dict[str, Any],
        format: str,
        project_name: str
    ) -> Path:
        """Generate report in specified format."""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        
        if format == "json":
            return self._generate_json(data, project_name, timestamp)
        elif format == "pdf":
            return self._generate_pdf(data, project_name, timestamp)
        else:  # md
            return self._generate_markdown(data, project_name, timestamp)
    
    def _generate_json(
        self,
        data: Dict[str, Any],
        project_name: str,
        timestamp: str
    ) -> Path:
        """Generate JSON report."""
        output_path = Path(f"codepulse-report-{project_name}-{timestamp}.json")
        
        # Convert dataclasses to dicts if needed
        report_data = self._serialize_data(data)
        report_data["generated_at"] = datetime.now().isoformat()
        report_data["project"] = project_name
        
        with open(output_path, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return output_path
    
    def _generate_markdown(
        self,
        data: Dict[str, Any],
        project_name: str,
        timestamp: str
    ) -> Path:
        """Generate Markdown report."""
        output_path = Path(f"codepulse-report-{project_name}-{timestamp}.md")
        
        stats = data.get("stats")
        security = data.get("security")
        ai_review = data.get("ai_review")
        deps = data.get("dependencies")
        
        lines = [
            f"# CodePulse Analysis Report",
            f"",
            f"**Project:** {project_name}",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"---",
            f"",
            f"## 📊 Statistics",
            f"",
        ]
        
        if stats:
            lines.extend([
                f"| Metric | Value |",
                f"|--------|-------|",
                f"| Total Files | {stats.total_files} |",
                f"| Lines of Code | {stats.code_lines:,} |",
                f"| Comments | {stats.comment_lines:,} |",
                f"| Blank Lines | {stats.blank_lines:,} |",
                f"| Functions | {stats.total_functions} |",
                f"| Classes | {stats.total_classes} |",
                f"| Complexity Score | {stats.complexity_score}/10 |",
                f"",
                f"### Languages",
                f"",
            ])
            
            for lang, count in stats.languages.items():
                lines.append(f"- **{lang}**: {count} files")
            
            lines.extend([
                f"",
                f"### Largest Files",
                f"",
            ])
            
            for f in stats.largest_files[:10]:
                lines.append(f"- `{f['path']}`: {f['lines']} lines ({f['language']})")
        
        # Security section
        if security:
            lines.extend([
                f"",
                f"---",
                f"",
                f"## 🔐 Security Scan",
                f"",
                f"| Severity | Count |",
                f"|----------|-------|",
                f"| Critical | {security['critical']} |",
                f"| High | {security['high']} |",
                f"| Medium | {security['medium']} |",
                f"| Low | {security['low']} |",
                f"",
            ])
            
            if security.get("findings"):
                lines.extend([
                    f"### Findings",
                    f"",
                ])
                
                for finding in security["findings"]:
                    severity_emoji = {
                        "critical": "🔴",
                        "high": "🟠",
                        "medium": "🟡",
                        "low": "🟢",
                    }.get(finding["severity"], "⚪")
                    
                    lines.extend([
                        f"#### {severity_emoji} [{finding['severity'].upper()}] {finding['message']}",
                        f"",
                        f"- **File:** `{finding['file']}` (line {finding['line']})",
                        f"- **Category:** {finding['category']}",
                        f"- **Suggestion:** {finding['suggestion']}",
                        f"",
                    ])
        
        # AI Review section
        if ai_review:
            lines.extend([
                f"",
                f"---",
                f"",
                f"## 🤖 AI Code Review",
                f"",
                f"**Score:** {ai_review.get('score', 'N/A')}/10",
                f"",
                f"### Summary",
                f"",
                f"{ai_review.get('summary', 'No summary available.')}",
                f"",
            ])
            
            if ai_review.get("strengths"):
                lines.extend([
                    f"### Strengths",
                    f"",
                ])
                for s in ai_review["strengths"]:
                    lines.append(f"- ✅ {s}")
                lines.append("")
            
            if ai_review.get("issues"):
                lines.extend([
                    f"### Issues",
                    f"",
                ])
                for issue in ai_review["issues"]:
                    severity_emoji = {
                        "critical": "🔴",
                        "high": "🟠",
                        "medium": "🟡",
                        "low": "🟢",
                    }.get(issue.get("severity", "medium"), "⚪")
                    lines.append(f"- {severity_emoji} {issue.get('message', '')}")
                    if issue.get("location"):
                        lines.append(f"  - Location: `{issue['location']}`")
                    if issue.get("suggestion"):
                        lines.append(f"  - Suggestion: {issue['suggestion']}")
                lines.append("")
            
            if ai_review.get("suggestions"):
                lines.extend([
                    f"### Suggestions",
                    f"",
                ])
                for i, s in enumerate(ai_review["suggestions"], 1):
                    lines.append(f"{i}. {s}")
                lines.append("")
        
        # Dependencies section
        if deps and deps.get("packages"):
            lines.extend([
                f"",
                f"---",
                f"",
                f"## 📦 Dependencies",
                f"",
                f"**Package Manager:** {deps.get('manager', 'Unknown')}",
                f"",
                f"| Package | Version | Type |",
                f"|---------|---------|------|",
            ])
            
            for pkg in deps["packages"][:20]:
                lines.append(f"| {pkg['name']} | {pkg['version']} | {pkg['type']} |")
            
            if len(deps["packages"]) > 20:
                lines.append(f"| ... | {len(deps['packages']) - 20} more | ... |")
        
        lines.extend([
            f"",
            f"---",
            f"",
            f"*Generated by [CodePulse](https://github.com/shineIB/codepulse)*",
        ])
        
        output_path.write_text("\n".join(lines))
        return output_path
    
    def _generate_pdf(
        self,
        data: Dict[str, Any],
        project_name: str,
        timestamp: str
    ) -> Path:
        """Generate PDF report."""
        # First generate markdown
        md_path = self._generate_markdown(data, project_name, timestamp)
        md_content = md_path.read_text()
        
        output_path = Path(f"codepulse-report-{project_name}-{timestamp}.pdf")
        
        try:
            # Try to use weasyprint
            from weasyprint import HTML, CSS
            from markdown import markdown
            
            html_content = markdown(md_content, extensions=['tables', 'fenced_code'])
            
            # Add CSS styling
            styled_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        line-height: 1.6;
                        max-width: 800px;
                        margin: 0 auto;
                        padding: 40px;
                        color: #333;
                    }}
                    h1 {{ color: #1a1a2e; border-bottom: 2px solid #6366f1; padding-bottom: 10px; }}
                    h2 {{ color: #1a1a2e; margin-top: 30px; }}
                    h3 {{ color: #444; }}
                    table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                    th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                    th {{ background-color: #6366f1; color: white; }}
                    tr:nth-child(even) {{ background-color: #f9f9f9; }}
                    code {{ background-color: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: monospace; }}
                    pre {{ background-color: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
                    hr {{ border: none; border-top: 1px solid #eee; margin: 30px 0; }}
                    ul {{ margin: 10px 0; }}
                    li {{ margin: 5px 0; }}
                </style>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
            
            HTML(string=styled_html).write_pdf(str(output_path))
            md_path.unlink()  # Remove temp markdown
            
        except ImportError:
            # Fallback: just rename markdown to indicate PDF wasn't possible
            print("⚠️  WeasyPrint not available, generating Markdown instead")
            output_path = md_path
        except Exception as e:
            print(f"⚠️  PDF generation failed: {e}, generating Markdown instead")
            output_path = md_path
        
        return output_path
    
    def _serialize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Serialize data for JSON output."""
        result = {}
        
        for key, value in data.items():
            if value is None:
                result[key] = None
            elif hasattr(value, '__dict__'):
                # Convert dataclass to dict
                result[key] = self._dataclass_to_dict(value)
            elif isinstance(value, dict):
                result[key] = self._serialize_data(value)
            elif isinstance(value, list):
                result[key] = [
                    self._dataclass_to_dict(v) if hasattr(v, '__dict__') else v
                    for v in value
                ]
            else:
                result[key] = value
        
        return result
    
    def _dataclass_to_dict(self, obj: Any) -> Dict:
        """Convert dataclass to dict."""
        if hasattr(obj, '__dict__'):
            result = {}
            for key, value in obj.__dict__.items():
                if hasattr(value, '__dict__'):
                    result[key] = self._dataclass_to_dict(value)
                elif isinstance(value, list):
                    result[key] = [
                        self._dataclass_to_dict(v) if hasattr(v, '__dict__') else v
                        for v in value
                    ]
                else:
                    result[key] = value
            return result
        return obj
