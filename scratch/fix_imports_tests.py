import os

ROOT_DIR = r"f:\NOIDA SEC 63\SMART BRIDGE PVT. LTD\PROJECTS\PPE_Detection_Project_Documentation FINAL\PROJECT FILE"
TESTS_DIR = os.path.join(ROOT_DIR, "backend", "tests")
SCRIPTS_DIR = os.path.join(ROOT_DIR, "scripts")

for folder in [TESTS_DIR, SCRIPTS_DIR]:
    if not os.path.exists(folder):
        continue
    for dirpath, _, filenames in os.walk(folder):
        for filename in filenames:
            if filename.endswith(".py"):
                filepath = os.path.join(dirpath, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                updated_content = content.replace("from backend.", "from backend.app.")
                updated_content = updated_content.replace("import backend.", "import backend.app.")
                
                if updated_content != content:
                    print(f"Updating: {filepath}")
                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(updated_content)

print("Import paths fixed in tests and scripts.")
