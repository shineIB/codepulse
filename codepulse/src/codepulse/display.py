"""
Display module - beautiful terminal output using Rich.
"""
from typing import Dict, Any, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box


class Display:
    """Handles all terminal display with Rich."""
    
    def __init__(self, console: Console):
        self.console = console
    
    def header(self, title: str):
        """Display a header."""
        self.console.print()
        self.console.print(Panel(f"[bold white]{title}[/bold white]", style="bold magenta", box=box.DOUBLE))
        self.console.print()
    
    def status(self, message: str):
        self.console.print(f"[dim]⏳ {message}[/dim]")
    
    def success(self, message: str):
        self.console.print(f"[green]✓[/green] {message}")
    
    def warning(self, message: str):
        self.console.print(f"[yellow]⚠[/yellow] {message}")
    
    def error(self, message: str):
        self.console.print(f"[red]✗[/red] {message}")
    
    def show_stats(self, stats: Any):
        """Display project statistics."""
        self.console.print("\n[bold cyan]📊 STATISTICS[/bold cyan]\n")
        
        table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
        table.add_column("Metric", style="dim")
        table.add_column("Value", style="bold")
        
        table.add_row("📁 Files", str(stats.total_files))
        table.add_row("📝 Lines", f"{stats.total_lines:,} ({stats.code_lines:,} code, {stats.comment_lines:,} comments)")
        table.add_row("🔧 Functions", str(stats.total_functions))
        table.add_row("🏗️  Classes", str(stats.total_classes))
        table.add_row("📈 Complexity", f"{stats.complexity_score}/10")
        
        self.console.print(table)
        
        # Languages
        self.console.print("\n[bold]Languages:[/bold]")
        for lang, count in list(stats.languages.items())[:6]:
            bar_len = min(count * 2, 30)
            bar = "█" * bar_len
            self.console.print(f"  {lang:12} [cyan]{bar}[/cyan] {count}")
    
    def show_security(self, results: Dict, detailed: bool = False):
        """Display security scan results."""
        self.console.print("\n[bold cyan]🔐 SECURITY SCAN[/bold cyan]\n")
        
        # Summary
        table = Table(show_header=True, box=box.SIMPLE)
        table.add_column("Severity", style="bold")
        table.add_column("Count", justify="right")
        
        table.add_row("[red]Critical[/red]", str(results["critical"]))
        table.add_row("[yellow]High[/yellow]", str(results["high"]))
        table.add_row("[blue]Medium[/blue]", str(results["medium"]))
        table.add_row("[green]Low[/green]", str(results["low"]))
        
        self.console.print(table)
        
        # Findings
        if results.get("findings"):
            self.console.print("\n[bold]Findings:[/bold]")
            for f in results["findings"][:10]:
                sev_color = {"critical": "red", "high": "yellow", "medium": "blue", "low": "green"}.get(f["severity"], "white")
                self.console.print(f"  [{sev_color}]●[/{sev_color}] {f['message']}")
                self.console.print(f"    [dim]{f['file']}:{f.get('line', '?')}[/dim]")
                if detailed and f.get("suggestion"):
                    self.console.print(f"    [green]→ {f['suggestion']}[/green]")
    
    def show_dependencies(self, deps: Dict):
        """Display dependency information."""
        self.console.print("\n[bold cyan]📦 DEPENDENCIES[/bold cyan]\n")
        
        if not deps.get("packages"):
            self.console.print("  [dim]No dependencies found[/dim]")
            return
        
        self.console.print(f"  Package Manager: [bold]{deps.get('manager', 'Unknown')}[/bold]")
        self.console.print(f"  Total Packages: [bold]{len(deps['packages'])}[/bold]")
        
        if deps.get("outdated"):
            self.console.print(f"  [yellow]Outdated: {len(deps['outdated'])}[/yellow]")
        if deps.get("vulnerable"):
            self.console.print(f"  [red]Vulnerable: {len(deps['vulnerable'])}[/red]")
    
    def show_ai_review(self, results: Dict, detailed: bool = False):
        """Display AI code review results."""
        self.console.print("\n[bold cyan]🤖 AI CODE REVIEW[/bold cyan]\n")
        
        # Score
        score = results.get("score", 0)
        score_color = "green" if score >= 7 else "yellow" if score >= 5 else "red"
        self.console.print(f"  Score: [{score_color}][bold]{score}/10[/bold][/{score_color}]")
        
        # Summary
        if results.get("summary"):
            self.console.print(f"\n  [italic]{results['summary']}[/italic]")
        
        # Strengths
        if results.get("strengths"):
            self.console.print("\n  [bold green]Strengths:[/bold green]")
            for s in results["strengths"][:5]:
                self.console.print(f"    [green]✓[/green] {s}")
        
        # Issues
        if results.get("issues"):
            self.console.print("\n  [bold yellow]Issues:[/bold yellow]")
            for issue in results["issues"][:5]:
                sev = issue.get("severity", "medium")
                sev_color = {"critical": "red", "high": "yellow", "medium": "blue", "low": "dim"}.get(sev, "white")
                self.console.print(f"    [{sev_color}]●[/{sev_color}] {issue.get('message', '')}")
        
        # Suggestions
        if results.get("suggestions"):
            self.console.print("\n  [bold blue]Suggestions:[/bold blue]")
            for i, s in enumerate(results["suggestions"][:5], 1):
                self.console.print(f"    {i}. {s}")
        
        if results.get("note"):
            self.console.print(f"\n  [dim]ℹ {results['note']}[/dim]")
    
    def show_summary(self, stats: Any, security: Optional[Dict], ai: Optional[Dict]):
        """Display final summary."""
        self.console.print("\n" + "═" * 50)
        self.console.print("[bold]📋 SUMMARY[/bold]\n")
        
        # Quick verdict
        issues = 0
        if security:
            issues = security.get("critical", 0) + security.get("high", 0)
        
        score = ai.get("score", 7) if ai else 7
        
        if issues == 0 and score >= 7:
            self.console.print("  [green]✓ Project looks healthy![/green]")
        elif issues > 0:
            self.console.print(f"  [yellow]⚠ Found {issues} security issues to address[/yellow]")
        else:
            self.console.print("  [blue]ℹ Review suggestions above for improvements[/blue]")
        
        self.console.print()
    
    def show_diff(self, stats1: Any, stats2: Any, name1: str, name2: str):
        """Display diff between two versions."""
        self.console.print("\n[bold cyan]📊 COMPARISON[/bold cyan]\n")
        
        table = Table(show_header=True, box=box.SIMPLE)
        table.add_column("Metric")
        table.add_column(name1, justify="right")
        table.add_column(name2, justify="right")
        table.add_column("Diff", justify="right")
        
        def diff_str(a, b):
            d = b - a
            if d > 0:
                return f"[green]+{d}[/green]"
            elif d < 0:
                return f"[red]{d}[/red]"
            return "[dim]0[/dim]"
        
        table.add_row("Files", str(stats1.total_files), str(stats2.total_files), diff_str(stats1.total_files, stats2.total_files))
        table.add_row("Lines", str(stats1.code_lines), str(stats2.code_lines), diff_str(stats1.code_lines, stats2.code_lines))
        table.add_row("Functions", str(stats1.total_functions), str(stats2.total_functions), diff_str(stats1.total_functions, stats2.total_functions))
        table.add_row("Classes", str(stats1.total_classes), str(stats2.total_classes), diff_str(stats1.total_classes, stats2.total_classes))
        
        self.console.print(table)
