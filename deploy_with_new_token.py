"""
Try to deploy using the new project-scoped token
The new token can access the project, so maybe it can also trigger deployments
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
            print(f"[{desc}] ERROR: {errors[0]['message'][:200]}")
        else:
            print(f"[{desc}] OK: {json.dumps(result.get('data', {}))[:500]}")
        return result

# 1. Try serviceInstanceUpdate with DOCKERFILE builder
print("=== Try 1: serviceInstanceUpdate (DOCKERFILE) ===")
call(f"""
mutation {{
    serviceInstanceUpdate(
        environmentId: "{ENVIRONMENT_ID}"
        serviceId: "{SERVICE_ID}"
        input {{
            builder: DOCKERFILE
            dockerfilePath: "Dockerfile"
            startCommand: "python main.py"
        }}
    )
}}
""", "serviceInstanceUpdate")

# 2. Try environmentDeploy
print("\n=== Try 2: environmentDeploy ===")
call(f"""
mutation {{
    environmentDeploy(environmentId: "{ENVIRONMENT_ID}") {{
        id
        status
    }}
}}
""", "environmentDeploy")

# 3. Try serviceDeploy
print("\n=== Try 3: serviceDeploy ===")
call(f"""
mutation {{
    serviceDeploy(serviceId: "{SERVICE_ID}", environmentId: "{ENVIRONMENT_ID}") {{
        id
        status
    }}
}}
""", "serviceDeploy")

# 4. Check current deployments to see what failed
print("\n=== Try 4: Check latest deployments ===")
call(f"""
{{
    deployments(serviceId: "{SERVICE_ID}", environmentId: "{ENVIRONMENT_ID}", last: 3) {{
        edges {{
            node {{
                id
                status
                createdAt
            }}
        }}
    }}
}}
""", "deployments")
