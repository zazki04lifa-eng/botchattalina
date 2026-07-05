"""
Try deployment triggers and check workspace restriction
"""
import httpx
import json

NEW_TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
OLD_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"

def call_with_token(token, query, desc=""):
    HEADERS = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        result = resp.json()
        errors = result.get("errors", [])
        if errors:
            print(f"[{desc}] ERROR: {errors[0]['message'][:300]}")
        else:
            print(f"[{desc}] OK: {json.dumps(result.get('data', {}))[:1000]}")
        return result

# 1. Try deploymentRedeploy with new token
print("=== Try: deploymentRedeploy ===")
q = """
mutation {
    deploymentRedeploy(
        environmentId: "%s"
        serviceId: "%s"
    ) {
        id
        status
    }
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call_with_token(NEW_TOKEN, q, "redeploy new token")

# 2. Try with OLD token too
print("\n=== Try: deploymentRedeploy (old token) ===")
call_with_token(OLD_TOKEN, q, "redeploy old token")

# 3. Try deploymentTriggerCreate
print("\n=== Try: deploymentTriggerCreate ===")
q = """
mutation {
    deploymentTriggerCreate(
        input: {
            environmentId: "%s"
            serviceId: "%s"
        }
    ) {
        id
    }
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call_with_token(NEW_TOKEN, q, "trigger create")

# 4. Check workspace info with OLD token (it has user-level access)
print("\n=== Workspace info (old token) ===")
q = """
{
    workspace(workspaceId: "98a1663d-4109-4407-98ca-0e9bbdbcc7a3") {
        id
        name
        plan
        banReason
        isBanned
        isRestricted
    }
}
"""
call_with_token(OLD_TOKEN, q, "workspace")

# 5. Try customerCreateFreePlanSubscription
print("\n=== Try: customerCreateFreePlanSubscription (new token) ===")
q = """
mutation {
    customerCreateFreePlanSubscription(
        input: {
            workspaceId: "98a1663d-4109-4407-98ca-0e9bbdbcc7a3"
        }
    ) {
        id
        status
    }
}
"""
call_with_token(NEW_TOKEN, q, "free sub new token")

print("\n=== Try: customerCreateFreePlanSubscription (old token) ===")
call_with_token(OLD_TOKEN, q, "free sub old token")
