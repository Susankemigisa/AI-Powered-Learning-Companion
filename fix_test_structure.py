#!/usr/bin/env python3
"""
Quick fix script for test structure issues.

Fixes:
1. Moves manual tests to manual_tests/ directory
2. Fixes import errors in test files
3. Updates pytest configuration
"""

import os
import shutil
from pathlib import Path


def print_status(message, status="info"):
    """Print colored status message."""
    colors = {
        "info": "\033[94m",
        "success": "\033[92m", 
        "warning": "\033[93m",
        "error": "\033[91m"
    }
    end = "\033[0m"
    symbol = {
        "info": "ℹ",
        "success": "✓",
        "warning": "⚠",
        "error": "✗"
    }
    
    color = colors.get(status, colors["info"])
    sym = symbol.get(status, "•")
    print(f"{color}{sym} {message}{end}")


def fix_import_in_file(filepath):
    """Fix import statement in test file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Fix TestMode import (it should be QuizTestMode)
        if 'from learningcompanion.modes import PracticeMode, TestMode' in content:
            content = content.replace(
                'from learningcompanion.modes import PracticeMode, TestMode',
                'from learningcompanion.modes import PracticeMode, QuizTestMode as TestMode'
            )
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
    except Exception as e:
        print_status(f"Error fixing imports in {filepath}: {e}", "error")
        return False
    
    return False


def main():
    """Main fix script."""
    print("\n" + "="*60)
    print("🔧 Fixing Test Structure Issues")
    print("="*60 + "\n")
    
    project_root = Path.cwd()
    
    # Step 1: Create manual_tests directory
    print_status("Creating manual_tests/ directory...", "info")
    manual_tests_dir = project_root / "manual_tests"
    manual_tests_dir.mkdir(exist_ok=True)
    (manual_tests_dir / "__init__.py").touch()
    print_status("Directory created", "success")
    
    # Step 2: Move manual test files
    print_status("Moving manual test files...", "info")
    manual_test_files = [
        "test_generate_manual.py",
        "test_llm_manual.py",
        "test_manager_manual.py", 
        "test_practice_test_manual.py",
        "test_stats_manage_manual.py"
    ]
    
    moved = 0
    for filename in manual_test_files:
        source = project_root / filename
        dest = manual_tests_dir / filename
        
        if source.exists():
            # Fix imports before moving
            if 'practice_test' in filename:
                print_status(f"Fixing imports in {filename}...", "info")
                fix_import_in_file(source)
            
            if not dest.exists():
                shutil.move(str(source), str(dest))
                print_status(f"Moved {filename}", "success")
                moved += 1
            else:
                print_status(f"{filename} already in manual_tests/", "warning")
        else:
            print_status(f"{filename} not found", "warning")
    
    print_status(f"Moved {moved} manual test file(s)", "success")
    
    # Step 3: Check learning-companion directory
    print_status("Checking learning-companion/ directory...", "info")
    lc_dir = project_root / "learning-companion"
    if lc_dir.exists():
        lc_tests = list(lc_dir.glob("test_*.py"))
        if lc_tests:
            print_status(f"Found {len(lc_tests)} test file(s) in learning-companion/", "warning")
            print("  These should be moved to tests/ or manual_tests/")
            for test_file in lc_tests:
                print(f"  - {test_file.name}")
        else:
            print_status("No test files in learning-companion/", "success")
    
    # Step 4: Create manual_tests README
    print_status("Creating manual_tests/README.md...", "info")
    readme_content = """# Manual Tests

These are interactive test scripts that require user input.

## Running Manual Tests

Run individual tests directly with Python (NOT with pytest):

```bash
python manual_tests/test_llm_manual.py
python manual_tests/test_generate_manual.py
python manual_tests/test_practice_test_manual.py
```

**Important**: Do NOT run these with pytest as they require stdin input.

## Files

- `test_generate_manual.py` - Test question generation
- `test_llm_manual.py` - Test LLM client
- `test_manager_manual.py` - Test quiz manager
- `test_practice_test_manual.py` - Test practice and test modes
- `test_stats_manage_manual.py` - Test statistics and management

## Note

These tests are excluded from pytest's test collection automatically.
"""
    
    readme_path = manual_tests_dir / "README.md"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print_status("README.md created", "success")
    
    # Step 5: Verify pytest.ini
    print_status("Checking pytest.ini...", "info")
    pytest_ini = project_root / "pytest.ini"
    if pytest_ini.exists():
        with open(pytest_ini, 'r') as f:
            content = f.read()
        
        if 'testpaths = tests' in content:
            print_status("pytest.ini correctly configured", "success")
        else:
            print_status("pytest.ini may need updating", "warning")
    else:
        print_status("pytest.ini not found", "warning")
    
    # Summary
    print("\n" + "="*60)
    print("✅ Fix Complete!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Run pytest to verify:")
    print("     pytest tests/")
    print("\n  2. Run manual tests individually:")
    print("     python manual_tests/test_llm_manual.py")
    print("\n  3. Check coverage:")
    print("     pytest tests/ --cov=learningcompanion")
    print()


if __name__ == "__main__":
    main()