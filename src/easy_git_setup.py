#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Easy Git Setup - For Non-Technical Users
=========================================
One-click Git and SSH configuration WITHOUT needing GitHub tokens!

Uses GitHub CLI (gh) for browser-based authentication - just login to GitHub
in your browser when prompted. No complicated token creation needed!

Requirements:
- Python 3.7+
- Git
- GitHub CLI (gh) - script will guide installation if missing
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        if sys.stdout.encoding != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')
        if sys.stderr.encoding != 'utf-8':
            sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass


def print_header():
    """Print welcome header."""
    print("\n" + "=" * 60)
    print("🚀 EASY GIT SETUP - For Beginners")
    print("=" * 60)
    print("This tool will set up Git and SSH for your GitHub account.")
    print("No technical knowledge required!")
    print("=" * 60 + "\n")


def print_step(step_num: int, total: int, message: str):
    """Print a step indicator."""
    print(f"\n📌 Step {step_num}/{total}: {message}")
    print("-" * 50)


def check_git() -> bool:
    """Check if Git is installed."""
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Git is installed: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ Git is not installed.")
    print("\n📥 To install Git:")
    print("   Windows: Download from https://git-scm.com/download/win")
    print("   Mac: Run 'brew install git' or download from https://git-scm.com/download/mac")
    print("   Linux: Run 'sudo apt install git' or 'sudo yum install git'")
    
    if sys.platform == 'win32':
        open_url = input("\nOpen Git download page? (y/n): ").strip().lower()
        if open_url == 'y':
            webbrowser.open("https://git-scm.com/download/win")
    
    return False


def check_github_cli() -> bool:
    """Check if GitHub CLI is installed."""
    try:
        result = subprocess.run(["gh", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ GitHub CLI is installed: {version_line}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ GitHub CLI (gh) is not installed.")
    print("\n📥 GitHub CLI makes adding SSH keys EASY - no tokens needed!")
    print("\nTo install GitHub CLI:")
    
    if sys.platform == 'win32':
        print("   Option 1: Run 'winget install GitHub.cli' in PowerShell")
        print("   Option 2: Download from https://cli.github.com/")
        
        choice = input("\nOpen GitHub CLI download page? (y/n): ").strip().lower()
        if choice == 'y':
            webbrowser.open("https://cli.github.com/")
    elif sys.platform == 'darwin':
        print("   Run: brew install gh")
    else:
        print("   Run: sudo apt install gh  (Debian/Ubuntu)")
        print("   Or visit: https://cli.github.com/")
    
    return False


def check_gh_auth() -> bool:
    """Check if user is authenticated with GitHub CLI."""
    try:
        result = subprocess.run(
            ["gh", "auth", "status"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✅ Already logged into GitHub!")
            return True
    except FileNotFoundError:
        pass
    return False


def github_cli_login() -> bool:
    """Login to GitHub using CLI (opens browser)."""
    print("\n🌐 Opening browser for GitHub login...")
    print("   Just login to your GitHub account in the browser!")
    print("   (No need to create any tokens)")
    print("\n⏳ Waiting for you to login in browser...\n")
    
    try:
        # Run gh auth login with SSH protocol
        result = subprocess.run(
            ["gh", "auth", "login", "-p", "ssh", "-w"],
            text=True
        )
        
        if result.returncode == 0:
            print("\n✅ Successfully logged into GitHub!")
            return True
        else:
            print("\n⚠️  Login may have failed. Let's check...")
            return check_gh_auth()
    except Exception as e:
        print(f"\n❌ Error during login: {e}")
        return False


def get_user_info() -> tuple:
    """Get user's name and email."""
    print("\n📝 Please enter your details:")
    print("   (This will be shown on your Git commits)")
    
    name = input("\nYour name (e.g., John Doe): ").strip()
    while not name:
        print("❌ Name is required!")
        name = input("Your name: ").strip()
    
    email = input("Your email (same as GitHub account): ").strip()
    while not email or '@' not in email:
        print("❌ Please enter a valid email!")
        email = input("Your email: ").strip()
    
    return name, email


def configure_git(name: str, email: str) -> bool:
    """Configure Git with user details."""
    try:
        subprocess.run(
            ["git", "config", "--global", "user.name", name],
            check=True,
            capture_output=True
        )
        subprocess.run(
            ["git", "config", "--global", "user.email", email],
            check=True,
            capture_output=True
        )
        print(f"✅ Git configured with:")
        print(f"   Name:  {name}")
        print(f"   Email: {email}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to configure Git: {e}")
        return False


def generate_ssh_key(email: str) -> tuple:
    """
    Generate SSH key.
    
    Returns:
        tuple: (pub_key_path, is_new_key, needs_github_add)
               - pub_key_path: Path to public key
               - is_new_key: True if key was newly generated
               - needs_github_add: True if key should be added to GitHub
    """
    ssh_dir = Path.home() / ".ssh"
    ssh_dir.mkdir(exist_ok=True)
    
    key_name = "id_ed25519"
    key_path = ssh_dir / key_name
    pub_key_path = ssh_dir / f"{key_name}.pub"
    
    # Check if key exists
    if key_path.exists():
        print(f"ℹ️  SSH key already exists at {key_path}")
        use_existing = input("Use existing key? (y/n): ").strip().lower()
        if use_existing == 'y':
            # User wants to use existing key
            # Ask if they need to add it to GitHub
            print("\nℹ️  Is this key already added to your GitHub account?")
            already_on_github = input("Already on GitHub? (y/n): ").strip().lower()
            if already_on_github == 'y':
                print("✅ Using existing key (already on GitHub)")
                return (pub_key_path, False, False)  # existing key, don't add to GitHub
            else:
                print("✅ Using existing key (will add to GitHub)")
                return (pub_key_path, False, True)  # existing key, needs to be added
        else:
            # Generate with different name
            key_name = f"id_ed25519_{email.split('@')[0]}"
            key_path = ssh_dir / key_name
            pub_key_path = ssh_dir / f"{key_name}.pub"
            
            # Check if this alternative key also exists
            if key_path.exists():
                print(f"ℹ️  Key '{key_name}' also exists at {key_path}")
                overwrite = input("Overwrite this key? (y/n): ").strip().lower()
                if overwrite == 'y':
                    # Delete existing key files to allow overwrite
                    try:
                        key_path.unlink(missing_ok=True)
                        pub_key_path.unlink(missing_ok=True)
                        print("✅ Old key removed, creating new one...")
                    except Exception as e:
                        print(f"❌ Could not remove old key: {e}")
                        return (None, False, False)
                else:
                    # Use a unique name with timestamp
                    key_name = f"id_ed25519_{email.split('@')[0]}_{time.strftime('%Y%m%d%H%M%S')}"
                    key_path = ssh_dir / key_name
                    pub_key_path = ssh_dir / f"{key_name}.pub"
                    print(f"✅ Will create key with unique name: {key_name}")
    
    print(f"\n🔑 Generating SSH key...")
    
    try:
        subprocess.run(
            ["ssh-keygen", "-t", "ed25519", "-C", email, "-N", "", "-f", str(key_path)],
            check=True,
            capture_output=True
        )
        print(f"✅ SSH key created: {key_path}")
        return (pub_key_path, True, True)  # new key, needs to be added to GitHub
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to generate SSH key: {e}")
        return (None, False, False)


def add_key_to_github_via_cli(pub_key_path: Path) -> bool:
    """Add SSH key to GitHub using CLI (no token needed!)."""
    print(f"\n🌐 Adding SSH key to your GitHub account...")
    
    # Use full timestamp (date + time) to ensure unique key names
    key_title = f"SSH-Key-{Path.home().name}-{time.strftime('%Y%m%d-%H%M%S')}"
    
    try:
        result = subprocess.run(
            ["gh", "ssh-key", "add", str(pub_key_path), "--title", key_title],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"✅ SSH key added to GitHub!")
            print(f"   Title: {key_title}")
            return True
        elif "already exists" in result.stderr.lower():
            print("ℹ️  This SSH key is already on your GitHub account.")
            return True
        else:
            print(f"⚠️  Could not add key automatically: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def add_key_manually(pub_key_path: Path):
    """Fallback: Help user add key manually."""
    print("\n" + "=" * 60)
    print("📋 MANUAL SETUP (if automatic failed)")
    print("=" * 60)
    
    try:
        with open(pub_key_path, 'r') as f:
            public_key = f.read().strip()
        
        # Copy to clipboard if possible
        try:
            if sys.platform == 'win32':
                subprocess.run(['clip'], input=public_key.encode(), check=True)
                print("✅ SSH key copied to clipboard!")
            elif sys.platform == 'darwin':
                subprocess.run(['pbcopy'], input=public_key.encode(), check=True)
                print("✅ SSH key copied to clipboard!")
            else:
                print(f"\n📋 Your SSH key (copy this):\n")
                print("-" * 60)
                print(public_key)
                print("-" * 60)
        except:
            print(f"\n📋 Your SSH key (copy this):\n")
            print("-" * 60)
            print(public_key)
            print("-" * 60)
        
        print("\n📝 Steps to add manually:")
        print("   1. Go to: https://github.com/settings/keys")
        print("   2. Click 'New SSH key'")
        print("   3. Paste the key (already copied to clipboard!)")
        print("   4. Click 'Add SSH key'")
        
        open_github = input("\nOpen GitHub SSH settings page? (y/n): ").strip().lower()
        if open_github == 'y':
            webbrowser.open("https://github.com/settings/keys")
    
    except Exception as e:
        print(f"❌ Error reading key: {e}")


def test_ssh_connection() -> bool:
    """Test SSH connection to GitHub."""
    print("\n🔍 Testing connection to GitHub...")
    
    try:
        result = subprocess.run(
            ["ssh", "-T", "git@github.com", "-o", "StrictHostKeyChecking=no"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # GitHub returns exit code 1 but with success message
        output = result.stdout + result.stderr
        if "successfully authenticated" in output.lower():
            print("✅ SUCCESS! You can now use Git with GitHub!")
            # Extract username
            if "Hi " in output:
                username = output.split("Hi ")[1].split("!")[0]
                print(f"   Logged in as: {username}")
            return True
        else:
            print("⚠️  Connection test inconclusive.")
            print(f"   Response: {output[:200]}")
            return False
    except subprocess.TimeoutExpired:
        print("⚠️  Connection timed out. Check your internet connection.")
        return False
    except Exception as e:
        print(f"⚠️  Could not test connection: {e}")
        return False


def main():
    """Main setup flow."""
    print_header()
    
    total_steps = 5
    
    # Step 1: Check Git
    print_step(1, total_steps, "Checking Git installation")
    if not check_git():
        print("\n❌ Please install Git first, then run this script again.")
        input("\nPress Enter to exit...")
        return 1
    
    # Step 2: Check GitHub CLI
    print_step(2, total_steps, "Checking GitHub CLI")
    has_gh_cli = check_github_cli()
    
    if not has_gh_cli:
        print("\n⚠️  GitHub CLI is recommended for the easiest setup.")
        print("   Without it, you'll need to add the SSH key manually.")
        continue_anyway = input("\nContinue without GitHub CLI? (y/n): ").strip().lower()
        if continue_anyway != 'y':
            print("\n📥 Please install GitHub CLI and run this script again.")
            input("\nPress Enter to exit...")
            return 1
    
    # Step 3: Get user info and configure Git
    print_step(3, total_steps, "Setting up your identity")
    name, email = get_user_info()
    if not configure_git(name, email):
        return 1
    
    # Step 4: Generate SSH key
    print_step(4, total_steps, "Creating SSH key")
    result = generate_ssh_key(email)
    pub_key_path, is_new_key, needs_github_add = result
    
    if not pub_key_path:
        return 1
    
    # Step 5: Add to GitHub (only if needed)
    print_step(5, total_steps, "Adding SSH key to GitHub")
    
    if not needs_github_add:
        # Key is already on GitHub, skip this step
        print("✅ SSH key already configured on GitHub - skipping upload")
        key_added = True
    else:
        key_added = False
        if has_gh_cli:
            # Check if already logged in
            if not check_gh_auth():
                print("\n📝 You need to login to GitHub.")
                print("   A browser window will open - just login normally!")
                input("\nPress Enter to open browser for login...")
                
                if not github_cli_login():
                    print("\n⚠️  Login failed. Will show manual instructions.")
            
            # Try to add key via CLI
            if check_gh_auth():
                key_added = add_key_to_github_via_cli(pub_key_path)
        
        if not key_added:
            add_key_manually(pub_key_path)
            input("\nPress Enter after you've added the key to GitHub...")
    
    # Test connection
    print("\n" + "=" * 60)
    print("🎉 FINAL STEP: Testing your setup")
    print("=" * 60)
    
    if test_ssh_connection():
        print("\n" + "=" * 60)
        print("✅ SETUP COMPLETE!")
        print("=" * 60)
        print("\nYou can now:")
        print("  • Clone repositories: git clone git@github.com:username/repo.git")
        print("  • Push code to GitHub")
        print("  • Pull updates from GitHub")
        print("\n🎉 Happy coding!")
    else:
        print("\n⚠️  Setup might not be complete.")
        print("   Try running 'ssh -T git@github.com' to test manually.")
    
    input("\nPress Enter to exit...")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n👋 Setup cancelled. Run again when ready!")
        sys.exit(0)
