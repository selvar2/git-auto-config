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

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        if sys.stdout.encoding != 'utf-8':
            sys.stdout.reconfigure(encoding='utf-8')
        if sys.stderr.encoding != 'utf-8':
            sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, ValueError):
        pass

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
