"""
Check workspace/account status with both tokens
"""
import httpx
import json

NEW_TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
API_URL = "https://backboard.railway.app/graphql/v2"

def call(token, q):
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(API_URL, json={"query": q}, headers=headers)
        return resp.json()

# Test what the new token can access
print("=== New token: project info ===")
result = call(NEW_TOKEN, """
{
    project(id: "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf") {
        id
        name
        description
        services {
            edges {
                node {
                    id
                    name
                }
            }
        }
    }
}
""")
print(json.dumps(result, indent=2))

print("\n=== New token: service instance ===")
result = call(NEW_TOKEN, """
{
    service(id: "c024c16d-5b37-461c-a900-643a5462269c") {
        id
        name
        serviceInstances {
            id
            source {
                image
                repo
            }
            builder
            startCommand
        }
    }
}
""")
print(json.dumps(result, indent=2))

print("\n=== New token: environments ===")
result = call(NEW_TOKEN, """
{
    environment(id: "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d") {
        id
        name
    }
}
""")
print(json.dumps(result, indent=2))
