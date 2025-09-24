""" Master File Tender
Move blockchain-related files/folders into features/blockchain safely with reference checking,
prioritization, and broken import detection.

Usage:
    python master_file_tender.py
"""

import os
import shutil
import re

# --- CONFIG ---
PROJECT_ROOT = r"C:\Users\charl\PycharmProjects\UrbanAlchemy_sandbox"
TARGET_FOLDER = os.path.join(PROJECT_ROOT, "features", "blockchain")
SCAN_EXTENSIONS = [".py", ".ts", ".cjs", ".json"]
BLOCKCHAIN_KEYWORDS = ["blockchain", "deploy", "contracts", "scaffoldcoin", "polygon", "mytokenabi", "contract_verification", "bytecode_verification"]
EXCLUDE_FOLDERS = [".venv_new", "node_modules"]

# --- FUNCTIONS ---

def should_exclude(path):
    """Return True if path should be skipped from scanning."""
    return any(excl in path for excl in EXCLUDE_FOLDERS)

def is_blockchain_file(path):
    """Detect if a file/folder is blockchain-related."""
    name = os.path.basename(path).lower()
    return any(keyword in name for keyword in BLOCKCHAIN_KEYWORDS)

def find_candidate_moves():
    """Find files/folders outside TARGET_FOLDER that should move."""
    candidates = []
    target_abs = os.path.abspath(TARGET_FOLDER)
    for root, dirs, files in os.walk(PROJECT_ROOT):
        root_abs = os.path.abspath(root)

        # Skip target folder itself and excluded folders
        if root_abs.startswith(target_abs) or should_exclude(root_abs):
            continue

        # Prevent os.walk from recursing into excluded dirs
        dirs[:] = [d for d in dirs if d not in EXCLUDE_FOLDERS]

        for d in dirs:
            full_path = os.path.join(root, d)
            if is_blockchain_file(full_path) and os.path.abspath(full_path) != target_abs:
                candidates.append(full_path)
        for f in files:
            full_path = os.path.join(root, f)
            if is_blockchain_file(full_path):
                candidates.append(full_path)
    return candidates

def scan_references(candidate_path):
    """Scan project files for references to candidate_path."""
    references = []
    rel_candidate = os.path.relpath(candidate_path, PROJECT_ROOT).replace("\\", "/")
    name_only = os.path.basename(candidate_path)
    for root, dirs, files in os.walk(PROJECT_ROOT):
        for f in files:
            if os.path.splitext(f)[1] not in SCAN_EXTENSIONS:
                continue
            file_path = os.path.join(root, f)
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()
                    if re.search(rf"\b({re.escape(name_only)}|{re.escape(rel_candidate)})\b", content):
                        references.append(file_path)
            except Exception:
                pass
    return references

def prescan_candidates(candidates):
    """Pre-scan all candidates and store their references."""
    prescan_info = []
    for cand in candidates:
        refs = scan_references(cand)
        prescan_info.append((cand, refs))
    return prescan_info

def print_prescan_summary(prescan_info):
    """Display a summary table of all candidates and their references."""
    print("\n[PRE-SCAN SUMMARY] Blockchain candidates and references:\n")
    for cand, refs in prescan_info:
        ref_count = len(refs)
        print(f"- {cand}")
        print(f"    References found: {ref_count}")
        if ref_count > 0:
            for r in refs[:5]:
                print(f"      - {r}")
            if ref_count > 5:
                print(f"      ... and {ref_count - 5} more")
        else:
            print("      No references found.")
    print("\n[INFO] End of pre-scan summary.\n")

def suggest_moves(prescan_info):
    """Display move suggestions, prioritize no-reference items first."""
    move_suggestions = []

    # Sort: no references first
    prescan_info_sorted = sorted(prescan_info, key=lambda x: len(x[1]))

    for cand, refs in prescan_info_sorted:
        target_path = os.path.join(TARGET_FOLDER, os.path.basename(cand))
        print("\nMove suggestion:")
        print(f"  {cand} → {target_path}")
        if refs:
            print("  [WARNING] Found references in:")
            for r in refs[:5]:
                print(f"    - {r}")
            if len(refs) > 5:
                print(f"    ... and {len(refs) - 5} more")
        else:
            print("  No references found.")

        choice = input("Move this file/folder? (y/n/a=all/q=quit): ").strip().lower()
        if choice == "y":
            move_suggestions.append((cand, target_path))
        elif choice == "a":
            confirm_all = input("This will move all candidates. Confirm? (y/n): ").strip().lower()
            if confirm_all == "y":
                move_suggestions.extend([
                    (c, os.path.join(TARGET_FOLDER, os.path.basename(c)))
                    for c, _ in prescan_info
                ])
                break
        elif choice == "q":
            break
    return move_suggestions

def execute_moves(moves):
    """Perform approved moves."""
    for src, dst in moves:
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(dst):
                print(f"[SKIP] Target exists: {dst}")
                continue
            shutil.move(src, dst)
            print(f"[OK] Moved: {src} → {dst}")
        except Exception as e:
            print(f"[ERROR] Failed to move {src}: {e}")

def find_broken_imports():
    """Scan project for imports pointing to missing files/folders."""
    print("\n[INFO] Scanning project for broken imports...")
    broken_refs = []
    for root, dirs, files in os.walk(PROJECT_ROOT):
        for f in files:
            if os.path.splitext(f)[1] not in SCAN_EXTENSIONS:
                continue
            file_path = os.path.join(root, f)
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()
                    imports = re.findall(r"(?:import|require)\s+['\"]([^'\"]+)['\"]", content)
                    for imp in imports:
                        imp_path = os.path.join(PROJECT_ROOT, imp.replace("/", os.sep))
                        if not os.path.exists(imp_path):
                            broken_refs.append((file_path, imp))
            except Exception:
                pass
    if broken_refs:
        print("[WARNING] Broken imports detected:")
        for file_path, imp in broken_refs:
            print(f"  {file_path} → missing {imp}")
    else:
        print("[OK] No broken imports found.")

def main():
    print("[Master File Tender] Scanning project for blockchain-related files/folders...")
    candidates = find_candidate_moves()
    print(f"[INFO] {len(candidates)} candidate(s) found.")

    if not candidates:
        return

    # Prescan for references and print summary
    prescan_info = prescan_candidates(candidates)
    print_prescan_summary(prescan_info)

    # Prompt for move approvals (dry run suggestions)
    moves = suggest_moves(prescan_info)
    if not moves:
        print("[INFO] No moves approved. Exiting.")
        return

    # Confirm and execute moves
    confirm = input(f"\n[CONFIRM] Proceed with {len(moves)} moves? (y/n): ").strip().lower()
    if confirm == "y":
        execute_moves(moves)
        find_broken_imports()
    else:
        print("[INFO] Move cancelled.")

if __name__ == "__main__":
    main()
