"""
Try Railway API with the session token from config instead of the API token.
"""
import json
import httpx

SESSION_TOKEN = "PgixxZMpQqPbfrxS4a4xHYRGCzfw6jYA2MltdYv4vNK"
API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"

def try_token(name: str, token: str):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    with httpx.Client(timeout=15.0) as client:
        # Try query
        q = """{ project(id: "%s") { id name } }""" % "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
        resp = client.post(API_URL, json={"query": q}, headers=headers)
        print(f"\n=== {name} - Query ===")
        print(json.dumps(resp.json(), indent=2)[:500])
        
        # Try serviceInstanceUpdate
        q2 = """
        mutation {
            serviceInstanceUpdate(
                environmentId: "%s"
                serviceId: "%s"
                input: {
                    startCommand: "echo test123"
                }
            )
        }
        """ % (ENVIRONMENT_ID, SERVICE_ID)
        resp2 = client.post(API_URL, json={"query": q2}, headers=headers)
        print(f"\n=== {name} - serviceInstanceUpdate ===")
        print(json.dumps(resp2.json(), indent=2)[:500])
        
        # Try serviceInstanceDeployV2
        q3 = """
        mutation {
            serviceInstanceDeployV2(environmentId: "%s", serviceId: "%s")
        }
        """ % (ENVIRONMENT_ID, SERVICE_ID)
        resp3 = client.post(API_URL, json={"query": q3}, headers=headers)
        print(f"\n=== {name} - serviceInstanceDeployV2 ===")
        print(json.dumps(resp3.json(), indent=2)[:500])

# Try both tokens
try_token("SESSION_TOKEN", SESSION_TOKEN)
try_token("API_TOKEN", API_TOKEN)
