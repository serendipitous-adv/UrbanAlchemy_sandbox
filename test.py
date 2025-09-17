# test.py
# Master test runner for UrbanAlchemy_sandbox
# ------------------------------------------
# Discover all tests in the "tests" folder and run them

import unittest
import pathlib
import sys

# Path to the tests directory
TESTS_DIR = pathlib.Path(__file__).parent / "tests"

# Ensure the tests directory is in sys.path for imports
sys.path.insert(0, str(TESTS_DIR.parent))

# Create a test loader and suite
loader = unittest.TestLoader()
suite = loader.discover(start_dir=str(TESTS_DIR), pattern="test_*.py")

# Run the test suite with verbosity
runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)

# Exit with proper code for CI/CD
exit(0 if result.wasSuccessful() else 1)
