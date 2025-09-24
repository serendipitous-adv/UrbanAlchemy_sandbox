import os

# === Configuration ===
ROOT_DIR = os.path.abspath("../..")
EXCLUDE_DIRS = {".venv", ".venv_new", "node_modules", "__pycache__", ".git", ".vscode",
                ".idea", ".pytest_cache", "artifacts", "backups", "dist", "build"}
EXCLUDE_PATTERNS = {"openzeppelin", "ERC20", "IERC"}  # nested dependency folders
MAX_FILES = 5
MAX_FOLDERS = 10
COLLAPSE_THRESHOLD = 2  # collapse folders with <= 2 files

def should_exclude(folder_name, parent_path):
    """Skip top-level excluded dirs or nested dependency-like folders."""
    if folder_name in EXCLUDE_DIRS:
        return True
    return any(p in EXCLUDE_PATTERNS for p in os.path.join(parent_path, folder_name).split(os.sep))

def tree(dir_path, prefix=""):
    """Recursively print a lean file tree, collapsing small folders inline."""
    try:
        entries = sorted(os.listdir(dir_path))
    except PermissionError:
        return

    # Separate files and folders
    files = sorted(
        [f for f in entries if os.path.isfile(os.path.join(dir_path, f)) and f != "__init__.py"],
        key=lambda f: os.path.getmtime(os.path.join(dir_path, f)),
        reverse=True
    )
    folders = sorted(
        [f for f in entries if os.path.isdir(os.path.join(dir_path, f)) and not should_exclude(f, dir_path)]
    )

    # Print files (up to MAX_FILES)
    for i, f in enumerate(files[:MAX_FILES]):
        is_last_file = (i == len(files[:MAX_FILES]) - 1) and len(folders) == 0
        branch = "└── " if is_last_file else "├── "
        print(f"{prefix}{branch}{f}")
    if len(files) > MAX_FILES:
        print(f"{prefix}  ... !OF {os.path.basename(dir_path)}")

    # Print folders
    for i, folder in enumerate(folders[:MAX_FOLDERS]):
        folder_path = os.path.join(dir_path, folder)
        folder_entries = os.listdir(folder_path)
        folder_files = [f for f in folder_entries if os.path.isfile(os.path.join(folder_path, f)) and f != "__init__.py"]
        subfolders = [f for f in folder_entries if os.path.isdir(os.path.join(folder_path, f)) and not should_exclude(f, folder_path)]
        total_children = len(folder_files) + len(subfolders)

        # Skip completely empty folders
        if total_children == 0:
            continue

        is_last_folder = i == min(len(folders), MAX_FOLDERS) - 1
        branch = "└── " if is_last_folder else "├── "

        # Inline collapse small folders (only files, no subfolders)
        if len(folder_files) <= COLLAPSE_THRESHOLD and len(subfolders) == 0:
            if folder_files:
                print(f"{prefix}{branch}{folder}/ {', '.join(folder_files)}")
            else:
                print(f"{prefix}{branch}{folder}/")
        else:
            print(f"{prefix}{branch}{folder}/")
            new_prefix = prefix + ("    " if is_last_folder else "│   ")
            tree(folder_path, new_prefix)

    # Handle folders overflow
    if len(folders) > MAX_FOLDERS:
        print(f"{prefix}  ... !OF {os.path.basename(dir_path)}")

if __name__ == "__main__":
    print(f"{os.path.basename(ROOT_DIR)}/")
    tree(ROOT_DIR)
