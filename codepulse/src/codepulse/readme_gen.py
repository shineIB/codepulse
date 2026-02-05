"""
README generator - creates README.md from codebase analysis.
"""
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime


class ReadmeGenerator:
    """Generates README.md from project analysis."""
    
    TEMPLATES = {
        "standard": '''# {name}

{description}

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Usage](#usage)
- [License](#license)

## ✨ Features

{features}

## 🛠️ Tech Stack

{tech_stack}

## 🚀 Getting Started

### Prerequisites

{prerequisites}

### Installation

```bash
{installation}
```

### Running

```bash
{run_command}
```

## 📁 Project Structure

```
{structure}
```

## 📖 Usage

{usage}

## 📊 Stats

- **Files:** {total_files}
- **Lines of Code:** {code_lines}
- **Functions:** {total_functions}
- **Classes:** {total_classes}

## 📄 License

{license}

---

*Generated with [CodePulse](https://github.com/shineIB/codepulse) on {date}*
''',
        
        "minimal": '''# {name}

{description}

## Quick Start

```bash
{installation}
{run_command}
```

## Tech Stack

{tech_stack}

## Stats

{total_files} files | {code_lines} lines of code

---
*Generated with CodePulse*
''',
        
        "detailed": '''# {name}

> {description}

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

{description}

### Key Highlights

{features}

## 🛠️ Tech Stack

{tech_stack}

## 🏗️ Architecture

{architecture}

## 🚀 Getting Started

### Prerequisites

{prerequisites}

### Installation

```bash
# Clone the repository
git clone https://github.com/username/{name}.git
cd {name}

{installation}
```

### Configuration

{configuration}

### Running the Application

```bash
{run_command}
```

## 📁 Project Structure

```
{structure}
```

### Key Files

{key_files}

## 📖 API Reference

{api_reference}

## ⚙️ Configuration

{config_details}

## 🧪 Testing

```bash
{test_command}
```

## 🚢 Deployment

{deployment}

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📊 Project Stats

| Metric | Value |
|--------|-------|
| Total Files | {total_files} |
| Lines of Code | {code_lines} |
| Comments | {comment_lines} |
| Functions | {total_functions} |
| Classes | {total_classes} |
| Complexity | {complexity}/10 |

## 📄 License

This project is licensed under the {license} License.

---

*Generated with [CodePulse](https://github.com/shineIB/codepulse) on {date}*
'''
    }
    
    def __init__(self):
        pass
    
    def generate(
        self,
        path: Path,
        stats: Any,
        style: str = "standard"
    ) -> str:
        """Generate README from project analysis."""
        template = self.TEMPLATES.get(style, self.TEMPLATES["standard"])
        
        # Gather information
        info = self._gather_info(path, stats)
        
        # Fill template
        return template.format(**info)
    
    def _gather_info(self, path: Path, stats: Any) -> Dict[str, Any]:
        """Gather all information needed for README."""
        info = {
            "name": stats.name,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "total_files": stats.total_files,
            "code_lines": f"{stats.code_lines:,}",
            "comment_lines": f"{stats.comment_lines:,}",
            "total_functions": stats.total_functions,
            "total_classes": stats.total_classes,
            "complexity": stats.complexity_score,
        }
        
        # Description
        info["description"] = self._generate_description(path, stats)
        
        # Features
        info["features"] = self._generate_features(path, stats)
        
        # Tech stack
        info["tech_stack"] = self._generate_tech_stack(stats)
        
        # Prerequisites
        info["prerequisites"] = self._generate_prerequisites(stats)
        
        # Installation
        info["installation"] = self._generate_installation(path, stats)
        
        # Run command
        info["run_command"] = self._generate_run_command(path, stats)
        
        # Structure
        info["structure"] = self._generate_structure(stats)
        
        # Usage
        info["usage"] = self._generate_usage(path, stats)
        
        # License
        info["license"] = self._detect_license(path)
        
        # Additional for detailed template
        info["architecture"] = self._generate_architecture(stats)
        info["configuration"] = self._generate_configuration(path)
        info["key_files"] = self._generate_key_files(stats)
        info["api_reference"] = self._generate_api_reference(path)
        info["config_details"] = self._generate_config_details(path)
        info["test_command"] = self._generate_test_command(path, stats)
        info["deployment"] = self._generate_deployment(path, stats)
        
        return info
    
    def _generate_description(self, path: Path, stats: Any) -> str:
        """Generate project description."""
        # Try to read from existing README
        readme_path = path / "README.md"
        if readme_path.exists():
            try:
                content = readme_path.read_text()
                # Extract first paragraph after title
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if line.strip() and not line.startswith('#'):
                        return line.strip()
            except Exception:
                pass
        
        # Generate based on analysis
        main_lang = list(stats.languages.keys())[0] if stats.languages else "code"
        return f"A {main_lang} project with {stats.total_files} files and {stats.code_lines} lines of code."
    
    def _generate_features(self, path: Path, stats: Any) -> str:
        """Generate features list."""
        features = []
        
        if "Python" in stats.languages:
            if (path / "requirements.txt").exists() or (path / "pyproject.toml").exists():
                features.append("- 📦 Python package with dependency management")
        
        if "JavaScript" in stats.languages or "TypeScript" in stats.languages:
            if (path / "package.json").exists():
                features.append("- ⚡ Modern JavaScript/TypeScript project")
        
        if (path / "Dockerfile").exists() or (path / "docker-compose.yml").exists():
            features.append("- 🐳 Docker support for containerized deployment")
        
        if (path / "tests").exists() or (path / "test").exists():
            features.append("- ✅ Test suite included")
        
        if stats.total_classes > 5:
            features.append("- 🏗️ Object-oriented architecture")
        
        if stats.total_functions > 20:
            features.append("- 🔧 Modular design with reusable functions")
        
        if not features:
            features = [
                "- 📝 Well-structured codebase",
                "- 🚀 Ready for development",
            ]
        
        return "\n".join(features)
    
    def _generate_tech_stack(self, stats: Any) -> str:
        """Generate tech stack section."""
        lines = []
        
        for lang, count in list(stats.languages.items())[:6]:
            emoji = self._get_lang_emoji(lang)
            lines.append(f"- {emoji} **{lang}** ({count} files)")
        
        return "\n".join(lines) if lines else "- Code"
    
    def _get_lang_emoji(self, lang: str) -> str:
        """Get emoji for language."""
        emojis = {
            "Python": "🐍",
            "JavaScript": "📜",
            "TypeScript": "💎",
            "Java": "☕",
            "C++": "⚙️",
            "C": "🔧",
            "Go": "🐹",
            "Rust": "🦀",
            "Ruby": "💎",
            "PHP": "🐘",
            "HTML": "🌐",
            "CSS": "🎨",
            "SQL": "🗄️",
            "Shell": "🐚",
        }
        return emojis.get(lang, "📄")
    
    def _generate_prerequisites(self, stats: Any) -> str:
        """Generate prerequisites section."""
        prereqs = []
        
        if "Python" in stats.languages:
            prereqs.append("- Python 3.10+")
        if "JavaScript" in stats.languages or "TypeScript" in stats.languages:
            prereqs.append("- Node.js 18+")
        if "Java" in stats.languages:
            prereqs.append("- Java 17+")
        if "Go" in stats.languages:
            prereqs.append("- Go 1.21+")
        if "Rust" in stats.languages:
            prereqs.append("- Rust (latest stable)")
        
        return "\n".join(prereqs) if prereqs else "- See documentation"
    
    def _generate_installation(self, path: Path, stats: Any) -> str:
        """Generate installation commands."""
        commands = []
        
        if (path / "requirements.txt").exists():
            commands.append("pip install -r requirements.txt")
        elif (path / "pyproject.toml").exists():
            commands.append("pip install -e .")
        
        if (path / "package.json").exists():
            commands.append("npm install")
        
        if (path / "go.mod").exists():
            commands.append("go mod download")
        
        if (path / "Cargo.toml").exists():
            commands.append("cargo build")
        
        return "\n".join(commands) if commands else "# Install dependencies"
    
    def _generate_run_command(self, path: Path, stats: Any) -> str:
        """Generate run command."""
        if (path / "docker-compose.yml").exists():
            return "docker-compose up"
        
        if "Python" in stats.languages:
            if (path / "main.py").exists():
                return "python main.py"
            if (path / "app.py").exists():
                return "python app.py"
            if (path / "manage.py").exists():
                return "python manage.py runserver"
        
        if (path / "package.json").exists():
            return "npm start"
        
        return "# Run the application"
    
    def _generate_structure(self, stats: Any) -> str:
        """Generate directory structure."""
        def render_tree(node, prefix="", is_last=True):
            lines = []
            connector = "└── " if is_last else "├── "
            
            if node.get("name"):
                lines.append(f"{prefix}{connector}{node['name']}")
            
            children = node.get("children", [])
            if children:
                new_prefix = prefix + ("    " if is_last else "│   ")
                for i, child in enumerate(children[:15]):  # Limit to 15 items
                    lines.extend(render_tree(child, new_prefix, i == len(children) - 1))
                
                if len(children) > 15:
                    lines.append(f"{new_prefix}└── ... and {len(children) - 15} more")
            
            return lines
        
        if stats.structure:
            tree_lines = []
            tree_lines.append(stats.name + "/")
            for i, child in enumerate(stats.structure.get("children", [])[:15]):
                tree_lines.extend(render_tree(child, "", i == len(stats.structure.get("children", [])) - 1))
            return "\n".join(tree_lines)
        
        return f"{stats.name}/\n├── src/\n├── tests/\n└── README.md"
    
    def _generate_usage(self, path: Path, stats: Any) -> str:
        """Generate usage section."""
        return "See documentation for detailed usage instructions."
    
    def _detect_license(self, path: Path) -> str:
        """Detect license from LICENSE file."""
        for name in ["LICENSE", "LICENSE.md", "LICENSE.txt"]:
            license_path = path / name
            if license_path.exists():
                try:
                    content = license_path.read_text()[:500].lower()
                    if "mit" in content:
                        return "MIT"
                    elif "apache" in content:
                        return "Apache 2.0"
                    elif "gpl" in content:
                        return "GPL"
                    elif "bsd" in content:
                        return "BSD"
                except Exception:
                    pass
        return "MIT"
    
    def _generate_architecture(self, stats: Any) -> str:
        """Generate architecture section for detailed template."""
        return "See project structure for architecture overview."
    
    def _generate_configuration(self, path: Path) -> str:
        """Generate configuration section."""
        if (path / ".env.example").exists():
            return "Copy `.env.example` to `.env` and configure environment variables."
        return "Configure as needed."
    
    def _generate_key_files(self, stats: Any) -> str:
        """Generate key files section."""
        lines = []
        for f in stats.largest_files[:5]:
            lines.append(f"- `{f['path']}` - {f['lines']} lines")
        return "\n".join(lines) if lines else "See project structure."
    
    def _generate_api_reference(self, path: Path) -> str:
        """Generate API reference section."""
        return "See code documentation for API details."
    
    def _generate_config_details(self, path: Path) -> str:
        """Generate detailed configuration."""
        return "Environment variables and configuration options."
    
    def _generate_test_command(self, path: Path, stats: Any) -> str:
        """Generate test command."""
        if "Python" in stats.languages:
            if (path / "pytest.ini").exists() or (path / "tests").exists():
                return "pytest"
        if (path / "package.json").exists():
            return "npm test"
        return "# Run tests"
    
    def _generate_deployment(self, path: Path, stats: Any) -> str:
        """Generate deployment section."""
        if (path / "Dockerfile").exists():
            return "Build and deploy using Docker."
        return "See deployment documentation."
