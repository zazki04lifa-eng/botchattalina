"""
Explore more Railway GraphQL mutations.
"""
import json
import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
DEPLOYMENT_ID = "588692b6-4220-4834-b779-c38c3dc13a9d"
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
    "deploymentRemove": """
    mutation {
        deploymentRemove(id: "%s") { id status }
    }
    """ % DEPLOYMENT_ID,

    "deploymentCancel": """
    mutation {
        deploymentCancel(id: "%s") { id status }
    }
    """ % DEPLOYMENT_ID,

    "deploymentApprove": """
    mutation {
        deploymentApprove(id: "%s") { id status }
    }
    """ % DEPLOYMENT_ID,

    "deploymentStop": """
    mutation {
        deploymentStop(id: "%s") { id status }
    }
    """ % DEPLOYMENT_ID,

    "serviceInstanceUpdate_image": """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                source: { image: "python:3.11-slim" }
                startCommand: "python -m pip install python-telegram-bot httpx && python main.py"
            }
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceInstanceUpdate_cmd": """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                startCommand: "python -m pip install python-telegram-bot httpx && python main.py"
            }
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceUpdate": """
    mutation {
        serviceUpdate(
            id: "%s"
            input: {
                name: "telegram-bot"
            }
        ) { id name }
    }
    """ % SERVICE_ID,
}

for name, q in mutations.items():
    print(f"\n=== {name} ===")
    result = call(q)
    print(json.dumps(result, indent=2))
    if result.get("data"):
        print("DATA returned")
    elif result.get("errors"):
        for err in result.get("errors", []):
            msg = err.get("message", "")
            if "not authorized" in msg.lower() or "restricted" in msg.lower():
                print(f"BLOCKED: {msg}")
            else:
                print(f"Error: {msg}")
