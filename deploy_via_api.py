"""
Deploy bot to Railway using GraphQL API mutations that WORK.
"""
import json
import subprocess
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

client = httpx.Client(timeout=30.0)

def call(query):
    r = client.post(API_URL, json={"query": query}, headers=HEADERS)
    return r.json()

def gql(query):
    """Send a GraphQL query/mutation."""
    return call(query)

# Step 1: Update the service instance with image source and DOCKERFILE builder
print("=" * 60)
print("Step 1: Configure service with image source and Docker builder")
print("=" * 60)

# The service needs:
# - source.image: "python:3.11-slim" (base image that we can run commands on)
# - builder: NIXPACKS (to build from source) or just use image directly
# - startCommand: "python main.py"

# Try setting source with image using serviceInstanceUpdate
q = """
mutation {
    serviceInstanceUpdate(
        environmentId: "%s"
        serviceId: "%s"
        input: {
            source: { image: "python:3.11-slim" }
            startCommand: "sh -c 'pip install python-telegram-bot httpx && python main.py'"
        }
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)

result = call(q)
print(json.dumps(result, indent=2))

if result.get("data", {}).get("serviceInstanceUpdate") == True:
    print("\n✅ Service updated with image source!")
else:
    print("\n❌ Failed to update service")
    
# Step 2: Check if it triggered a deploy
print("\n" + "=" * 60)
print("Step 2: Check service status via CLI")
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
