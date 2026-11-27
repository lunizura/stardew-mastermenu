"""
Automated PyInstaller Build & Desktop Deployment Script
Compiles Stardew Valley MasterMenu into a single, standalone .exe
with embedded CustomTkinter assets, and places it directly onto the Desktop.
"""

import os
import sys
import shutil
import subprocess
import customtkinter

def build():
    print("=== STARTING STANDALONE .EXE BUILD ===")
    project_dir = os.path.abspath(os.path.dirname(__file__))
    ctk_dir = os.path.dirname(customtkinter.__file__)
    print(f"Project Directory: {project_dir}")
    print(f"CustomTkinter Directory: {ctk_dir}")

    icon_path = os.path.join(project_dir, "assets", "app_icon.ico")
    assets_dir = os.path.join(project_dir, "assets")

    # Build command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        "--name=StardewMasterMenu",
        f"--icon={icon_path}",
        f"--add-data={ctk_dir};customtkinter",
        f"--add-data={assets_dir};assets",
        "--clean",
        os.path.join(project_dir, "app.py")
    ]

    print("\nRunning PyInstaller...")
    res = subprocess.run(cmd, cwd=project_dir)
    if res.returncode != 0:
        print(f"Build failed with return code {res.returncode}")
        return False

    built_exe = os.path.join(project_dir, "dist", "StardewMasterMenu.exe")
    if not os.path.exists(built_exe):
        print(f"Error: Expected binary not found at {built_exe}")
        return False

    size_mb = os.path.getsize(built_exe) / (1024 * 1024)
    print(f"\nSuccessfully compiled standalone .exe: {built_exe} ({size_mb:.2f} MB)")

    # Copy to Desktop
    user_profile = os.environ.get("USERPROFILE", os.path.expanduser("~"))
    desktop_dir = os.path.join(user_profile, "Desktop")
    if os.path.exists(desktop_dir):
        desktop_dest = os.path.join(desktop_dir, "StardewMasterMenu.exe")
        print(f"Copying executable to Desktop: {desktop_dest}")
        shutil.copy2(built_exe, desktop_dest)
        print("Desktop shortcut / binary deployed successfully!")
    else:
        print(f"Notice: Desktop directory not found at {desktop_dir}")

    return True

if __name__ == "__main__":
    success = build()
    sys.exit(0 if success else 1)
