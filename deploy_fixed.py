"""
Try to deploy using the new project-scoped token with correct GraphQL syntax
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
            print(f"[{desc}] OK: {json.dumps(result.get('data', {}))[:800]}")
        return result

# 1. First, query the service instance to understand its configuration
print("=== Query: service details ===")
call(f"""
{{
    service(id: "{SERVICE_ID}") {{
        id
        name
        serviceInstances {{
            edges {{
                node {{
                    id
                }}
            }}
        }}
    }}
}}
""", "service detail")

# 2. Try to update the service instance with DOCKERFILE builder
# The correct syntax for serviceInstanceUpdate
print("\n=== Try: serviceInstanceUpdate ===")
call(f"""
mutation {{
    serviceInstanceUpdate(
        input: {{
            environmentId: "{ENVIRONMENT_ID}"
            serviceId: "{SERVICE_ID}"
            builder: DOCKERFILE
            dockerfilePath: "Dockerfile"
            startCommand: "python main.py"
        }}
    )
}}
""", "serviceInstanceUpdate")

# 3. Check what mutations are available
print("\n=== Query: Available mutations ===")
call(f"""
{{
    __schema {{
        mutationTypes {{
            name
            fields {{
                name
                args {{
                    name
                    type {{
                        name
                        kind
                    }}
                }}
            }}
        }}
    }}
}}
""", "schema mutations")

# 4. Try templateDeploy
print("\n=== Try: templateDeploy ===")
call(f"""
mutation {{
    templateDeploy(
        projectId: "{PROJECT_ID}"
        environmentId: "{ENVIRONMENT_ID}"
    ) {{
        id
        status
    }}
}}
""", "templateDeploy")
