"""
Try to trigger a deployment using various API approaches.
"""
import json
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

def call(query: str) -> dict:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()

mutations = {
    "serviceInstanceDeploy": """
    mutation {
        serviceInstanceDeploy(
            environmentId: "%s"
            serviceId: "%s"
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceDeploy": """
    mutation {
        serviceDeploy(
            environmentId: "%s"
            serviceId: "%s"
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "deploymentRestart_env": """
    mutation {
        deploymentRestart(
            environmentId: "%s"
            serviceId: "%s"
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "deploymentRestart_svc": """
    mutation {
        deploymentRestart(
            serviceId: "%s"
        )
    }
    """ % SERVICE_ID,

    "serviceConnect_image_v2": """
    mutation {
        serviceConnect(
            id: "%s"
            input: { image: "python:3.11-slim" }
        ) { id }
    }
    """ % SERVICE_ID,

    "serviceInstanceDeployV3": """
    mutation {
        serviceInstanceDeployV2(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                source: { image: "python:3.11-slim" }
                startCommand: "python main.py"
            }
        ) { id status }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "projectDeploy": """
    mutation {
        projectDeploy(
            id: "%s"
            environmentId: "%s"
        ) { id status }
    }
    """ % (PROJECT_ID, ENVIRONMENT_ID),
}

for name, q in mutations.items():
    print(f"\n=== {name} ===")
    result = call(q)
    print(json.dumps(result, indent=2))
    if result.get("data"):
        d = result["data"]
        for k, v in d.items():
            if v is True:
                print(f"  -> {k}: TRUE (success!)")
            elif v is not None:
                print(f"  -> {k}: {json.dumps(v)}")
    elif result.get("errors"):
        for err in result.get("errors", []):
            msg = err.get("message", "")
            if "Cannot query field" in msg:
                field_name = msg.split('"')[1]
                print(f"  -> Field does not exist: {field_name}")
            elif "not authorized" in msg.lower() or "restricted" in msg.lower():
                print(f"  -> BLOCKED: {msg}")
            elif "must not have a selection" in msg:
                print(f"  -> Format issue - needs no selection (Boolean!)")
            else:
                print(f"  -> Error: {msg}")
