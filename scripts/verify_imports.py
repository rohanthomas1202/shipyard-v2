"""Verify all core dependencies are importable after pip install -e ."""
import sys


def verify_imports() -> bool:
    """Check that all core Shipyard dependencies can be imported.

    Returns True if all imports succeed, False otherwise.
    """
    imports = [
        ("langgraph", "langgraph"),
        ("langchain_openai", "langchain-openai"),
        ("openai", "openai"),
        ("fastapi", "fastapi"),
        ("pydantic", "pydantic"),
        ("langsmith", "langsmith"),
        ("tree_sitter", "tree-sitter"),
        ("tree_sitter_language_pack", "tree-sitter-language-pack"),
        ("rapidfuzz", "rapidfuzz"),
        ("git", "gitpython"),
        ("dotenv", "python-dotenv"),
        ("httpx", "httpx"),
        ("shipyard", "shipyard"),
    ]
    all_ok = True
    for module, package in imports:
        try:
            __import__(module)
            print(f"  OK: {module} ({package})")
        except ImportError as e:
            print(f"  FAIL: {module} ({package}) - {e}")
            all_ok = False

    return all_ok


if __name__ == "__main__":
    print("Verifying Shipyard dependencies...")
    success = verify_imports()
    if success:
        print("\nAll dependencies OK!")
        sys.exit(0)
    else:
        print("\nSome dependencies FAILED!")
        sys.exit(1)
