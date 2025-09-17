"""
========================================================================
Zip Project Tool - UrbanAlchemy
========================================================================

Purpose:
This script automates the process of creating a zipped archive of the
entire project folder. It is designed to make backups, versioned archives,
or project uploads simple and repeatable.

Key Features:
- Automatically detects the project root (based on the location of this script).
- Creates a dedicated 'zips' folder to store generated archives.
- Appends a timestamp to each zip file to prevent overwriting and enable versioning.
- Cross-platform compatible (Windows, macOS, Linux).
- Lightweight and easy to integrate into PyCharm or other IDEs.

Usage:
1. Place this script in the root folder of your project.
2. Run it in PyCharm or from the terminal:
       python zip_project.py
3. Check the 'zips' folder for the newly created zip archive.

Optional Enhancements:
- Exclude virtual environment or IDE-specific folders (e.g., '.venv', '.idea').
- Add command-line arguments to zip only specific subfolders.
- Schedule automatic backups using OS task schedulers.

Author: [Your Name]
Date: [YYYY-MM-DD]
========================================================================
"""

import shutil
import os
from datetime import datetime

# --------------------------
# Configuration
# --------------------------

# Get the absolute path to the folder where this script resides.
# This assumes the script is placed in the root of your project.
project_folder = os.path.dirname(os.path.abspath(__file__))

# Define where the zip files will be saved.
# Creates a 'zips' folder inside your project root if it doesn't exist.
output_folder = os.path.join(project_folder, "zips")
os.makedirs(output_folder, exist_ok=True)  # Ensure the output folder exists

# Create a timestamp for the zip file name (format: YYYYMMDD_HHMMSS)
# This allows versioned zips so previous archives are not overwritten.
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Define the final zip file name, including timestamp
zip_name = f"UrbanAlchemy_sandbox_{timestamp}.zip"
zip_path = os.path.join(output_folder, zip_name)

# --------------------------
# Create the zip
# --------------------------

# shutil.make_archive creates a zip file from a folder.
# Arguments:
#   1. The base name for the zip (without '.zip')
#   2. The format ('zip')
#   3. The folder to compress
shutil.make_archive(zip_path.replace(".zip",""), 'zip', project_folder)

# Print confirmation with the full path to the newly created zip
print(f"✅ Project zipped successfully: {zip_path}")
