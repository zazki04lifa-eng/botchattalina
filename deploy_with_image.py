"""
Deploy bot to Railway using Docker image source.
Strategy:
1. Remove the failed deployment via API
2. Configure service with image source via API (works!)
3. Try to trigger deployment
"""
import json
import subprocess
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
DEPLOYMENT_ID = "588692b6-4220-4834-b779-c38c3dc13a9d"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

def call(query: str) -> dict:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()

railway = r'C:\Users\ASUS 409\AppData\Local\hermes\node\railway.cmd'
dir_path = r'C:\Users\ASUS 409\Downloads\AIFF\telegram-deepseek-bot'

def rail(args: list[str]) -> subprocess.CompletedProcess:
    result = subprocess.run(
        [railway] + args,
        cwd=dir_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result


# The bootstrap_main.py content as a string - we'll encode it
import base64
with open("bootstrap_main.py", "r") as f:
    bootstrap_content = f.read()

# We need to replace the placeholder with actual encoded main.py
with open("main.py", "rb") as f:
    main_py_b64 = base64.b64encode(f.read()).decode("ascii")

bootstrap_final = bootstrap_content.replace("{{MAIN_PY_B64}}", main_py_b64)

# Encode the entire bootstrap script as base64 for embedding in startCommand
bootstrap_b64 = base64.b64encode(bootstrap_final.encode()).decode("ascii")

print(f"bootstrap_main.py encoded: {len(bootstrap_b64)} chars")
print(f"main.py encoded: {len(main_py_b64)} chars")

# The start command will decode and run the bootstrap
# startCommand: python -c "import base64;exec(base64.b64decode('...').decode())"
# But that has to be properly escaped in the GraphQL JSON...

# Actually let's try a simpler approach - embed the startCommand directly

# Step 1: Remove the failed deployment
print("=" * 60)
print("Step 1: Remove failed deployment via API")
print("=" * 60)

q = """
mutation {
    deploymentRemove(id: "%s")
}
""" % DEPLOYMENT_ID

result = call(q)
print(json.dumps(result, indent=2))
if result.get("data", {}).get("deploymentRemove") == True:
    print("Deployment removed!")
else:
    print("Failed to remove deployment")

# Step 2: Update service instance with image source and bootstrap command
print("\n" + "=" * 60)
print("Step 2: Configure service with Docker image and bootstrap command")
print("=" * 60)

# Create a minimal start command that installs deps and runs the bot
# We'll use the URL approach - encode the main.py in the command
main_b64_for_cmd = main_py_b64

start_cmd = (
    f"python -c \"import base64,sys,os; "
    f"code=base64.b64decode('{main_b64_for_cmd}').decode(); "
    f"os.makedirs('/app',exist_ok=True); "
    f"open('/app/main.py','w').write(code); "
    f"os.chdir('/app'); "
    f"sys.path.insert(0,'/app'); "
    f"__import__('pip').main(['install','-q','python-telegram-bot','httpx']); "
    f"exec(open('/app/main.py').read())\""
)

print(f"Start command length: {len(start_cmd)} chars")

q2 = """
mutation {
    serviceInstanceUpdate(
        environmentId: "%s"
        serviceId: "%s"
        input: {
            source: { image: "python:3.11-slim" }
            startCommand: %s
        }
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID, json.dumps(start_cmd))

result = call(q2)
print(json.dumps(result, indent=2))
if result.get("data", {}).get("serviceInstanceUpdate") == True:
    print("Service configured with image and bootstrap command!")
else:
    print("Failed to configure service")

# Step 3: Check if this triggered anything
print("\n" + "=" * 60)
print("Step 3: Check if deployment was triggered")
print("=" * 60)

result = rail(["deployment", "list", "--json"])
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)

# Step 4: Try railway redeploy
print("\n" + "=" * 60)
print("Step 4: Try railway redeploy")
print("=" * 60)

result = rail(["redeploy", "--yes"])
print("STDOUT:", result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)
