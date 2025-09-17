import os
import shutil

# Set your project root directory
PROJECT_ROOT = r"C:\Users\charl\PycharmProjects\UrbanAlchemy_sandbox"

# File patterns and directories to remove
FILE_PATTERNS = ['.bak', '.swp', '.swo', '.log', '.pyc', '~']
DIR_NAMES = ['__pycache__', '.idea', '.vscode']

def delete_files():
    for root, dirs, files in os.walk(PROJECT_ROOT):
        # Delete files matching patterns
        for file in files:
            if any(file.endswith(pattern) for pattern in FILE_PATTERNS):
                file_path = os.path.join(root, file)
                print(f"Deleting file: {file_path}")
                os.remove(file_path)
        # Delete directories
        for dir_name in dirs:
            if dir_name in DIR_NAMES:
                dir_path = os.path.join(root, dir_name)
                print(f"Deleting directory: {dir_path}")
                shutil.rmtree(dir_path)

if __name__ == "__main__":
    delete_files()
    print("Cleanup complete!")
