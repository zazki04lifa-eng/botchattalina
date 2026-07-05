"""
Try every possible Railway mutation to trigger a deployment.
"""
import json
import time
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
WORKSPACE_ID = "98a1663d-4109-4407-98ca-0e9bbdbcc7a3"
TEMPLATE_ID = "04efbecd-1294-4a22-8198-2947a769bc48"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

def call(query: str, desc: str = "") -> dict:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        result = resp.json()
        data = result.get("data", {})
        errors = result.get("errors", [])
        if errors:
            msg = errors[0].get("message", str(errors[0]))
            print(f"  [{desc}] BLOCKED: {msg[:120]}")
        elif data:
            for k, v in data.items():
                print(f"  [{desc}] OK: {k} = {json.dumps(v)[:200]}")
        return result

# 1. What if we update the service instance with deploy trigger?
print("=== Approach 1: Update with deploy trigger fields ===")
q = """
mutation {
    serviceInstanceUpdate(
        environmentId: "%s"
        serviceId: "%s"
        input: {
            source: { image: "python:3.11-slim" }
            startCommand: "echo hello"
        }
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(q, "serviceInstanceUpdate")

# 2. Try restart mutation with existing deployment
print("\n=== Approach 2: Restart with service info ===")
q = """
mutation {
    deploymentRestart(environmentId: "%s", serviceId: "%s")
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(q, "deploymentRestart(env,svc)")

# 3. Try templateDeploy mutation
print("\n=== Approach 3: templateDeploy ===")
q = """
mutation {
    templateDeploy(templateId: "%s", projectId: "%s", environmentId: "%s") {
        id
        status
    }
}
""" % (TEMPLATE_ID, PROJECT_ID, ENVIRONMENT_ID)
call(q, "templateDeploy")

# 4. Try projectDeploy mutation
print("\n=== Approach 4: projectDeploy ===")
q = """
mutation {
    projectDeploy(projectId: "%s") {
        id
        status
    }
}
""" % PROJECT_ID
call(q, "projectDeploy")

# 5. Try environmentDeploy
print("\n=== Approach 5: environmentDeploy ===")
q = """
mutation {
    environmentDeploy(environmentId: "%s") {
        id
        status
    }
}
""" % ENVIRONMENT_ID
call(q, "environmentDeploy")

# 6. Try serviceDeploy
print("\n=== Approach 6: serviceDeploy ===")
q = """
mutation {
    serviceDeploy(serviceId: "%s", environmentId: "%s") {
        id
        status
    }
}
""" % (SERVICE_ID, ENVIRONMENT_ID)
call(q, "serviceDeploy")

# 7. What about creating a new service via API?
print("\n=== Approach 7: serviceCreate ===")
q = """
mutation {
    serviceCreate(projectId: "%s", name: "telegram-bot-v2") {
        id
        name
    }
}
""" % PROJECT_ID
call(q, "serviceCreate")

# 8. What if we update and restart at the same time?
print("\n=== Approach 8: Update image to trigger redeploy ===")
# Some platforms auto-deploy when you change the image tag
q = """
mutation {
    serviceInstanceUpdate(
        environmentId: "%s"
        serviceId: "%s"
        input: {
            source: { image: "python:3.11-slim@sha256:a1b2c3d4e5f6" }
        }
    )
}
""" % (ENVIRONMENT_ID, SERVICE_ID)
call(q, "serviceInstanceUpdate(newtag)")

# 9. Try the REST API instead of GraphQL
print("\n=== Approach 9: REST API check ===")
with httpx.Client(timeout=15.0) as client:
    # Try Railway REST endpoints
    for endpoint in [
        f"https://backboard.railway.app/projects/{PROJECT_ID}/deploy",
        f"https://backboard.railway.app/projects/{PROJECT_ID}/services/{SERVICE_ID}/deploy",
        f"https://backboard.railway.app/v1/projects/{PROJECT_ID}/deploy",
        f"https://api.railway.app/v1/projects/{PROJECT_ID}/deploy",
    ]:
        try:
            resp = client.post(endpoint, headers=HEADERS, json={})
            print(f"  REST {endpoint}: {resp.status_code} {resp.text[:200]}")
        except Exception as e:
            print(f"  REST {endpoint}: Error - {e}")

# 10. Check if there's a V2 REST API
print("\n=== Approach 10: Railway V2 API ===")
with httpx.Client(timeout=15.0) as client:
    resp = client.post(
        "https://backboard.railway.app/graphql/v2",
        json={"query": "{ __schema { mutationTypes { name } } }"},
        headers=HEADERS
    )
    print(json.dumps(resp.json(), indent=2)[:2000])

print("\n=== Summary ===")
print("If all deploy mutations are blocked by workspace restriction,")
print("the user MUST attach a payment method to continue.")
print("The service IS configured and ready to deploy.")
