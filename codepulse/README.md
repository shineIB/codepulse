# CodePulse 🔍

AI-powered codebase analyzer with security scanning and code review.

![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **📊 Code Statistics** — Lines, functions, classes, complexity score
- **🔐 Security Scanning** — Find hardcoded secrets, SQL injection, XSS risks
- **🤖 AI Code Review** — Get suggestions powered by Google Gemini
- **📄 README Generation** — Auto-generate documentation from code
- **📋 Reports** — Export to Markdown, PDF, or JSON

## Installation

```bash
pip install codepulse-cli
```

Or install from source:

```bash
git clone https://github.com/shineIB/codepulse.git
cd codepulse
pip install -e .
```

## Quick Start

```bash
# Full analysis
codepulse analyze ./my-project

# Security scan only
codepulse security ./my-project

# AI code review
codepulse review ./src/main.py

# Generate README
codepulse readme ./my-project

# Export PDF report
codepulse analyze ./my-project --export pdf
```

## Example Output

```
╔══════════════════════════════════════╗
║       CodePulse Analysis             ║
╚══════════════════════════════════════╝

📊 STATISTICS

  📁 Files        47
  📝 Lines        4,892 (3,241 code, 892 comments)
  🔧 Functions    156
  🏗️  Classes      23
  📈 Complexity   7.2/10

  Languages:
    Python       ████████████████ 32
    JavaScript   ████████ 12
    Config       ██ 3

🔐 SECURITY SCAN

  Severity   Count
  Critical   1
  High       2
  Medium     3

  ● Hardcoded API key found
    config.py:23
    → Move secrets to environment variables

🤖 AI CODE REVIEW

  Score: 7/10

  Strengths:
    ✓ Well-organized module structure
    ✓ Good separation of concerns
    ✓ Consistent naming conventions

  Issues:
    ● Consider splitting UserService class (380 lines)
    ● Missing error handling in db_connect()

  Suggestions:
    1. Add unit tests for critical business logic
    2. Implement input validation on API endpoints
    3. Add type hints for better documentation
```

## Configuration

Create `.codepulse.toml` in your project:

```toml
[analysis]
exclude = ["node_modules", "venv", ".git"]
max_file_size = 1048576

[security]
enabled = true
check_secrets = true
check_sql_injection = true

[ai]
enabled = true
# Set GOOGLE_API_KEY env var for AI features
```

## Commands

| Command | Description |
|---------|-------------|
| `analyze <path>` | Full analysis with stats, security, and AI review |
| `security <path>` | Security vulnerability scan |
| `review <path>` | AI-powered code review |
| `readme <path>` | Generate README.md |
| `diff <path1> <path2>` | Compare two codebases |
| `init` | Create configuration file |

### Options

```bash
codepulse analyze ./project --export pdf    # Export as PDF
codepulse analyze ./project --no-ai         # Skip AI review
codepulse analyze ./project --no-security   # Skip security scan
codepulse review ./file.py --focus security # Focus AI on security
codepulse readme ./project --style detailed # Detailed README
```

## AI Features

Set your Google API key for AI-powered features:

```bash
export GOOGLE_API_KEY=your-api-key
```

Get a key at: https://makersuite.google.com/app/apikey

Without the API key, CodePulse provides basic analysis with mock AI suggestions.

## Security Patterns Detected

- 🔑 Hardcoded secrets (API keys, passwords, tokens)
- 💉 SQL injection vulnerabilities
- 🌐 Cross-site scripting (XSS) risks
- 🖥️ Command injection patterns
- 📁 Path traversal vulnerabilities
- ⚙️ Insecure configurations

## Tech Stack

- **CLI Framework:** Typer
- **Terminal UI:** Rich
- **AI:** Google Gemini
- **Code Parsing:** Python AST

## License

MIT

---

Built by [Shine Ibrahim](https://github.com/shineIB)
