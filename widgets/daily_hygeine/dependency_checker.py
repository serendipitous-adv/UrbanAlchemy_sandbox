# widgets/daily_hygeine/dependency_checker.py
"""
Dependency Checker & Auto-Installer Widget
------------------------------------------
- Checks required packages from requirements.txt
- Installs missing packages automatically
- Logs installed / updated packages
- Highlights outdated packages if possible
"""

import subprocess
import sys
from pathlib import Path

# ------------------ Updated: point to project root ------------------
# Assumes this script lives in widgets/daily_hygeine/
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent  # moves up 3 levels to project root
REQ_FILE = PROJECT_ROOT / "requirements.txt"

# --------------------------------------------------------------------

def parse_requirements(path: Path):
    if not path.exists():
        print(f"[Dependency Checker] requirements.txt not found at {path}")
        return []
    with open(path) as f:
        reqs = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return reqs


def install_package(pkg: str):
    print(f"[Dependency Checker] Installing {pkg}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
        print(f"[Dependency Checker] Successfully installed: {pkg}")
        return True
    except subprocess.CalledProcessError:
        print(f"[Dependency Checker] Failed to install: {pkg}")
        return False


def check_dependencies():
    requirements = parse_requirements(REQ_FILE)
    if not requirements:
        return

    # Get currently installed packages
    try:
        installed = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
        installed_packages = {line.split("==")[0].lower() for line in installed.splitlines()}
    except Exception:
        installed_packages = set()
        print("[Dependency Checker] Failed to get installed packages list.")

    missing = []
    for pkg in requirements:
        pkg_name = pkg.split("==")[0].lower()
        if pkg_name not in installed_packages:
            success = install_package(pkg)
            if not success:
                missing.append(pkg)

    if missing:
        print(f"[Dependency Checker] Still missing packages after install attempt: {missing}")
    else:
        print("[Dependency Checker] All required packages are installed.")

    # Attempt outdated check
    try:
        outdated = subprocess.check_output([sys.executable, "-m", "pip", "list", "--outdated"], text=True)
        if outdated.strip():
            print("[Dependency Checker] Outdated packages:")
            for line in outdated.splitlines()[2:]:
                parts = line.split()
                if len(parts) >= 4:
                    name, current, latest, _ = parts[:4]
                    print(f"  {name}: {current} → {latest}")
        else:
            print("[Dependency Checker] No outdated packages.")
    except Exception:
        print("[Dependency Checker] Failed to check outdated packages.")


if __name__ == "__main__":
    check_dependencies()
