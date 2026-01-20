# 🚀 Git Auto Configuration Tool

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

Automate your Git configuration setup with a single command. This tool handles:
- ✅ Git global configuration (user.email, user.name)
- ✅ SSH key generation (ED25519)
- ✅ Automatic GitHub SSH key upload (via API or GitHub CLI)
- ✅ Manual setup instructions (if automatic fails)

---

## 📁 Repository Structure

```
git-auto-config/
│
├── 📄 README.md                 # You are here
├── 📄 requirements.txt          # Python dependencies
├── 📄 .gitignore               # Git ignore rules
│
├── 📂 docs/                     # 📖 Documentation
│   ├── GUIDE_FOR_DEVELOPERS.md  # Technical guide (with tokens)
│   ├── GUIDE_FOR_BEGINNERS.md   # Beginner-friendly guide
│   └── session_notes/           # Development session logs
│
├── 📂 src/                      # 🐍 Source Code
│   ├── __init__.py              # Package initializer
│   ├── git_auto_config.py       # Developer version (uses tokens)
│   └── easy_git_setup.py        # Beginner version (uses GitHub CLI)
│
├── 📂 scripts/                  # 🚀 Launcher Scripts
│   ├── CLICK_ME_TO_SETUP.bat    # Windows double-click launcher
│   ├── EASY_SETUP.ps1           # PowerShell launcher for beginners
│   └── git_auto_config.ps1      # PowerShell wrapper for developers
│
├── 📂 config/                   # ⚙️ Configuration Templates
│   └── git_config.example.json  # Example configuration file
│
└── 📂 utils/                    # 🔧 Utility Scripts
    └── add_ssh_to_github.py     # Standalone SSH key uploader
```

---

## 🎯 Quick Start

### For Beginners (No Technical Knowledge Required)

**Just double-click to run!** No tokens, no complicated steps.

1. **Install prerequisites:**
   - [Python](https://www.python.org/downloads/) (check "Add to PATH"!)
   - [GitHub CLI](https://cli.github.com/) (or run `winget install GitHub.cli`)

2. **Run the setup:**
   ```
   Double-click: scripts/CLICK_ME_TO_SETUP.bat
   ```

3. **Follow prompts** → Login to GitHub in browser → **Done!** 🎉

📖 **Full guide:** [docs/GUIDE_FOR_BEGINNERS.md](docs/GUIDE_FOR_BEGINNERS.md)

---

### For Developers (With GitHub Token)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run interactively:**
   ```bash
   python src/git_auto_config.py
   ```

3. **Or use config file:**
   ```bash
   cp config/git_config.example.json config/git_config.json
   # Edit config/git_config.json with your details
   python src/git_auto_config.py -c config/git_config.json
   ```

📖 **Full guide:** [docs/GUIDE_FOR_DEVELOPERS.md](docs/GUIDE_FOR_DEVELOPERS.md)

---

## 🔄 Two Setup Methods

| Method | Target User | Token Needed? | How It Works |
|--------|-------------|---------------|--------------|
| **Easy Setup** | Beginners | ❌ No | Uses GitHub CLI + browser login |
| **Developer Setup** | Developers | ✅ Yes | Uses GitHub API directly |

### Why Two Methods?

- **GitHub CLI method** (easy_git_setup.py): Just login via browser. No tokens!
- **API method** (git_auto_config.py): More control, supports automation/CI-CD

---

## 📋 Prerequisites

| Requirement | Beginner | Developer | Installation |
|-------------|----------|-----------|--------------|
| Python 3.7+ | ✅ | ✅ | [python.org](https://www.python.org/downloads/) |
| Git | ✅ | ✅ | [git-scm.com](https://git-scm.com/downloads) |
| GitHub CLI | ✅ | ❌ | `winget install GitHub.cli` |
| GitHub Token | ❌ | ✅ | [Create here](https://github.com/settings/tokens) |

---

## 📂 File Reference

### Which File Should I Use?

| You Are... | Use This | Run Command |
|------------|----------|-------------|
| **Complete beginner** | `scripts/CLICK_ME_TO_SETUP.bat` | Double-click |
| **Beginner (PowerShell)** | `scripts/EASY_SETUP.ps1` | Right-click → Run with PowerShell |
| **Developer (interactive)** | `src/git_auto_config.py` | `python src/git_auto_config.py` |
| **Developer (automated)** | `src/git_auto_config.py` | `python src/git_auto_config.py -c config/git_config.json -n` |
| **Just upload SSH key** | `utils/add_ssh_to_github.py` | `python utils/add_ssh_to_github.py` |

---

## ⚙️ Configuration

### Config File Format (`config/git_config.json`)

```json
{
  "email": "your.email@example.com",
  "name": "Your Name",
  "ssh_key_name": "id_ed25519_custom",
  "github_token": "ghp_your_token_here"
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `email` | ✅ | Your Git email (same as GitHub) |
| `name` | ✅ | Your display name |
| `ssh_key_name` | ❌ | Custom SSH key name (default: auto-generated) |
| `github_token` | ❌ | GitHub PAT with `admin:public_key` scope |

---

## 🔐 Security

- ✅ Tokens are **never saved** to config files
- ✅ SSH keys use **ED25519** (modern, secure algorithm)
- ✅ Hidden password input using `getpass`
- ✅ `.gitignore` prevents accidental token commits

---

## 🧪 Testing Your Setup

After setup, verify it works:

```bash
ssh -T git@github.com
```

Expected output:
```
Hi username! You've successfully authenticated, but GitHub does not provide shell access.
```

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [GUIDE_FOR_BEGINNERS.md](docs/GUIDE_FOR_BEGINNERS.md) | Step-by-step guide for non-technical users |
| [GUIDE_FOR_DEVELOPERS.md](docs/GUIDE_FOR_DEVELOPERS.md) | Technical documentation with API details |

---

## 🛠️ Development

### Running from Source

```bash
# Clone repository
git clone https://github.com/yourusername/git-auto-config.git
cd git-auto-config

# Install dependencies
pip install -r requirements.txt

# Run developer version
python src/git_auto_config.py

# Run beginner version
python src/easy_git_setup.py
```

### Project Commands

```bash
# Interactive setup (developer)
python src/git_auto_config.py

# Non-interactive setup (CI/CD)
python src/git_auto_config.py -c config/git_config.json --non-interactive

# Easy setup (beginner)
python src/easy_git_setup.py

# Standalone SSH key upload
python utils/add_ssh_to_github.py
```

---

## 📝 License

MIT License - See [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions welcome! Please feel free to submit issues or pull requests.

---

*Made with ❤️ for developers and beginners alike*
