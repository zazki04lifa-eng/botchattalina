"""
Try serviceInstanceDeployV2 with correct format.
Returns String! - so no selection needed.
Takes environmentId + serviceId only (no input argument).
"""
import json
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

def call(query: str) -> dict:
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()

# Correct format - no selection, no input
q = """
mutation {
    serviceInstanceDeployV2(
        environmentId: "%s"
        serviceId: "%s"
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)

print("Calling serviceInstanceDeployV2...")
result = call(q)
print(json.dumps(result, indent=2))

if result.get("data"):
    val = result["data"].get("serviceInstanceDeployV2")
    if val:
        print(f"SUCCESS! Deployment ID: {val}")
    else:
        print(f"Returned null/empty: {val}")
elif result.get("errors"):
    for err in result.get("errors", []):
        msg = err.get("message", "")
        print(f"Error: {msg}")
        if "restricted" in msg.lower():
            print("Still blocked by workspace restriction")
