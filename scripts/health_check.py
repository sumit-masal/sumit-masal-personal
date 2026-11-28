
from importlib.util import find_spec
from pathlib import Path
import sys

# Project root: parent of the scripts directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_DIRECTORIES = [
    "app",
    "app/pages",
    "agent",
    "config",
    "data/raw",
    "data/processed",
    "dbt",
    "docs",
    "ingestion",
    "scripts",
    "tests",
]

REQUIRED_FILES = [
    "requirements.txt",
    ".gitignore",
    "docs/PROJECT_SPEC.md",
    "docs/ARCHITECTURE.md",
    "docs/DATA_DICTIONARY.md",
    "docs/ENGINEERING_DECISIONS.md",
    "docs/DEVELOPMENT_ROADMAP.md",
    "app/Home.py",
]

REQUIRED_PACKAGES = [
    "requests",
    "pydantic",
    "pandas",
    "pyarrow",
    "duckdb",
    "streamlit",
    "dotenv",
    "pytest",
    "ruff",
]


def main():
    print("\nPOP CULTURE PULSE - HEALTH CHECK")
    print("=" * 40)

    checks_passed = 0
    checks_failed = 0

    def report(description, passed):
        nonlocal checks_passed, checks_failed

        if passed:
            print(f"[PASS] {description}")
            checks_passed += 1
        else:
            print(f"[FAIL] {description}")
            checks_failed += 1

    # Python version
    report(
        f"Python version: {sys.version.split()[0]}",
        sys.version_info >= (3, 14),
    )

    # Project directories
    for directory in REQUIRED_DIRECTORIES:
        exists = (PROJECT_ROOT / directory).is_dir()
        report(f"Directory exists: {directory}", exists)

    # Project files
    for file in REQUIRED_FILES:
        exists = (PROJECT_ROOT / file).is_file()
        report(f"File exists: {file}", exists)

    # Python packages
    for package in REQUIRED_PACKAGES:
        installed = find_spec(package) is not None
        report(f"Package available: {package}", installed)

    print("\n" + "=" * 40)
    print(f"Checks passed: {checks_passed}")
    print(f"Checks failed: {checks_failed}")

    if checks_failed:
        print("\nSome checks need attention.")
        sys.exit(1)

    print("\nProject health check successful!")


if __name__ == "__main__":
    main()
