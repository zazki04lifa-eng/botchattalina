"""
Try with correct argument names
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
            print(f"[{desc}] ERROR: {errors[0]['message'][:400]}")
        else:
            print(f"[{desc}] OK: {json.dumps(result.get('data', {}))[:1000]}")
        return result

def call(query, desc=""):
    return call_with_token(NEW_TOKEN, query, desc)

# 1. Check deploymentRedeploy args
print("=== Check deploymentRedeploy args ===")
q = """
{
    __type(name: "Mutation") {
        fields {
            name
            args {
                name
                type {
                    name
                    kind
                }
            }
        }
    }
}
"""
result = call(q, "all mutations with args")

# 2. Try workspace query with correct fields
print("\n=== Workspace info ===")
q = """
{
    workspace(workspaceId: "98a1663d-4109-4407-98ca-0e9bbdbcc7a3") {
        id
        name
        plan
        isRestricted
    }
}
"""
call_with_token(OLD_TOKEN, q, "workspace info")

# 3. Try deploymentRestart
print("\n=== Try deploymentRestart ===")
q = """
mutation {
    deploymentRestart(
        environmentId: "%s"
        serviceId: "%s"
    ) {
        id
        status
    }
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(q, "restart")

# 4. Try customerCreateFreePlanSubscription (Boolean)
print("\n=== Try free plan subscription ===")
q = """
mutation {
    customerCreateFreePlanSubscription(
        input: {
            workspaceId: "98a1663d-4109-4407-98ca-0e9bbdbcc7a3"
        }
    )
}
"""
call_with_token(OLD_TOKEN, q, "free sub")
