#!/usr/bin/env python3
"""
Simple verification script to check the package structure.
This doesn't require pytextnow to be installed, just checks the code structure.
"""

import ast
import sys
from pathlib import Path

def check_syntax(file_path):
    """Check if a Python file has valid syntax."""
    try:
        with open(file_path, 'r') as f:
            ast.parse(f.read(), filename=str(file_path))
        return True, None
    except SyntaxError as e:
        return False, str(e)

def main():
    """Main verification function."""
    project_root = Path(__file__).parent
    anonsms_dir = project_root / "anonsms"

    print("=" * 80)
    print("Anonymous SMS CLI - Structure Verification")
    print("=" * 80)
    print()

    # Check if main files exist
    print("Checking file structure...")
    required_files = [
        "anonsms/__init__.py",
        "anonsms/cli.py",
        "anonsms/client.py",
        "anonsms/config.py",
        "anonsms/numbers.py",
        "anonsms/utils.py",
        "setup.py",
        "requirements.txt",
        "README.md",
        "SECURITY.md",
        "LICENSE",
        ".gitignore",
        "config.example.json",
        "MANIFEST.in"
    ]

    all_exist = True
    for file_path in required_files:
        full_path = project_root / file_path
        if full_path.exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} - MISSING")
            all_exist = False

    print()

    # Check Python syntax
    print("Checking Python syntax...")
    python_files = [
        "anonsms/__init__.py",
        "anonsms/cli.py",
        "anonsms/client.py",
        "anonsms/config.py",
        "anonsms/numbers.py",
        "anonsms/utils.py",
        "setup.py"
    ]

    all_valid = True
    for file_path in python_files:
        full_path = project_root / file_path
        valid, error = check_syntax(full_path)
        if valid:
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} - SYNTAX ERROR: {error}")
            all_valid = False

    print()

    # Check requirements
    print("Checking requirements.txt...")
    req_file = project_root / "requirements.txt"
    if req_file.exists():
        with open(req_file, 'r') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print(f"  Found {len(requirements)} dependencies:")
        for req in requirements:
            print(f"    - {req}")

    print()

    # Summary
    print("=" * 80)
    print("VERIFICATION SUMMARY")
    print("=" * 80)

    if all_exist and all_valid:
        print("✓ All checks passed!")
        print()
        print("The package structure is correct and all Python files have valid syntax.")
        print()
        print("Next steps:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Install package: pip install -e .")
        print("  3. Configure: anonsms configure")
        print("  4. Use: anonsms --help")
        return 0
    else:
        print("✗ Some checks failed!")
        if not all_exist:
            print("  - Some required files are missing")
        if not all_valid:
            print("  - Some Python files have syntax errors")
        return 1

if __name__ == "__main__":
    sys.exit(main())
