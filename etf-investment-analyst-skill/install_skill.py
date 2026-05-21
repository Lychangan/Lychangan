"""
ETF Investment Analyst Skill Installer

This script installs the etf-investment-analyst skill to the target directory.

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
    return os.path.dirname(os.path.abspath(__file__))


def validate_skill_package(skill_dir):
    required_files = [
        'SKILL.md',
        '.skill.yml',
        'templates/analysis_template.md',
        '.data/learning/memory.md',
        'docs/usage_guide.md',
    ]

    missing = []
    for f in required_files:
        path = os.path.join(skill_dir, f)
        if not os.path.exists(path):
            missing.append(f)

    return missing


def install_skill(source_dir, target_dir):
    print(f"Installing ETF Investment Analyst Skill...")
    print(f"Source: {source_dir}")
    print(f"Target: {target_dir}")
    print()

    missing = validate_skill_package(source_dir)
    if missing:
        print("Error: Skill package is incomplete. Missing files:")
        for f in missing:
            print(f"  - {f}")
        return False

    print("Skill package validation passed.")
    print()

    os.makedirs(target_dir, exist_ok=True)

    print("Copying files...")
    for root, dirs, files in os.walk(source_dir):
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

    missing_after = validate_skill_package(target_dir)
    if missing_after:
        print("Warning: Some files were not copied successfully:")
        for f in missing_after:
            print(f"  - {f}")
        return False

    print("Installation completed successfully!")
    print()
    print("Skill structure:")
    print("  templates/analysis_template.md  - Core instruction template")
    print("  .data/learning/                 - Learning memory")
    print("  docs/usage_guide.md             - Usage guide")
    print()
    print("Data directory (OUTSIDE skill, safe from reinstall):")
    print("  etf-analyst-data/               - All analysis data stored here")
    print("  etf-analyst-data/etf_analysis.db - SQLite database")
    print("  etf-analyst-data/backups/       - Database backups")
    print("  etf-analyst-data/markdown/      - Markdown backups")
    print()
    print("To use the skill:")
    print("  1. Load the skill configuration from SKILL.md")
    print("  2. Use templates/analysis_template.md as the core instruction")
    print("  3. Analysis data is auto-saved to etf-analyst-data/")
    print("  4. Store learned corrections in .data/learning/memory.md")
    print()
    print("IMPORTANT: Reinstalling this skill will NOT affect your data")
    print("           in etf-analyst-data/ directory.")

    return True


def main():
    parser = argparse.ArgumentParser(description='Install ETF Investment Analyst Skill')
    parser.add_argument('--target', '-t', type=str, default=None,
                        help='Target directory for installation (default: current directory)')
    args = parser.parse_args()

    source_dir = get_script_dir()
    target_dir = args.target or os.getcwd()

    success = install_skill(source_dir, target_dir)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
