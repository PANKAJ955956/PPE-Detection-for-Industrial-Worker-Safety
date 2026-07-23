import os

ROOT_DIR = r"f:\NOIDA SEC 63\SMART BRIDGE PVT. LTD\PROJECTS\PPE_Detection_Project_Documentation FINAL\PROJECT FILE"
APP_DIR = os.path.join(ROOT_DIR, "backend", "app")

for dirpath, _, filenames in os.walk(APP_DIR):
    for filename in filenames:
        if filename.endswith(".py"):
            filepath = os.path.join(dirpath, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Perform imports replacement
            updated_content = content
            
            # Simple direct replacement cases
            updated_content = updated_content.replace("from backend.", "from backend.app.")
            updated_content = updated_content.replace("import backend.", "import backend.app.")
            
            if updated_content != content:
                print(f"Updating imports in: {filepath}")
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(updated_content)

print("Import paths fixed.")
