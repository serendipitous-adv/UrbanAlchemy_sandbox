import os
import shutil
from datetime import datetime, date
import zipfile

# --------------------------
# Configuration
# --------------------------
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# Thumb drive path (update your drive letter)
THUMB_DRIVE_PATH = "E:\\UrbanAlchemy_Backup"
os.makedirs(THUMB_DRIVE_PATH, exist_ok=True)

# Folder for critical files
CRITICAL_DIR = os.path.join(THUMB_DRIVE_PATH, "critical_files")
os.makedirs(CRITICAL_DIR, exist_ok=True)

# Critical files to backup separately
CRITICAL_FILES = [".env", "config.json"]  # add other files if needed

# Safe zip config
SAFE_ZIP_NAME = f"UrbanAlchemy_Safe_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
SAFE_ZIP_PATH = os.path.join(THUMB_DRIVE_PATH, SAFE_ZIP_NAME)
EXCLUDE_DIRS = {'.venv_new', '.venv', '__pycache__', '.git', 'backups', 'zips'}
INCLUDE_EXTS = {'.py', '.txt', '.md', '.json'}
ENV_EXAMPLE_NAME = ".env.example"

# Full raw backup config
FULL_ZIP_NAME = f"UrbanAlchemy_Full_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
FULL_ZIP_PATH = os.path.join(THUMB_DRIVE_PATH, FULL_ZIP_NAME)

today = date.today().isoformat()

# --------------------------
# Backup critical files
# --------------------------
print("📄 Backing up critical files...")
for file_name in CRITICAL_FILES:
    src = os.path.join(PROJECT_DIR, file_name)
    if os.path.exists(src):
        dst = os.path.join(CRITICAL_DIR, f"{file_name}.{today}.backup")
        shutil.copy2(src, dst)
        print(f"✅ {file_name} -> {dst}")
print("✅ Critical files backup complete.\n")

# --------------------------
# Create safe project zip
# --------------------------
print(f"📦 Creating safe project zip -> {SAFE_ZIP_PATH} ...")
with zipfile.ZipFile(SAFE_ZIP_PATH, 'w', compression=zipfile.ZIP_DEFLATED, allowZip64=True) as zipf:
    for root, dirs, files in os.walk(PROJECT_DIR):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for file in files:
            abs_path = os.path.join(root, file)
            rel_path = os.path.relpath(abs_path, PROJECT_DIR)

            if file == ".env":
                zipf.writestr(ENV_EXAMPLE_NAME,
                              "# Copy this file to .env and fill in your secrets\nDISCORD_TOKEN=YOUR_TOKEN_HERE\n")
                continue

            if os.path.splitext(file)[1] in INCLUDE_EXTS or file.endswith(".env.example"):
                zipf.write(abs_path, rel_path)
print(f"✅ Safe project zip created: {SAFE_ZIP_PATH}\n")

# --------------------------
# Create full raw backup zip
# --------------------------
print(f"📦 Creating full raw backup zip -> {FULL_ZIP_PATH} ...")
with zipfile.ZipFile(FULL_ZIP_PATH, 'w', compression=zipfile.ZIP_DEFLATED, allowZip64=True) as zipf:
    for root, dirs, files in os.walk(PROJECT_DIR):
        for file in files:
            abs_path = os.path.join(root, file)
            rel_path = os.path.relpath(abs_path, PROJECT_DIR)
            zipf.write(abs_path, rel_path)
print(f"✅ Full raw project backup created: {FULL_ZIP_PATH}\n")

print("🎉 All backups complete! Everything is safely on your thumb drive.")
