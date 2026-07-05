"""
Test the new Railway token against the API
"""
import httpx
import json
import sys

TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
API_URL = "https://backboard.railway.app/graphql/v2"

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

def call(q: str) -> dict:
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(API_URL, json={"query": q}, headers=HEADERS)
        return {"status": resp.status_code, "body": resp.text[:2000], "json": resp.json() if resp.text else {}}

# Query 1: Who am I?
print("=== Test 1: me query ===")
result = call("{ me { id name email } }")
print(f"Status: {result['status']}")
print(json.dumps(result['json'], indent=2))

# Query 2: Try with project from old account
print("\n=== Test 2: Try old project ===")
result = call("""{ project(id: "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf") { id name } }""")
print(f"Status: {result['status']}")
print(json.dumps(result['json'], indent=2))
