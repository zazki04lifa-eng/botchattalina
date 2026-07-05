"""
Bootstrap script for Railway deployment.
This script:
1. Installs required dependencies
2. Writes the main bot code to /app/main.py
3. Runs it

The main.py code is embedded as a base64 string so we don't need to
upload any files separately.
"""
import base64
import os
import subprocess
import sys

# ── Configuration ──────────────────────────────────────────────────────────
# This will be replaced with the actual base64-encoded main.py at deploy time
MAIN_PY_B64 = "{{MAIN_PY_B64}}"

# ── Dependencies ───────────────────────────────────────────────────────────
REQUIREMENTS = [
    "python-telegram-bot>=21.0,<22.0",
    "httpx>=0.27.0,<1.0",
]


def main():
    print("[bootstrap] Installing dependencies...")
    for req in REQUIREMENTS:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", req],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    print("[bootstrap] Dependencies installed.")

    # Write main.py
    main_py_path = "/app/main.py"
    os.makedirs("/app", exist_ok=True)
    main_code = base64.b64decode(MAIN_PY_B64).decode("utf-8")
    with open(main_py_path, "w") as f:
        f.write(main_code)
    print(f"[bootstrap] Written {main_py_path} ({len(main_code)} bytes)")

    # Change to /app and add to Python path
    os.chdir("/app")
    if "/app" not in sys.path:
        sys.path.insert(0, "/app")

    # Run the bot
    print("[bootstrap] Starting bot...")
    import runpy
    runpy.run_path("/app/main.py", run_name="__main__")


if __name__ == "__main__":
    main()
