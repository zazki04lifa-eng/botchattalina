"""
Try to deploy with correct GraphQL syntax
"""
import httpx
import json

NEW_TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
SERVICE_INSTANCE_ID = "0e07fa87-4071-425a-9b0a-d1cf3e83872d"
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

# 1. Try serviceInstanceUpdate with correct argument positions
print("=== Try 1: serviceInstanceUpdate (image) ===")
q = """
mutation {
    serviceInstanceUpdate(
        environmentId: "%s"
        serviceId: "%s"
        input: {
            source: { image: "python:3.11-slim" }
            startCommand: "python main.py"
        }
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(q, "update image + cmd")

# 2. Try with DOCKERFILE builder
print("\n=== Try 2: serviceInstanceUpdate (DOCKERFILE) ===")
q = """
mutation {
    serviceInstanceUpdate(
        environmentId: "%s"
        serviceId: "%s"
        input: {
            builder: DOCKERFILE
            dockerfilePath: "Dockerfile"
            startCommand: "python main.py"
        }
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(q, "update builder")

# 3. Check what the ServiceInstanceUpdateInput type accepts
print("\n=== Try 3: Schema introspection ===")
q = """
{
    __type(name: "ServiceInstanceUpdateInput") {
        name
        inputFields {
            name
            type {
                name
                kind
            }
        }
    }
}
"""
call(q, "schema input type")

# 4. Check what the Mutation type offers
print("\n=== Try 4: Mutation fields ===")
q = """
{
    __schema {
        mutationType {
            name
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
}
"""
call(q, "mutation fields")

# 5. Check the service instance full details
print("\n=== Try 5: Service instance full detail ===")
q = """
{
    serviceInstance(id: "%s") {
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
""" % SERVICE_INSTANCE_ID
call(q, "instance detail")
