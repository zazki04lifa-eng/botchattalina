"""
Explore Railway GraphQL schema and try deployment mutations.
"""
import json
import sys

import httpx

API_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
PROJECT_ID = "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf"
ENVIRONMENT_ID = "b95e174e-9bb0-4c3a-94f3-10c91b0c6b8d"
SERVICE_ID = "c024c16d-5b37-461c-a900-643a5462269c"
API_URL = "https://backboard.railway.app/graphql/v2"

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}


def call_api(query: str) -> dict:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()


# Queries to try
queries = {
    "service_simple": """
    query {
        service(id: "%s") {
            id
            name
        }
    }
    """ % SERVICE_ID,

    "environment": """
    query {
        environment(id: "%s") {
            id
            name
        }
    }
    """ % ENVIRONMENT_ID,

    "service_deployments": """
    query {
        service(id: "%s") {
            id
            name
            deployments(last: 3) {
                edges {
                    node {
                        id
                        status
                        createdAt
                        serviceId
                        environmentId
                    }
                }
            }
        }
    }
    """ % SERVICE_ID,

    "project_services": """
    query {
        project(id: "%s") {
            id
            name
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
    """ % PROJECT_ID,
}

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "all"

    if action == "all":
        for name, q in queries.items():
            print(f"\n=== {name} ===")
            print(json.dumps(call_api(q), indent=2))

    elif action in queries:
        print(json.dumps(call_api(queries[action]), indent=2))

    else:
        # Try arbitrary query
        q = sys.argv[1]
        print(json.dumps(call_api(q), indent=2))
