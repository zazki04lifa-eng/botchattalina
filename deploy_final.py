"""
Final deployment attempt - try multiple approaches to deploy via Railway API.
"""
import json
import os
import subprocess
import sys

import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

client = httpx.Client(timeout=30.0)


def call(query: str) -> dict:
    r = client.post(API_URL, json={"query": query}, headers=HEADERS)
    return r.json()


# ── Step 1: Configure the service with correct Builder + Start Command ──
def step1_configure_service():
    print("=" * 60)
    print("STEP 1: Configure service with NIXPACKS builder")
    print("=" * 60)

    q = """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                builder: NIXPACKS
                startCommand: "python main.py"
                rootDirectory: "telegram-deepseek-bot"
            }
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID)

    result = call(q)
    print(json.dumps(result, indent=2))

    if result.get("data", {}).get("serviceInstanceUpdate") == True:
        print("✅ Service configuration updated successfully!")
        return True
    else:
        print("❌ Failed to update service configuration")
        return False


# ── Step 2: Try to redeploy ──
def step2_try_railway_up():
    print("\n" + "=" * 60)
    print("STEP 2: Try railway up")
    print("=" * 60)

    railway = r'C:\Users\ASUS 409\AppData\Local\hermes\node\railway.cmd'
    dir_path = r'C:\Users\ASUS 409\Downloads\AIFF\telegram-deepseek-bot'

    result = subprocess.run(
        [railway, "up", "--detach", "-y"],
        cwd=dir_path,
        capture_output=True,
        text=True,
        timeout=120,
    )

    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)
    print("Exit code:", result.returncode)

    return result.returncode == 0


# ── Step 3: Check if service has deployments ──
def step3_check_status():
    print("\n" + "=" * 60)
    print("STEP 3: Check service status")
    print("=" * 60)

    railway = r'C:\Users\ASUS 409\AppData\Local\hermes\node\railway.cmd'
    dir_path = r'C:\Users\ASUS 409\Downloads\AIFF\telegram-deepseek-bot'

    result = subprocess.run(
        [railway, "status"],
        cwd=dir_path,
        capture_output=True,
        text=True,
        timeout=30,
    )

    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

    return result.stdout


# ── Step 4: Try Environment Variable check ──
def step4_check_env_vars():
    print("\n" + "=" * 60)
    print("STEP 4: Check environment variables")
    print("=" * 60)

    railway = r'C:\Users\ASUS 409\AppData\Local\hermes\node\railway.cmd'
    dir_path = r'C:\Users\ASUS 409\Downloads\AIFF\telegram-deepseek-bot'

    result = subprocess.run(
        [railway, "variable", "list", "--json"],
        cwd=dir_path,
        capture_output=True,
        text=True,
        timeout=30,
    )

    try:
        data = json.loads(result.stdout)
        print(json.dumps(data, indent=2))
    except:
        print("STDOUT:", result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)


if __name__ == "__main__":
    # Configure first
    configured = step1_configure_service()

    if configured:
        # Try railway up
        deployed = step2_try_railway_up()

        if not deployed:
            # Check what happened
            print("\n⚠️  railway up failed. Let me check the status...")
            step3_check_status()

    print("\n" + "=" * 60)
    print("Checking final state...")
    print("=" * 60)
    step3_check_status()
    step4_check_env_vars()
