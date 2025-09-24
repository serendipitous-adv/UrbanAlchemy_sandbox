"""
Dependency Checker & Auto-Installer Widget
------------------------------------------
- Scans project with pipreqs to regenerate requirements.txt
- Preserves pinned versions, adds new imports
- Installs missing packages automatically
- Logs installed / updated packages
- Highlights outdated packages (does not auto-update)
"""

import subprocess
import sys
from pathlib import Path

# ------------------ Updated: point to project root ------------------
# Assumes this script lives in widgets/daily_hygeine/
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent  # moves up 3 levels
REQ_FILE = PROJECT_ROOT / "requirements.txt"

# --------------------------------------------------------------------

def parse_requirements(path: Path):
    if not path.exists():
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


def regenerate_requirements():
    """
    Uses pipreqs to scan the project and update requirements.txt safely.
    - Keeps pinned versions from the old file
    - Adds new packages pipreqs detects
    """
    print("[Dependency Checker] Scanning project with pipreqs...")

    tmp_file = PROJECT_ROOT / "requirements.new.txt"

    try:
        subprocess.check_call([
            sys.executable, "-m", "pipreqs",
            str(PROJECT_ROOT),
            "--force",
            "--savepath", str(tmp_file)
        ])
    except subprocess.CalledProcessError:
        print("[Dependency Checker] pipreqs scan failed. Is pipreqs installed?")
        return

    # Parse old and new requirements
    old_reqs = parse_requirements(REQ_FILE)
    new_reqs = parse_requirements(tmp_file)

    # Build maps for easy merging
    def req_map(reqs):
        return {r.split("==")[0].lower(): r for r in reqs}

    old_map = req_map(old_reqs)
    new_map = req_map(new_reqs)

    # Merge (old pins override new ones)
    merged = {**new_map, **old_map}
    merged_reqs = sorted(merged.values())

    # Write merged back
    with open(REQ_FILE, "w") as f:
        f.write("\n".join(merged_reqs) + "\n")

    tmp_file.unlink(missing_ok=True)

    print(f"[Dependency Checker] requirements.txt updated with {len(merged_reqs)} packages.")


def check_dependencies():
    requirements = parse_requirements(REQ_FILE)
    if not requirements:
        print("[Dependency Checker] No requirements found.")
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
    regenerate_requirements()
    check_dependencies()
