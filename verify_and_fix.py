#!/usr/bin/env python3
"""
Verify project structure and fix installation issues.
"""

import os
import sys
from pathlib import Path


def print_status(msg, status="info"):
    """Print colored status message."""
    colors = {"info": "94", "success": "92", "error": "91", "warning": "93"}
    symbols = {"info": "ℹ", "success": "✓", "error": "✗", "warning": "⚠"}
    print(f"\033[{colors[status]}m{symbols[status]} {msg}\033[0m")


def main():
    print("\n" + "="*60)
    print("🔍 Project Structure Verification")
    print("="*60 + "\n")
    
    project_root = Path.cwd()
    print(f"Project root: {project_root}\n")
    
    # Check for learningcompanion package
    package_dir = project_root / "learningcompanion"
    if package_dir.exists() and package_dir.is_dir():
        print_status(f"Found package directory: {package_dir}", "success")
        
        # Check for __init__.py
        init_file = package_dir / "__init__.py"
        if init_file.exists():
            print_status("Package has __init__.py", "success")
        else:
            print_status("Missing __init__.py in package", "error")
            print("  Creating it now...")
            init_file.touch()
            print_status("Created __init__.py", "success")
        
        # Check subdirectories
        subdirs = ["models", "services", "modes", "utils"]
        for subdir in subdirs:
            subdir_path = package_dir / subdir
            if subdir_path.exists():
                print_status(f"Found {subdir}/", "success")
                
                # Check for __init__.py in subdirectory
                sub_init = subdir_path / "__init__.py"
                if not sub_init.exists():
                    print_status(f"  Creating __init__.py in {subdir}/", "warning")
                    sub_init.touch()
            else:
                print_status(f"Missing {subdir}/ directory", "warning")
    else:
        print_status(f"Package directory not found: {package_dir}", "error")
        print("\nExpected structure:")
        print("  learningcompanion/")
        print("    __init__.py")
        print("    models/")
        print("    services/")
        print("    modes/")
        print("    utils/")
        return 1
    
    # Check for tests directory
    tests_dir = project_root / "tests"
    if tests_dir.exists():
        print_status(f"\nFound tests directory: {tests_dir}", "success")
        test_files = list(tests_dir.glob("test_*.py"))
        print(f"  Found {len(test_files)} test files")
    else:
        print_status("\nTests directory not found", "warning")
    
    # Check pyproject.toml
    pyproject = project_root / "pyproject.toml"
    if pyproject.exists():
        print_status(f"\nFound pyproject.toml", "success")
        
        # Read and check
        content = pyproject.read_text()
        if 'name = "ai-learning-companion"' in content:
            print_status("  Package name in pyproject.toml: ai-learning-companion", "warning")
            print_status("  This doesn't match folder name: learningcompanion", "warning")
            print("\n  ⚠️  ISSUE FOUND: Package name mismatch!")
            print("  Solution: Replace pyproject.toml with the fixed version")
        elif 'name = "learningcompanion"' in content:
            print_status("  Package name matches: learningcompanion", "success")
    else:
        print_status("\npyproject.toml not found", "error")
        return 1
    
    # Check if PYTHONPATH workaround is needed
    print("\n" + "="*60)
    print("💡 Installation Options")
    print("="*60 + "\n")
    
    print("Option 1: Fix pyproject.toml (Recommended)")
    print("  1. Replace pyproject.toml with the fixed version")
    print("  2. Run: pip install -e .")
    print()
    
    print("Option 2: Use PYTHONPATH (Quick workaround)")
    print("  Windows (PowerShell):")
    print(f"    $env:PYTHONPATH = \"{project_root}\"")
    print("    pytest")
    print()
    print("  Windows (Command Prompt):")
    print(f"    set PYTHONPATH={project_root}")
    print("    pytest")
    print()
    print("  Git Bash:")
    print(f"    export PYTHONPATH=\"{project_root}\"")
    print("    pytest")
    print()
    
    print("Option 3: Install directly without pyproject.toml")
    print("  python -m pip install --editable . --no-build-isolation")
    print()
    
    # Try to add to PYTHONPATH
    print("="*60)
    print("🔧 Quick Test")
    print("="*60 + "\n")
    
    sys.path.insert(0, str(project_root))
    
    try:
        import learningcompanion
        print_status("Successfully imported learningcompanion!", "success")
        print(f"  Location: {learningcompanion.__file__}")
        
        print("\n✅ The PYTHONPATH workaround works!")
        print("\nTo make tests work, run:")
        print(f"  export PYTHONPATH=\"{project_root}\"")
        print("  pytest")
        
    except ImportError as e:
        print_status(f"Cannot import learningcompanion: {e}", "error")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())