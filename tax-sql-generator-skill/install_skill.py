"""
Tax SQL Generator Skill Installer

This script installs the tax-sql-generator skill to the target directory.
Can be used by any agent or user to install the skill.

Usage:
    python install_skill.py [--target <target_directory>]

If no target is specified, installs to current directory.
"""

import os
import sys
import shutil
import argparse
from pathlib import Path


def get_script_dir():
    """Get the directory where this script is located."""
    return os.path.dirname(os.path.abspath(__file__))


def validate_skill_package(skill_dir):
    """Validate that the skill package contains all required files."""
    required_files = [
        'SKILL.md',
        'templates/sql_template.md',
        '.data/dictionary/CommonDictionary.csv',
        '.data/dictionary/Widetable.csv',
        '.data/examples/CommonScripts.csv',
        '.data/examples/script_examples.md',
        '.data/learning/memory.md',
        '.data/learning/reusable_scripts.md',
        'docs/usage_guide.md',
        'README.md',
    ]
    
    missing = []
    for f in required_files:
        path = os.path.join(skill_dir, f)
        if not os.path.exists(path):
            missing.append(f)
    
    return missing


def install_skill(source_dir, target_dir):
    """Install the skill from source to target directory."""
    print(f"Installing Tax SQL Generator Skill...")
    print(f"Source: {source_dir}")
    print(f"Target: {target_dir}")
    print()
    
    # Validate source
    missing = validate_skill_package(source_dir)
    if missing:
        print("Error: Skill package is incomplete. Missing files:")
        for f in missing:
            print(f"  - {f}")
        return False
    
    print("Skill package validation passed.")
    print()
    
    # Create target directory if not exists
    os.makedirs(target_dir, exist_ok=True)
    
    # Copy files
    print("Copying files...")
    for root, dirs, files in os.walk(source_dir):
        # Skip install script itself
        if 'install_skill.py' in files:
            files.remove('install_skill.py')
        
        for file in files:
            src = os.path.join(root, file)
            rel_path = os.path.relpath(src, source_dir)
            dst = os.path.join(target_dir, rel_path)
            
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  Copied: {rel_path}")
    
    print()
    
    # Verify installation
    missing_after = validate_skill_package(target_dir)
    if missing_after:
        print("Warning: Some files were not copied successfully:")
        for f in missing_after:
            print(f"  - {f}")
        return False
    
    print("Installation completed successfully!")
    print()
    print("Skill structure:")
    print("  templates/sql_template.md  - Core instruction template")
    print("  .data/dictionary/          - Data dictionaries")
    print("  .data/examples/            - Script examples")
    print("  .data/learning/            - Learning memory")
    print("  docs/usage_guide.md        - Usage guide")
    print()
    print("To use the skill:")
    print("  1. Load the skill configuration from SKILL.md")
    print("  2. Use templates/sql_template.md as the core instruction")
    print("  3. Read data dictionaries when generating SQL")
    print("  4. Store learned corrections in .data/learning/memory.md")
    print("  5. Store confirmed scripts in .data/learning/reusable_scripts.md")
    
    return True


def main():
    parser = argparse.ArgumentParser(description='Install Tax SQL Generator Skill')
    parser.add_argument('--target', '-t', type=str, default=None,
                        help='Target directory for installation (default: current directory)')
    args = parser.parse_args()
    
    source_dir = get_script_dir()
    target_dir = args.target or os.getcwd()
    
    success = install_skill(source_dir, target_dir)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
