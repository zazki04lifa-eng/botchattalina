"""
Try various Railway GraphQL mutations to deploy the bot.
"""
import json
import sys

import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
DEPLOYMENT_ID = "588692b6-4220-4834-b779-c38c3dc13a9d"
API_URL = "https://backboard.railway.app/graphql/v2"

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}


def call_api(query: str) -> dict:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()


def try_mutation(name: str, query: str):
    print(f"\n=== {name} ===")
    result = call_api(query)
    print(json.dumps(result, indent=2))
    return result


# Try various mutations
mutations = {
    "deploymentRestart": """
    mutation {
        deploymentRestart(id: "%s") { id status }
    }
    """ % DEPLOYMENT_ID,

    "deploymentRestart_2": """
    mutation {
        deploymentRestart(
            environmentId: "%s"
            serviceId: "%s"
        ) { id status }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceInstanceUpdate_builder": """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                builder: DOCKERFILE
                dockerfilePath: "Dockerfile"
                startCommand: "python main.py"
            }
        ) { id }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceInstanceUpdate_nixpacks": """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                builder: NIXPACKS
                startCommand: "python main.py"
            }
        ) { id }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceInstanceUpdate_source_image": """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: {
                source: { image: "python:3.11-slim" }
                startCommand: "python main.py"
            }
        ) { id }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID),

    "serviceConnect_image": """
    mutation {
        serviceConnect(
            id: "%s"
            input: { image: "python:3.11-slim" }
        ) { id }
    }
    """ % SERVICE_ID,

    "serviceDisconnect": """
    mutation {
        serviceDisconnect(id: "%s") { id }
    }
    """ % SERVICE_ID,
}

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "all"

    if action == "all":
        for name, q in mutations.items():
            try_mutation(name, q)
    elif action in mutations:
        try_mutation(action, mutations[action])
    else:
        # Try custom query
        q = sys.argv[1]
        print(json.dumps(call_api(q), indent=2))
