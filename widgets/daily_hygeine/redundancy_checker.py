# widgets/daily_hygeine/redundancy_checker.py
"""
Redundancy Checker (Empty File & Folder Support)
- Excludes venv Scripts & site-packages
- Prefers a project-file "keeper" in each duplicate group
- Includes empty files and empty folders in interactive duplicate display
- Logs moves as before
"""

import os
import hashlib
import shutil
import json
from datetime import datetime
import ast

# ------------------ CONFIGURATION ------------------
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TRASH_DIR = os.path.join(PROJECT_ROOT, "trash", "redundant")
LOG_FILE = os.path.join(TRASH_DIR, "redundancy_log.json")

USE_HASH_DETECTION = True        # True = content hash, False = filename only
CHECK_SEMANTIC_DUPLICATES = True # AST-based function similarity

IGNORE_PATTERNS = (
    "__init__.py",
    "__init__.pyi",
    ".pyi",
    "py.typed",
    "node_modules",
    ".dist-info",
    ".egg-info",
    "__pycache__",
    ".pytest_cache",
    ".venv_new\\Lib",
    ".venv_new\\Scripts",
    "site-packages",
)

VENDOR_FRAGMENTS = (
    ".venv_new\\Lib",
    ".venv_new\\Scripts",
    "site-packages",
    "node_modules",
    ".dist-info",
    ".egg-info",
)

# ------------------ UTILITY FUNCTIONS ------------------
def should_ignore(path: str) -> bool:
    p = path.replace("/", os.sep)
    return any(pat in p for pat in IGNORE_PATTERNS)

def is_vendor_path(path: str) -> bool:
    p = path.replace("/", os.sep)
    return any(fragment in p for fragment in VENDOR_FRAGMENTS)

def compute_file_hash(file_path, chunk_size=65536):
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()

def ensure_trash_dir():
    os.makedirs(TRASH_DIR, exist_ok=True)

def relative_path(path):
    return os.path.relpath(path, PROJECT_ROOT)

# ------------------ AST SEMANTIC DUPLICATE DETECTION ------------------
def normalize_function_ast(node):
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            child.id = "_"
    return node

def extract_functions_from_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            source = f.read()
        tree = ast.parse(source)
        funcs = [normalize_function_ast(node) for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        return [ast.dump(f) for f in funcs]
    except Exception:
        return []

def find_semantic_duplicates(file_paths):
    func_map = {}
    for fpath in file_paths:
        if not fpath.endswith(".py") or should_ignore(fpath):
            continue
        func_dumps = extract_functions_from_file(fpath)
        for fd in func_dumps:
            func_map.setdefault(fd, []).append(fpath)
    return {k: v for k, v in func_map.items() if len(v) > 1}

# ------------------ SCAN PHASE ------------------
def scan_project(root_dir):
    file_map = {}
    all_files = []
    empty_folders = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        if os.path.abspath(TRASH_DIR) in os.path.abspath(dirpath):
            continue

        # Collect empty folders
        if not filenames and not dirnames:
            empty_folders.append(dirpath)

        for fname in filenames:
            full_path = os.path.join(dirpath, fname)
            if should_ignore(full_path):
                continue

            # Treat empty files specially
            if os.path.getsize(full_path) == 0:
                key = "__EMPTY__:" + fname
            else:
                key = compute_file_hash(full_path) if USE_HASH_DETECTION else fname

            file_map.setdefault(key, []).append(full_path)
            all_files.append(full_path)

    return file_map, all_files, empty_folders

# ------------------ DETECTION PHASE ------------------
def detect_duplicates(file_map):
    return [paths for paths in file_map.values() if len(paths) > 1]

# ------------------ KEEPER SELECTION ------------------
def choose_keeper(group):
    non_vendor = [p for p in group if not is_vendor_path(p)]
    candidates = non_vendor if non_vendor else group
    keeper = min(candidates, key=lambda p: p.count(os.sep))
    return keeper

# ------------------ ACTION PHASE ------------------
def move_to_trash(path):
    rel_path = relative_path(path)
    target_path = os.path.join(TRASH_DIR, rel_path)
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    if os.path.isdir(path):
        shutil.move(path, target_path)
    else:
        shutil.move(path, target_path)
    return target_path

# ------------------ LOGGING ------------------
def log_move(original, moved):
    ensure_trash_dir()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "original": relative_path(original),
        "moved_to": relative_path(moved),
    }
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = []
    else:
        data = []
    data.append(entry)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ------------------ SUGGESTION PHASE ------------------
def prompt_user_for_duplicate_group(group, keeper, is_folder=False):
    type_label = " [EMPTY FOLDER]" if is_folder else ""
    print(f"\nDuplicate group found{type_label} (keeper marked [KEEP]):")
    for i, f in enumerate(group):
        mark = "[KEEP]" if f == keeper else "      "
        print(f"  [{i}] {mark} {relative_path(f)}")
    while True:
        choice = input("Move duplicates? [y/n/a/q]: ").strip().lower()
        if choice in ("y", "n", "a", "q"):
            return choice
        print("Invalid input. Enter y, n, a, or q.")

# ------------------ MAIN LOOP ------------------
def run_redundancy_checker():
    ensure_trash_dir()
    file_map, all_files, empty_folders = scan_project(PROJECT_ROOT)
    duplicates = detect_duplicates(file_map)

    move_all_remaining = False

    # Exact duplicates
    for group in duplicates:
        keeper = choose_keeper(group)
        to_consider = [p for p in group if p != keeper]
        if not to_consider:
            continue

        if not move_all_remaining:
            choice = prompt_user_for_duplicate_group(group, keeper)
            if choice == "q":
                print("Quitting redundancy checker.")
                return
            elif choice == "a":
                move_all_remaining = True
            elif choice == "n":
                continue

        for f in to_consider:
            target = move_to_trash(f)
            log_move(f, target)
            print(f"Moved: {relative_path(f)} → {relative_path(target)} (keeper: {relative_path(keeper)})")

    # Empty folders treated as duplicate groups of 1
    for folder in empty_folders:
        keeper = folder
        choice = prompt_user_for_duplicate_group([folder], keeper, is_folder=True)
        if choice in ("y", "a"):
            target = move_to_trash(folder)
            log_move(folder, target)
            print(f"Moved empty folder: {relative_path(folder)} → {relative_path(target)}")
        elif choice == "q":
            print("Quitting redundancy checker.")
            return

    # Semantic duplicates
    if CHECK_SEMANTIC_DUPLICATES:
        print("\nChecking for semantic (AST-based) duplicates in Python functions...")
        sem_dupes = find_semantic_duplicates(all_files)
        if not sem_dupes:
            print("No semantic duplicates found!")
        else:
            print(f"Found {len(sem_dupes)} semantic duplicate function group(s).")
            for func_ast, files in sem_dupes.items():
                print("\nFunctionally identical found in:")
                for f in files:
                    print(f"  {relative_path(f)}")

    print("\nRedundancy check complete.")
    print(f"Moved files and folders are logged in {LOG_FILE}")

# ------------------ EXPORT JSON (OPTIONAL) ------------------
def export_json_summary():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        summary_file = os.path.join(TRASH_DIR, "redundancy_summary.json")
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"JSON summary exported to {summary_file}")

# ------------------ ENTRY POINT ------------------
if __name__ == "__main__":
    run_redundancy_checker()
