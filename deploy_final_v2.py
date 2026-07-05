"""
Final deployment attempt with correct schema
"""
import httpx
import json

NEW_TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {"Authorization": f"Bearer {NEW_TOKEN}", "Content-Type": "application/json"}

def call(query, desc=""):
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        result = resp.json()
        errors = result.get("errors", [])
        if errors:
            print(f"[{desc}] ERROR: {errors[0]['message'][:300]}")
        else:
            print(f"[{desc}] OK: {json.dumps(result.get('data', {}))[:1000]}")
        return result

# 1. Check Builder enum values
print("=== Check Builder enum ===")
q = """
{
    __type(name: "Builder") {
        name
        enumValues {
            name
        }
    }
}
"""
call(q, "builder enum")

# 2. Check what other deploy-related mutations exist from the schema
print("\n=== Look for deploy mutations ===")
q = """
{
    __schema {
        mutationType {
            fields {
                name
            }
        }
    }
}
"""
call(q, "all mutations")

# 3. Check workspace status
print("\n=== Check workspace ===")
q = """
{
    project(id: "%s") {
        id
        name
    }
}
""" % PROJECT_ID
call(q, "project")

# 4. Try to check the service instance through the service query
print("\n=== Service with instances ===")
q = """
{
    service(id: "%s") {
        id
        name
        serviceInstances {
            edges {
                node {
                    id
                    builder
                    dockerfilePath
                    startCommand
                    source {
                        image
                        repo
                    }
                }
            }
        }
    }
}
""" % SERVICE_ID
call(q, "service instances")
