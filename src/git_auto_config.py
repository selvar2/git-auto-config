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
        self.config_file = config_file or "config/git_config.json"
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
        help="Path to configuration file (default: config/git_config.json)",
        default="config/git_config.json"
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
