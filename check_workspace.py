"""
Check workspace status with correct field names.
"""
import json
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
WORKSPACE_ID = "98a1663d-4109-4407-98ca-0e9bbdbcc7a3"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

def call(query: str) -> dict:
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()

# Query my account info
q1 = """
{
    me {
        id
        name
        email
        workspaces {
            id
            name
            plan
            subscriptionModel {
                id
                status
                plan {
                    id
                    name
                }
            }
            banReason
        }
    }
}
"""

print("=== Account Info ===")
result = call(q1)
print(json.dumps(result, indent=2))

# Try workspace query
q2 = """
{
    workspace(workspaceId: "%s") {
        id
        name
        plan
        banReason
    }
}
""" % WORKSPACE_ID

print("\n=== Workspace Info ===")
result = call(q2)
print(json.dumps(result, indent=2))
