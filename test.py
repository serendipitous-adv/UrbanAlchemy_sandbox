"""
test.py - Master Test Runner for UrbanAlchemy_sandbox
-----------------------------------------------------

Purpose:
- Discover and run all tests located in the "tests" folder.
- Supports both unittest-style and pytest-style tests.
- Designed for easy integration with CI/CD pipelines.

Usage:
$ python test.py

Exit Codes:
- 0: All tests passed
- 1: One or more tests failed
"""

import unittest
import pathlib
import sys
import subprocess
import asyncio

# ----------------------------
# Paths Setup
# ----------------------------
PROJECT_ROOT = pathlib.Path(__file__).parent.resolve()
TESTS_DIR = PROJECT_ROOT / "tests"

# Add project root to sys.path for imports from tests
sys.path.insert(0, str(PROJECT_ROOT))

# ----------------------------
# Unittest Discovery
# ----------------------------
loader = unittest.TestLoader()
suite = loader.discover(start_dir=str(TESTS_DIR), pattern="test_*.py")

runner = unittest.TextTestRunner(verbosity=2)

print("\n=== Running Unittest Tests ===\n")
unittest_result = runner.run(suite)

# ----------------------------
# Pytest Discovery
# ----------------------------
# This will run pytest on the same "tests" folder.
# It is called via subprocess so output is streamed live.
# We use exit=False in pytest.main if calling programmatically; here subprocess is simpler.
print("\n=== Running Pytest Tests ===\n")
pytest_exit_code = subprocess.call([sys.executable, "-m", "pytest", str(TESTS_DIR), "-v"])

# ----------------------------
# Final Exit Code
# ----------------------------
# Combine results: fail if either unittest or pytest fails
if unittest_result.wasSuccessful() and pytest_exit_code == 0:
    exit(0)
else:
    exit(1)
