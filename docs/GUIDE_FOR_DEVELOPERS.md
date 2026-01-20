# 🛠️ Git Auto Config - Developer Guide

A comprehensive guide for developers who want to automate Git configuration and SSH key setup using GitHub Personal Access Tokens.

---

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [File Structure](#file-structure)
4. [Installation](#installation)
5. [Usage Methods](#usage-methods)
6. [Program Flow](#program-flow)
7. [Architecture](#architecture)
8. [Configuration Options](#configuration-options)
9. [API Reference](#api-reference)
10. [Troubleshooting](#troubleshooting)
11. [Security Considerations](#security-considerations)

---

## Overview

**Git Auto Config** automates the following tasks:
- Configure Git global settings (`user.email`, `user.name`)
- Generate ED25519 SSH key pairs
- Upload SSH public key to GitHub via API
- Provide fallback manual instructions if API fails

### Why Use This?

| Manual Process | Automated |
|----------------|-----------|
| 5-10 minutes | < 1 minute |
| Multiple commands | Single script |
| Error-prone | Validated |
| Repetitive | Reusable config |

---

## Prerequisites

### Required

| Requirement | Version | Check Command |
|-------------|---------|---------------|
| Python | 3.7+ | `python --version` |
| Git | Any | `git --version` |
| OpenSSH | Any | `ssh-keygen` (should show usage) |
| pip | Any | `pip --version` |

### GitHub Personal Access Token (PAT)

You need a PAT with `admin:public_key` scope for automatic SSH key upload.

#### How to Create a PAT:

1. Go to [GitHub Settings → Developer Settings → Personal Access Tokens](https://github.com/settings/tokens)
2. Click **"Generate new token (classic)"**
3. Set expiration (recommend: 90 days)
4. Select scopes:
   - ✅ `admin:public_key` (required for SSH key upload)
5. Click **"Generate token"**
6. **Copy the token immediately** (you won't see it again!)

```
Token format: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
         or: github_pat_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## File Structure

### Files for Developers

```
git-auto-config/
├── src/
│   └── git_auto_config.py      # 🎯 MAIN SCRIPT - Use this!
├── scripts/
│   └── git_auto_config.ps1     # PowerShell wrapper (optional)
├── config/
│   └── git_config.example.json # Configuration template
├── utils/
│   └── add_ssh_to_github.py    # Standalone SSH uploader (utility)
├── requirements.txt            # Python dependencies
└── .gitignore                  # Ignores sensitive files
```

### Files for Non-Technical Users (ignore these)

```
├── src/
│   └── easy_git_setup.py       # Uses GitHub CLI (no token)
├── scripts/
│   ├── EASY_SETUP.ps1          # PowerShell launcher
│   └── CLICK_ME_TO_SETUP.bat   # Double-click launcher
```

### Which File to Use?

| Your Situation | Use This File |
|----------------|---------------|
| Developer with PAT | `python src/git_auto_config.py` |
| CI/CD automation | `python src/git_auto_config.py -n` |
| Quick SSH key upload only | `python utils/add_ssh_to_github.py` |
| PowerShell preference | `scripts/git_auto_config.ps1` |

---

## Installation

### 1. Clone/Download Repository

```bash
git clone https://github.com/yourusername/git-auto-config.git
cd git-auto-config
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `requests>=2.31.0` - For GitHub API calls

### 3. Verify Installation

```bash
python src/git_auto_config.py --help
```

Expected output:
```
usage: git_auto_config.py [-h] [-c CONFIG] [-n]

Automate Git configuration and SSH key setup

options:
  -h, --help            show this help message and exit
  -c, --config CONFIG   Path to configuration file (default: config/git_config.json)
  -n, --non-interactive Use config file only (fail if missing)
```

---

## Usage Methods

### Method 1: Interactive Mode (Recommended for First Run)

```bash
python src/git_auto_config.py
```

The script will prompt for:
1. Git email
2. Git name
3. SSH key name (default provided)
4. GitHub token (optional, hidden input)

### Method 2: Configuration File Mode

1. Create config file:
```bash
cp config/git_config.example.json config/git_config.json
```

2. Edit `git_config.json`:
```json
{
  "email": "your.email@example.com",
  "name": "Your Name",
  "ssh_key_name": "id_ed25519_custom",
  "github_token": "ghp_your_token_here"
}
```

3. Run with config:
```bash
python src/git_auto_config.py -c config/git_config.json
```

### Method 3: Non-Interactive Mode (CI/CD)

```bash
python src/git_auto_config.py -c config/git_config.json --non-interactive
```

**Fails if:**
- Config file doesn't exist
- Required fields missing

### Method 4: PowerShell Wrapper

```powershell
.\scripts\git_auto_config.ps1 -ConfigFile "config/git_config.json" -NonInteractive
```

---

## Program Flow

### State Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        START                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  1. CHECK PREREQUISITES                                         │
│     ├── Check Git installed      → FAIL: Exit with error       │
│     └── Check SSH available      → FAIL: Exit with error       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. LOAD CONFIGURATION                                          │
│     ├── Config file exists?                                     │
│     │   ├── YES: Load from file                                 │
│     │   └── NO: Get interactive input                           │
│     └── Validate required fields (email, name)                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. CONFIGURE GIT                                               │
│     ├── git config --global user.email "email"                  │
│     └── git config --global user.name "name"                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  4. GENERATE SSH KEY                                            │
│     ├── Key exists?                                             │
│     │   ├── YES: Ask to overwrite or use existing               │
│     │   └── NO: Generate new ED25519 key                        │
│     └── ssh-keygen -t ed25519 -C "email" -N "" -f "path"        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  5. ADD TO GITHUB                                               │
│     ├── Token provided?                                         │
│     │   ├── YES: Call GitHub API                                │
│     │   │   ├── 201: Success!                                   │
│     │   │   ├── 422: Key already exists                         │
│     │   │   ├── 403: Token missing scope                        │
│     │   │   └── Other: Show manual instructions                 │
│     │   └── NO: Show manual instructions                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  6. SAVE CONFIG & COMPLETE                                      │
│     ├── Save config (without token) to file                     │
│     └── Display next steps                                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         END                                     │
└─────────────────────────────────────────────────────────────────┘
```

### Execution Timeline

```
Time    Action                              Output
─────   ─────────────────────────────────   ──────────────────────────
0.0s    Start script                        🚀 Git Auto Configuration Tool
0.1s    Check Git                           ✅ Git is installed
0.2s    Check SSH                           ✅ SSH is available
0.3s    Load/Get config                     📂 Loaded configuration...
0.5s    Configure Git email                 ✅ Set git user.email: ...
0.6s    Configure Git name                  ✅ Set git user.name: ...
0.8s    Generate SSH key                    ✅ SSH key generated: ...
1.5s    Call GitHub API                     🌐 Adding SSH key to GitHub...
2.0s    API response                        ✅ SSH key successfully added!
2.1s    Save config                         💾 Configuration saved
2.2s    Complete                            ✅ Git configuration completed!
```

---

## Architecture

### File Call Hierarchy

```
┌────────────────────────────────────────────────────────────────┐
│                     USER ENTRY POINTS                          │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│   ┌─────────────────────┐     ┌─────────────────────┐         │
│   │ git_auto_config.ps1 │────▶│ git_auto_config.py  │         │
│   │   (PowerShell)      │     │   (Main Script)     │         │
│   └─────────────────────┘     └──────────┬──────────┘         │
│                                          │                     │
│                                          ▼                     │
│                               ┌──────────────────────┐         │
│                               │  External Commands   │         │
│                               ├──────────────────────┤         │
│                               │ • git config         │         │
│                               │ • ssh-keygen         │         │
│                               └──────────────────────┘         │
│                                          │                     │
│                                          ▼                     │
│                               ┌──────────────────────┐         │
│                               │   GitHub REST API    │         │
│                               │  POST /user/keys     │         │
│                               └──────────────────────┘         │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### Class Structure

```python
class GitAutoConfig:
    """Main automation class"""
    
    def __init__(config_file: str)
        # Initialize with config file path
    
    def check_prerequisites() -> bool
        # Verify Git and SSH are installed
    
    def load_config() -> Optional[Dict]
        # Load configuration from JSON file
    
    def get_user_input() -> Dict
        # Interactive prompts for configuration
    
    def configure_git(email: str, name: str) -> bool
        # Set Git global config
    
    def generate_ssh_key(email: str, key_name: str) -> Tuple[bool, Path]
        # Generate ED25519 SSH key pair
    
    def read_public_key(pub_key_path: Path) -> Optional[str]
        # Read public key content
    
    def add_key_to_github_api(token: str, key: str, title: str) -> bool
        # Upload key via GitHub API
    
    def display_manual_instructions(key: str, title: str)
        # Show manual setup steps
    
    def save_config(config: Dict)
        # Save config (excluding token)
    
    def run()
        # Main execution flow
```

---

## Configuration Options

### Config File Schema

```json
{
  "email": "string (required)",
  "name": "string (required)",
  "ssh_key_name": "string (optional, default: id_ed25519_{email_prefix})",
  "github_token": "string (optional, not saved)"
}
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--config` | `-c` | Config file path | `git_config.json` |
| `--non-interactive` | `-n` | Fail if config missing | `false` |
| `--help` | `-h` | Show help | - |

### Environment Variables

Currently none. All configuration via file or prompts.

---

## API Reference

### GitHub API Endpoint

```
POST https://api.github.com/user/keys
```

### Request Headers

```http
Authorization: token {github_pat}
Accept: application/vnd.github.v3+json
Content-Type: application/json
```

### Request Body

```json
{
  "title": "id_ed25519_username",
  "key": "ssh-ed25519 AAAAC3... email@example.com"
}
```

### Response Codes

| Code | Meaning | Action |
|------|---------|--------|
| 201 | Created | Success! |
| 401 | Unauthorized | Invalid token |
| 403 | Forbidden | Token missing `admin:public_key` scope |
| 422 | Unprocessable | Key already exists on GitHub |

---

## Troubleshooting

### Error: Token missing scope (403)

**Cause:** PAT doesn't have `admin:public_key` permission.

**Solution:**
1. Go to GitHub → Settings → Developer Settings → Tokens
2. Edit your token or create new one
3. Check `admin:public_key` scope
4. Regenerate and use new token

### Error: Key already exists (422)

**Cause:** Same SSH key already added to GitHub.

**Solution:**
- Use a different key name: `"ssh_key_name": "id_ed25519_new"`
- Or delete existing key from GitHub settings

### Error: UnicodeEncodeError (Windows)

**Cause:** Windows console doesn't support emoji characters.

**Solution:** Already fixed in script. If persists:
```powershell
$env:PYTHONIOENCODING = "utf-8"
python git_auto_config.py
```

### Error: SSH key generation failed

**Cause:** SSH directory permissions or existing key.

**Solution:**
```bash
# Check SSH directory exists
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# Remove existing key if needed
rm ~/.ssh/id_ed25519_keyname*
```

### Error: Connection timeout

**Cause:** Network issues or firewall.

**Solution:**
- Check internet connection
- Try: `curl https://api.github.com`
- Check corporate firewall/proxy settings

---

## Security Considerations

### Token Handling

| Practice | Implementation |
|----------|----------------|
| Never log tokens | ✅ Uses `getpass` for hidden input |
| Never save tokens | ✅ Excluded from saved config |
| Minimal scope | ✅ Only `admin:public_key` needed |

### SSH Key Security

| Practice | Implementation |
|----------|----------------|
| Strong algorithm | ✅ ED25519 (modern, secure) |
| Proper permissions | ✅ 700 for ~/.ssh directory |
| No passphrase | ⚠️ For automation (add manually for production) |

### Recommendations

1. **Use short-lived tokens** - Set expiration to 90 days max
2. **Rotate keys regularly** - Generate new SSH keys periodically
3. **Add passphrase for production** - Modify script or add manually:
   ```bash
   ssh-keygen -p -f ~/.ssh/id_ed25519_keyname
   ```
4. **Review GitHub SSH keys** - Periodically audit: https://github.com/settings/keys

---

## Quick Reference

### One-Liner (Interactive)

```bash
python src/git_auto_config.py
```

### One-Liner (Automated)

```bash
echo '{"email":"you@example.com","name":"Your Name","github_token":"ghp_xxx"}' > config/git_config.json && python src/git_auto_config.py -c config/git_config.json -n
```

### Verify Setup

```bash
ssh -T git@github.com
# Expected: Hi username! You've successfully authenticated...
```

---

## License

MIT License - See LICENSE file for details.

---

*Last updated: January 2026*
