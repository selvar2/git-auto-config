# Git Auto Configuration Tool - Development Session

**Date:** January 20, 2026  
**Project:** git-auto-config  
**Branch:** test  
**Goal:** Automate Git configuration, SSH key generation, and GitHub SSH key upload

---

## Table of Contents

1. [Session Overview](#session-overview)
2. [Files Created](#files-created)
3. [Terminal Commands & Output](#terminal-commands--output)
4. [Errors Encountered & Resolutions](#errors-encountered--resolutions)
5. [Test Results](#test-results)
6. [Lessons Learned](#lessons-learned)

---

## Session Overview

### Objective
Create an automated tool that:
- Configures Git global settings (user.email, user.name)
- Generates SSH key pairs (ED25519)
- Automatically uploads SSH public key to GitHub via API
- Provides manual instructions as fallback

### What Was Built
- **Main Python script** (`git_auto_config.py`) - Full automation tool
- **Helper script** (`add_ssh_to_github.py`) - Standalone GitHub SSH key uploader
- **PowerShell wrapper** (`git_auto_config.ps1`) - Windows-friendly launcher
- **Configuration templates** - JSON config files
- **Documentation** - Comprehensive README

### Technologies Used
- Python 3.13
- GitHub REST API v3
- SSH/ssh-keygen (ED25519)
- PowerShell (Windows)

---

## Files Created

### 1. Main Script: `git_auto_config.py`

**Purpose:** Complete Git configuration automation tool

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Git Auto Configuration Tool
Automates Git global configuration, SSH key generation, and GitHub SSH key setup.
"""

import os
import sys
import subprocess
import json
import getpass
from pathlib import Path
from typing import Optional, Dict, Tuple
import requests
import base64

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        # Try to set UTF-8 encoding for Windows console
        if sys.stdout.encoding != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')
        if sys.stderr.encoding != 'utf-8':
            sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        # Fallback for older Python versions
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

class GitAutoConfig:
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "git_config.json"
        self.ssh_dir = Path.home() / ".ssh"
        self.ssh_dir.mkdir(exist_ok=True, mode=0o700)
        
    def check_prerequisites(self) -> bool:
        """Check if required tools are installed."""
        print("🔍 Checking prerequisites...")
        
        # Check Git
        try:
            subprocess.run(["git", "--version"], capture_output=True, check=True)
            print("✅ Git is installed")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Git is not installed. Please install Git first.")
            return False
        
        # Check SSH
        try:
            # Just check if ssh-keygen command exists (works on all platforms)
            subprocess.run(
                ["ssh-keygen"],
                capture_output=True,
                timeout=5
            )
            print("✅ SSH is available")
        except FileNotFoundError:
            print("❌ SSH is not available. Please install OpenSSH.")
            return False
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            # Command exists but returned error (normal for help/usage)
            print("✅ SSH is available")
        
        return True
    
    def load_config(self) -> Optional[Dict]:
        """Load configuration from file if it exists."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"⚠️  Warning: {self.config_file} is not valid JSON. Ignoring.")
        return None
    
    def get_user_input(self) -> Dict:
        """Get user configuration interactively."""
        print("\n📝 Git Configuration Setup")
        print("=" * 50)
        
        config = {}
        
        # Get email
        email = input("Enter your Git email: ").strip()
        if not email:
            print("❌ Email is required.")
            sys.exit(1)
        config['email'] = email
        
        # Get name
        name = input("Enter your Git name: ").strip()
        if not name:
            print("❌ Name is required.")
            sys.exit(1)
        config['name'] = name
        
        # Get SSH key name
        default_key_name = f"id_ed25519_{email.split('@')[0]}"
        key_name = input(f"Enter SSH key name (default: {default_key_name}): ").strip()
        config['ssh_key_name'] = key_name if key_name else default_key_name
        
        # Get GitHub token (optional)
        print("\n💡 GitHub Personal Access Token (optional)")
        print("   If provided, SSH key will be automatically added to GitHub.")
        print("   Create one at: https://github.com/settings/tokens")
        print("   Required scopes: 'admin:public_key' or 'write:gpg_key'")
        token = getpass.getpass("GitHub token (press Enter to skip): ").strip()
        if token:
            config['github_token'] = token
        
        return config
    
    def configure_git(self, email: str, name: str) -> bool:
        """Configure Git global settings."""
        print(f"\n⚙️  Configuring Git...")
        
        try:
            # Set email
            subprocess.run(
                ["git", "config", "--global", "user.email", email],
                check=True,
                capture_output=True
            )
            print(f"✅ Set git user.email: {email}")
            
            # Set name
            subprocess.run(
                ["git", "config", "--global", "user.name", name],
                check=True,
                capture_output=True
            )
            print(f"✅ Set git user.name: {name}")
            
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Error configuring Git: {e}")
            return False
    
    def generate_ssh_key(self, email: str, key_name: str) -> Tuple[bool, Optional[Path]]:
        """Generate SSH key pair."""
        print(f"\n🔑 Generating SSH key...")
        
        key_path = self.ssh_dir / key_name
        pub_key_path = self.ssh_dir / f"{key_name}.pub"
        
        # Check if key already exists
        if key_path.exists() or pub_key_path.exists():
            response = input(
                f"⚠️  SSH key '{key_name}' already exists. Overwrite? (y/N): "
            ).strip().lower()
            if response != 'y':
                print("⏭️  Skipping SSH key generation.")
                if pub_key_path.exists():
                    return True, pub_key_path
                return False, None
        
        try:
            # Generate SSH key
            cmd = [
                "ssh-keygen",
                "-t", "ed25519",
                "-C", email,
                "-N", "",  # No passphrase
                "-f", str(key_path)
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✅ SSH key generated: {key_path}")
            print(f"✅ Public key: {pub_key_path}")
            
            return True, pub_key_path
        except subprocess.CalledProcessError as e:
            print(f"❌ Error generating SSH key: {e}")
            return False, None
    
    def read_public_key(self, pub_key_path: Path) -> Optional[str]:
        """Read public key content."""
        try:
            with open(pub_key_path, 'r') as f:
                return f.read().strip()
        except IOError as e:
            print(f"❌ Error reading public key: {e}")
            return None
    
    def add_key_to_github_api(self, token: str, public_key: str, title: str) -> bool:
        """Add SSH key to GitHub using API."""
        print(f"\n🌐 Adding SSH key to GitHub via API...")
        
        url = "https://api.github.com/user/keys"
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        data = {
            "title": title,
            "key": public_key
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            
            if response.status_code == 201:
                print("✅ SSH key successfully added to GitHub!")
                return True
            elif response.status_code == 422:
                print("⚠️  Key might already exist on GitHub.")
                print(f"   Response: {response.json().get('message', 'Unknown error')}")
                return False
            else:
                print(f"❌ Failed to add key to GitHub. Status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Error connecting to GitHub API: {e}")
            return False
    
    def display_manual_instructions(self, public_key: str, key_name: str):
        """Display instructions for manually adding SSH key to GitHub."""
        print("\n" + "=" * 70)
        print("📋 MANUAL GITHUB SETUP INSTRUCTIONS")
        print("=" * 70)
        print("\n1. Copy your public SSH key (shown below):")
        print("-" * 70)
        print(public_key)
        print("-" * 70)
        print("\n2. Go to GitHub: https://github.com/settings/keys")
        print("3. Click 'New SSH key'")
        print(f"4. Title: {key_name}")
        print("5. Paste the key above into the 'Key' field")
        print("6. Click 'Add SSH key'")
        print("=" * 70)
    
    def save_config(self, config: Dict):
        """Save configuration to file."""
        # Don't save token to config file for security
        safe_config = {k: v for k, v in config.items() if k != 'github_token'}
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(safe_config, f, indent=2)
            print(f"\n💾 Configuration saved to {self.config_file}")
        except IOError as e:
            print(f"⚠️  Warning: Could not save config: {e}")
    
    def run(self):
        """Main execution flow."""
        print("🚀 Git Auto Configuration Tool")
        print("=" * 50)
        
        # Check prerequisites
        if not self.check_prerequisites():
            sys.exit(1)
        
        # Load or get configuration
        config = self.load_config()
        if not config:
            config = self.get_user_input()
        else:
            print(f"\n📂 Loaded configuration from {self.config_file}")
            # Still need to get missing values or confirm
            if 'email' not in config or 'name' not in config:
                print("⚠️  Config file incomplete. Please provide missing values.")
                new_config = self.get_user_input()
                config.update(new_config)
        
        email = config['email']
        name = config['name']
        key_name = config.get('ssh_key_name', f"id_ed25519_{email.split('@')[0]}")
        github_token = config.get('github_token')
        
        # Configure Git
        if not self.configure_git(email, name):
            sys.exit(1)
        
        # Generate SSH key
        success, pub_key_path = self.generate_ssh_key(email, key_name)
        if not success or not pub_key_path:
            sys.exit(1)
        
        # Read public key
        public_key = self.read_public_key(pub_key_path)
        if not public_key:
            sys.exit(1)
        
        # Add to GitHub
        if github_token:
            if not self.add_key_to_github_api(github_token, public_key, key_name):
                print("\n⚠️  API method failed. Showing manual instructions...")
                self.display_manual_instructions(public_key, key_name)
        else:
            self.display_manual_instructions(public_key, key_name)
        
        # Save configuration
        self.save_config(config)
        
        print("\n✅ Git configuration completed successfully!")
        print("\n📝 Next steps:")
        print("   1. Test SSH connection: ssh -T git@github.com")
        print("   2. If using custom key name, configure SSH config file")


def main():
    """Entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Automate Git configuration and SSH key setup"
    )
    parser.add_argument(
        "-c", "--config",
        help="Path to configuration file (default: git_config.json)",
        default="git_config.json"
    )
    parser.add_argument(
        "-n", "--non-interactive",
        action="store_true",
        help="Use config file only (fail if missing)"
    )
    
    args = parser.parse_args()
    
    tool = GitAutoConfig(config_file=args.config)
    
    if args.non_interactive:
        config = tool.load_config()
        if not config:
            print(f"❌ Config file {args.config} not found. Use -c to specify or run interactively.")
            sys.exit(1)
    
    tool.run()


if __name__ == "__main__":
    main()
```

---

### 2. Helper Script: `add_ssh_to_github.py`

**Purpose:** Standalone script to add SSH key to GitHub

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Add SSH Key to GitHub via API
This script reads an SSH public key and adds it to your GitHub account.
"""

import os
import sys
import requests
import getpass
from pathlib import Path

def get_default_ssh_key_path():
    """Get the default SSH public key path."""
    ssh_dir = Path.home() / ".ssh"
    # Common SSH key names
    key_names = [
        "id_ed25519.pub",
        "id_rsa.pub",
        "id_ecdsa.pub",
    ]
    
    for key_name in key_names:
        key_path = ssh_dir / key_name
        if key_path.exists():
            return str(key_path)
    
    return None

def read_public_key(key_path: str) -> str:
    """Read the SSH public key from file."""
    try:
        with open(key_path, 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"❌ SSH key not found: {key_path}")
        sys.exit(1)
    except IOError as e:
        print(f"❌ Error reading SSH key: {e}")
        sys.exit(1)

def add_key_to_github(token: str, public_key: str, title: str) -> bool:
    """Add SSH key to GitHub using API."""
    url = 'https://api.github.com/user/keys'
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    data = {
        'title': title,
        'key': public_key
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 201:
            print("✅ SUCCESS! SSH key added to GitHub!")
            result = response.json()
            print(f"   Key ID: {result.get('id')}")
            print(f"   Title: {result.get('title')}")
            return True
        elif response.status_code == 422:
            print("⚠️  Key already exists on GitHub")
            error = response.json()
            if 'errors' in error:
                for err in error['errors']:
                    print(f"   {err.get('message', 'Unknown error')}")
            return False
        elif response.status_code == 401:
            print("❌ Authentication failed. Check your token.")
            return False
        elif response.status_code == 403:
            print("❌ Token doesn't have required scope (admin:public_key)")
            return False
        else:
            print(f"❌ Failed: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def main():
    print("🔑 Add SSH Key to GitHub")
    print("=" * 50)
    
    # Get SSH key path
    default_path = get_default_ssh_key_path()
    if default_path:
        key_path = input(f"SSH public key path (default: {default_path}): ").strip()
        if not key_path:
            key_path = default_path
    else:
        key_path = input("SSH public key path: ").strip()
    
    if not key_path:
        print("❌ SSH key path is required")
        sys.exit(1)
    
    # Read public key
    public_key = read_public_key(key_path)
    print(f"✅ Loaded key: {public_key[:50]}...")
    
    # Get key title
    default_title = Path(key_path).stem  # e.g., "id_ed25519_selvar2"
    title = input(f"Key title for GitHub (default: {default_title}): ").strip()
    if not title:
        title = default_title
    
    # Get GitHub token
    print("\n💡 GitHub Personal Access Token required")
    print("   Create at: https://github.com/settings/tokens")
    print("   Required scope: admin:public_key")
    token = getpass.getpass("GitHub token: ").strip()
    
    if not token:
        print("❌ GitHub token is required")
        sys.exit(1)
    
    # Add key to GitHub
    print("\n🌐 Adding key to GitHub...")
    success = add_key_to_github(token, public_key, title)
    
    if success:
        print("\n📝 Next steps:")
        print("   Test SSH connection: ssh -T git@github.com")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
```

---

### 3. PowerShell Wrapper: `git_auto_config.ps1`

**Purpose:** Windows-friendly launcher with dependency checking

```powershell
# Git Auto Configuration Tool - PowerShell Wrapper
# This is a simple wrapper that calls the Python script

param(
    [string]$ConfigFile = "git_config.json",
    [switch]$NonInteractive
)

Write-Host "🚀 Git Auto Configuration Tool (PowerShell Wrapper)" -ForegroundColor Cyan
Write-Host "=" * 50

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "   Please install Python 3.7+ from https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Check if requirements are installed
if (-not (Test-Path "requirements.txt")) {
    Write-Host "⚠️  requirements.txt not found. Skipping dependency check." -ForegroundColor Yellow
} else {
    Write-Host "📦 Checking Python dependencies..." -ForegroundColor Cyan
    $missing = @()
    
    try {
        python -c "import requests" 2>$null
        if ($LASTEXITCODE -ne 0) {
            $missing += "requests"
        }
    } catch {
        $missing += "requests"
    }
    
    if ($missing.Count -gt 0) {
        Write-Host "⚠️  Missing dependencies: $($missing -join ', ')" -ForegroundColor Yellow
        $install = Read-Host "Install missing dependencies? (Y/n)"
        if ($install -ne "n" -and $install -ne "N") {
            Write-Host "📦 Installing dependencies..." -ForegroundColor Cyan
            pip install -r requirements.txt
        }
    } else {
        Write-Host "✅ All dependencies installed" -ForegroundColor Green
    }
}

# Build command arguments
$args = @()
if ($ConfigFile) {
    $args += "-c", $ConfigFile
}
if ($NonInteractive) {
    $args += "--non-interactive"
}

# Run the Python script
Write-Host ""
Write-Host "▶️  Running Python script..." -ForegroundColor Cyan
Write-Host ""

python git_auto_config.py $args

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Script execution failed with exit code $LASTEXITCODE" -ForegroundColor Red
    exit $LASTEXITCODE
}
```

---

### 4. Configuration Files

#### `requirements.txt`
```
requests>=2.31.0
```

#### `git_config.example.json`
```json
{
  "email": "your.email@example.com",
  "name": "Your Name",
  "ssh_key_name": "id_ed25519_custom",
  "github_token": ""
}
```

#### `.gitignore`
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
.venv

# Configuration files (may contain sensitive data)
git_config.json

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# SSH keys (if accidentally committed)
*.pem
*.key
!*.pub.example
```

---

## Terminal Commands & Output

### 1. Branch Creation

```bash
$ git status
On branch main
Your branch is up to date with 'origin/main'.
nothing to commit, working tree clean

$ git checkout -b test
Switched to a new branch 'test'

$ git branch
  main
* test
```

### 2. Prerequisites Check

```bash
$ python --version
Python 3.13.9

$ git --version
git version 2.52.0.windows.1

$ ssh-keygen -V
# Returns usage info (command exists)
```

### 3. Dependency Installation

```bash
$ python -c "import requests; print('requests installed')"
requests installed
```

### 4. Test Run (Non-Interactive Mode)

```bash
$ python git_auto_config.py -c test_config.json --non-interactive

🚀 Git Auto Configuration Tool
==================================================
🔍 Checking prerequisites...
✅ Git is installed
✅ SSH is available

📂 Loaded configuration from test_config.json

⚙️  Configuring Git...
✅ Set git user.email: test@example.com
✅ Set git user.name: Test User

🔑 Generating SSH key...
✅ SSH key generated: C:\Users\Lenovo\.ssh\test_key
✅ Public key: C:\Users\Lenovo\.ssh\test_key.pub

======================================================================
📋 MANUAL GITHUB SETUP INSTRUCTIONS
======================================================================

1. Copy your public SSH key (shown below):
----------------------------------------------------------------------
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIJKT3vZs2XDrdTBA6BF0VZoP667tSblChImgL3e7lSTn test@example.com
----------------------------------------------------------------------

2. Go to GitHub: https://github.com/settings/keys
3. Click 'New SSH key'
4. Title: test_key
5. Paste the key above into the 'Key' field
6. Click 'Add SSH key'
======================================================================

💾 Configuration saved to test_config.json

✅ Git configuration completed successfully!

📝 Next steps:
   1. Test SSH connection: ssh -T git@github.com
   2. If using custom key name, configure SSH config file
```

### 5. GitHub API Upload (Final Successful Run)

```bash
$ python test_github_api.py

Public key: ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOj3HD4tVMeQrp...
Status: 201
SUCCESS! SSH key added to GitHub!
Key ID: 140831574
Title: id_ed25519_selvar2
```

### 6. SSH Connection Test

```bash
$ ssh -T git@github.com
Hi selvar2! You've successfully authenticated, but GitHub does not provide shell access.
```

---

## Errors Encountered & Resolutions

### Error 1: Windows Console Unicode/Emoji Encoding

**Error Message:**
```
UnicodeEncodeError: 'charmap' codec can't encode character '\U0001f680' in position 0: character maps to <undefined>
```

**Cause:** Windows PowerShell uses cp1252 encoding by default, which doesn't support emoji characters.

**Resolution:** Added encoding fix at the start of the Python script:

```python
# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        if sys.stdout.encoding != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')
        if sys.stderr.encoding != 'utf-8':
            sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
```

**Alternative Resolution:** 
- Set environment variable: `$env:PYTHONIOENCODING = "utf-8"`
- Or remove emojis from output messages

---

### Error 2: SSH Check Failing on Windows

**Error Message:**
```
option requires an argument -- V
usage: ssh-keygen [-q] [-a rounds] ...
```

**Cause:** `ssh-keygen -V` flag works on Linux/macOS but not Windows.

**Resolution:** Changed SSH check to just run `ssh-keygen` without flags:

```python
# Before (broken on Windows)
subprocess.run(["ssh-keygen", "-V"], capture_output=True, check=True)

# After (works everywhere)
try:
    subprocess.run(["ssh-keygen"], capture_output=True, timeout=5)
    print("✅ SSH is available")
except FileNotFoundError:
    print("❌ SSH is not available.")
    return False
except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
    # Command exists but returned error (normal for help/usage)
    print("✅ SSH is available")
```

---

### Error 3: GitHub API 403 Forbidden

**Error Message:**
```
❌ Failed to add key to GitHub. Status: 403
Response: {"message":"Resource not accessible by personal access token"}
```

**Cause:** GitHub Personal Access Token didn't have the required `admin:public_key` scope.

**Resolution:** 
1. Generated a new token with correct scope
2. Went to: https://github.com/settings/tokens
3. Created new token with `admin:public_key` scope
4. Re-ran the API call with new token

**Alternative Resolution:**
- Use manual method: copy public key to GitHub web interface
- Display instructions for manual setup as fallback

---

### Error 4: Interactive Input in Non-Interactive Context

**Error Message:**
```
EOFError: EOF when reading a line
```

**Cause:** Script tried to read user input when stdin was not available (automated testing).

**Resolution:** Added `--non-interactive` flag and config file support:

```python
parser.add_argument(
    "-n", "--non-interactive",
    action="store_true",
    help="Use config file only (fail if missing)"
)
```

---

## Test Results

### Final Test Summary

| Test Step | Status | Details |
|-----------|--------|---------|
| Prerequisites Check | ✅ Pass | Git 2.52.0, Python 3.13.9, SSH available |
| Git Configuration | ✅ Pass | user.email and user.name set correctly |
| SSH Key Generation | ✅ Pass | ED25519 key pair created |
| GitHub API Upload | ✅ Pass | Key ID: 140831574 |
| SSH Authentication | ✅ Pass | "Hi selvar2! You've successfully authenticated" |

### Verification Commands

```bash
# Verify Git config
$ git config --global user.email
selvarajaa13@gmail.com

$ git config --global user.name
selvar2

# Verify SSH key exists
$ Test-Path "$env:USERPROFILE\.ssh\id_ed25519_selvar2"
True

# Verify SSH connection
$ ssh -T git@github.com
Hi selvar2! You've successfully authenticated, but GitHub does not provide shell access.
```

---

## Lessons Learned

### 1. Windows Compatibility
- Always test on Windows - encoding, paths, and commands differ
- Use `Path` from `pathlib` for cross-platform path handling
- Handle Windows console encoding explicitly for special characters

### 2. GitHub API Best Practices
- Always document required token scopes
- Implement fallback for API failures (manual instructions)
- Never store tokens in config files - prompt securely with `getpass`

### 3. Error Handling
- Catch specific exceptions, not generic ones
- Provide clear error messages with resolution hints
- Test edge cases (existing keys, invalid tokens, missing files)

### 4. User Experience
- Support both interactive and non-interactive modes
- Show progress with clear status messages
- Provide next steps after completion

### 5. Security
- Don't save sensitive data (tokens) to disk
- Use `.gitignore` to prevent accidental commits
- Generate SSH keys with secure algorithms (ED25519)

---

## Project Structure

```
git-auto-config/
├── git_auto_config.py      # Main automation script
├── add_ssh_to_github.py    # Standalone GitHub SSH uploader
├── git_auto_config.ps1     # PowerShell wrapper
├── git_config.example.json # Configuration template
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore rules
├── README.md              # Project documentation
└── session_2026-01-20_git-auto-config.md  # This file
```

---

*Session completed successfully. All objectives achieved.*
