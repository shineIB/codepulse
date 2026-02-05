"""
CodePulse CLI - AI-powered codebase analyzer.

Usage:
    codepulse analyze ./my-project
    codepulse security ./my-project
    codepulse review ./src/main.py
    codepulse readme ./my-project
"""
import typer
from pathlib import Path
from typing import Optional
from rich.console import Console

from codepulse.analyzer import CodeAnalyzer
from codepulse.security import SecurityScanner
from codepulse.ai_review import AIReviewer
from codepulse.readme_gen import ReadmeGenerator
from codepulse.reporter import ReportGenerator
from codepulse.display import Display

app = typer.Typer(
    name="codepulse",
    help="🔍 AI-powered codebase analyzer with security scanning and code review",
    add_completion=False,
)
console = Console()


@app.command()
def analyze(
    path: Path = typer.Argument(..., help="Path to project directory"),
    export: Optional[str] = typer.Option(None, "--export", "-e", help="Export format: md, pdf, json"),
    ai: bool = typer.Option(True, "--ai/--no-ai", help="Include AI code review"),
    security: bool = typer.Option(True, "--security/--no-security", help="Include security scan"),
):
    """
    🔍 Full analysis: stats, security scan, AI review, and recommendations.
    """
    display = Display(console)
    display.header("CodePulse Analysis")
    
    if not path.exists():
        display.error(f"Path not found: {path}")
        raise typer.Exit(1)
    
    # Initialize components
    analyzer = CodeAnalyzer(path)
    scanner = SecurityScanner(path)
    reviewer = AIReviewer()
    reporter = ReportGenerator()
    
    # Run analysis
    display.status("Scanning codebase...")
    stats = analyzer.analyze()
    display.show_stats(stats)
    
    # Security scan
    security_results = None
    if security:
        display.status("Running security scan...")
        security_results = scanner.scan()
        display.show_security(security_results)
    
    # Dependency check
    display.status("Checking dependencies...")
    deps = analyzer.check_dependencies()
    display.show_dependencies(deps)
    
    # AI Review
    ai_results = None
    if ai:
        display.status("Running AI code review...")
        ai_results = reviewer.review_project(path, stats)
        display.show_ai_review(ai_results)
    
    # Summary
    display.show_summary(stats, security_results, ai_results)
    
    # Export if requested
    if export:
        report_data = {
            "stats": stats,
            "security": security_results,
            "ai_review": ai_results,
            "dependencies": deps,
        }
        output_path = reporter.generate(report_data, export, path.name)
        display.success(f"Report saved: {output_path}")


@app.command()
def security(
    path: Path = typer.Argument(..., help="Path to project directory"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed findings"),
):
    """
    🔐 Security scan: find vulnerabilities, secrets, and risky patterns.
    """
    display = Display(console)
    display.header("Security Scan")
    
    if not path.exists():
        display.error(f"Path not found: {path}")
        raise typer.Exit(1)
    
    scanner = SecurityScanner(path)
    
    display.status("Scanning for security issues...")
    results = scanner.scan(verbose=verbose)
    display.show_security(results, detailed=verbose)
    
    if results["critical"] > 0:
        display.error(f"Found {results['critical']} critical issues!")
        raise typer.Exit(1)
    elif results["warnings"] > 0:
        display.warning(f"Found {results['warnings']} warnings")
    else:
        display.success("No security issues found!")


@app.command()
def review(
    path: Path = typer.Argument(..., help="Path to file or directory"),
    focus: Optional[str] = typer.Option(None, "--focus", "-f", help="Focus area: performance, security, style, bugs"),
):
    """
    🤖 AI code review: get suggestions for improvements.
    """
    display = Display(console)
    display.header("AI Code Review")
    
    if not path.exists():
        display.error(f"Path not found: {path}")
        raise typer.Exit(1)
    
    reviewer = AIReviewer()
    
    display.status("Analyzing code with AI...")
    
    if path.is_file():
        results = reviewer.review_file(path, focus=focus)
    else:
        analyzer = CodeAnalyzer(path)
        stats = analyzer.analyze()
        results = reviewer.review_project(path, stats, focus=focus)
    
    display.show_ai_review(results, detailed=True)


@app.command()
def readme(
    path: Path = typer.Argument(..., help="Path to project directory"),
    output: Path = typer.Option(Path("README.md"), "--output", "-o", help="Output file path"),
    style: str = typer.Option("standard", "--style", "-s", help="Style: standard, minimal, detailed"),
):
    """
    📄 Generate README.md from codebase analysis.
    """
    display = Display(console)
    display.header("README Generator")
    
    if not path.exists():
        display.error(f"Path not found: {path}")
        raise typer.Exit(1)
    
    generator = ReadmeGenerator()
    analyzer = CodeAnalyzer(path)
    
    display.status("Analyzing project structure...")
    stats = analyzer.analyze()
    
    display.status("Generating README...")
    readme_content = generator.generate(path, stats, style=style)
    
    output.write_text(readme_content)
    display.success(f"README saved: {output}")


@app.command()
def diff(
    path1: Path = typer.Argument(..., help="First version path"),
    path2: Path = typer.Argument(..., help="Second version path"),
):
    """
    📊 Compare two versions of a codebase.
    """
    display = Display(console)
    display.header("Codebase Diff")
    
    analyzer1 = CodeAnalyzer(path1)
    analyzer2 = CodeAnalyzer(path2)
    
    display.status("Analyzing first version...")
    stats1 = analyzer1.analyze()
    
    display.status("Analyzing second version...")
    stats2 = analyzer2.analyze()
    
    display.show_diff(stats1, stats2, path1.name, path2.name)


@app.command()
def init():
    """
    ⚙️ Initialize CodePulse configuration in current directory.
    """
    display = Display(console)
    
    config_path = Path(".codepulse.toml")
    if config_path.exists():
        display.warning("Configuration already exists: .codepulse.toml")
        raise typer.Exit(0)
    
    config_content = '''# CodePulse Configuration
[analysis]
exclude = ["node_modules", "venv", ".git", "__pycache__", "dist", "build"]
max_file_size = 1048576  # 1MB

[security]
enabled = true
check_secrets = true
check_sql_injection = true
check_xss = true

[ai]
enabled = true
model = "gemini-pro"
# api_key = ""  # Or set GOOGLE_API_KEY env var

[output]
format = "rich"  # rich, plain, json
'''
    
    config_path.write_text(config_content)
    display.success("Created .codepulse.toml configuration file")


@app.callback()
def main():
    """
    🔍 CodePulse - AI-powered codebase analyzer
    
    Analyze code quality, find security issues, and get AI-powered suggestions.
    """
    pass


if __name__ == "__main__":
    app()
