import os

def print_tree(start_path, prefix=""):
    """Recursively prints a folder tree starting from start_path."""
    entries = sorted(os.listdir(start_path))
    for i, entry in enumerate(entries):
        path = os.path.join(start_path, entry)
        connector = "└── " if i == len(entries) - 1 else "├── "
        print(prefix + connector + entry)
        if os.path.isdir(path):
            extension = "    " if i == len(entries) - 1 else "│   "
            print_tree(path, prefix + extension)

if __name__ == "__main__":
    # Automatically use the folder where this script resides
    folder_to_trace = os.path.dirname(os.path.abspath(__file__))
    print(f"Tracing folder: {folder_to_trace}\n")
    print_tree(folder_to_trace)
