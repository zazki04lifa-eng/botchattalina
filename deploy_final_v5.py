"""
Try deployment restart (Boolean return type)
"""
import httpx
import json

NEW_TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"

def call(token, query, desc=""):
    HEADERS = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        result = resp.json()
        errors = result.get("errors", [])
        if errors:
            print(f"[{desc}] ERROR: {errors[0]['message'][:500]}")
        else:
            print(f"[{desc}] OK: {json.dumps(result.get('data', {}))[:1000]}")
        return result

# 1. deploymentRestart (Boolean - no subfields)
print("=== deploymentRestart ===")
q = """
mutation {
    deploymentRestart(
        environmentId: "%s"
        serviceId: "%s"
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(NEW_TOKEN, q, "restart")

# 2. deploymentStop (Boolean?)
print("\n=== deploymentStop ===")
q = """
mutation {
    deploymentStop(
        environmentId: "%s"
        serviceId: "%s"
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(NEW_TOKEN, q, "stop")

# 3. Check workspace for restriction info
print("\n=== Workspace plan ===")
q = """
{
    workspace(workspaceId: "98a1663d-4109-4407-98ca-0e9bbdbcc7a3") {
        id
        name
        plan
    }
}
"""
OLD_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
call(OLD_TOKEN, q, "workspace plan")

# 4. Try me with old token
print("\n=== Me (old token) ===")
q = "{ me { id name email } }"
call(OLD_TOKEN, q, "me old")

# 5. Check the new token's scopes - what can it do?
print("\n=== Query deployments ===")
q = """
{
    deployments(environmentId: "%s", serviceId: "%s", last: 5) {
        edges {
            node {
                id
                status
                createdAt
            }
        }
    }
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(NEW_TOKEN, q, "deployments")
