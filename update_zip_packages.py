import os
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))

def create_compact_zip(zip_path, include_dirs, include_files):
    print(f"Creating {zip_path}...")
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f in include_files:
            fp = os.path.join(ROOT, f)
            if os.path.exists(fp):
                zf.write(fp, arcname=f)
        for d in include_dirs:
            dp = os.path.join(ROOT, d)
            if os.path.exists(dp):
                for root, dirs, files in os.walk(dp):
                    # Filter out unwanted directories
                    dirs[:] = [sub for sub in dirs if sub not in ['__pycache__', '.pytest_cache', '.git', 'node_modules', '.venv']]
                    for file in files:
                        if file.endswith(('.pyc', '.pyo', '.tmp')):
                            continue
                        full_p = os.path.join(root, file)
                        rel_p = os.path.relpath(full_p, ROOT)
                        zf.write(full_p, arcname=rel_p)
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"Completed {zip_path}: {size_mb:.2f} MB")

include_files = [
    "app.py", "gradio_app.py", "api_server.py", "workflow_node_engine.py",
    "final_health_checkup.py", "requirements.txt", "Dockerfile", "docker-compose.yml",
    "salesai.db", ".env.example", "README.md"
]
include_dirs = [
    "Tab1_SalesFlow_N8N",
    "Tab2_SalesAI_Agents",
    "Industry_Workflows",
    "tools",
    "data"
]

create_compact_zip(os.path.join(ROOT, "SalesFlow_AI_Gemini_Review.zip"), include_dirs, include_files)
print("Done updating SalesFlow_AI_Gemini_Review.zip")
