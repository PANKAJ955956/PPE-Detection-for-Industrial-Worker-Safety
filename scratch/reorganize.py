import os
import shutil

ROOT_DIR = r"f:\NOIDA SEC 63\SMART BRIDGE PVT. LTD\PROJECTS\PPE_Detection_Project_Documentation FINAL\PROJECT FILE"
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
APP_DIR = os.path.join(BACKEND_DIR, "app")

# Directories to move
SUBDIRS = ["config", "core", "database", "middleware", "models", "repositories", "schemas", "services"]

os.makedirs(APP_DIR, exist_ok=True)

# 1. Move directories
for subdir in SUBDIRS:
    src = os.path.join(BACKEND_DIR, subdir)
    dst = os.path.join(APP_DIR, subdir)
    if os.path.exists(src) and not os.path.exists(dst):
        print(f"Moving {src} to {dst}")
        shutil.move(src, dst)

# 2. Rename routers -> api
routers_src = os.path.join(BACKEND_DIR, "routers")
api_dst = os.path.join(APP_DIR, "api")
if os.path.exists(routers_src) and not os.path.exists(api_dst):
    print(f"Renaming {routers_src} to {api_dst}")
    shutil.move(routers_src, api_dst)

# 3. Move main.py
main_src = os.path.join(BACKEND_DIR, "main.py")
main_dst = os.path.join(APP_DIR, "main.py")
if os.path.exists(main_src) and not os.path.exists(main_dst):
    print(f"Moving {main_src} to {main_dst}")
    shutil.move(main_src, main_dst)

print("Restructuring completed.")
