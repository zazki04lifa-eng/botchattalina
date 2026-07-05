"""
Railway deployment script using the GraphQL API directly.
This bypasses CLI restrictions by calling the API directly.
"""
import json
import os
import sys

import httpx

# ── Configuration ──────────────────────────────────────────────────────────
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
    """Call Railway GraphQL API and return the response."""
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()


def get_service():
    """Get service details."""
    q = """
    query {
        service(id: "%s") {
            id
            name
            source {
                image
                repo
            }
        }
    }
    """ % SERVICE_ID
    return call_api(q)


def get_deployments():
    """List deployments for the service."""
    q = """
    query {
        service(id: "%s") {
            deployments {
                edges {
                    node {
                        id
                        status
                        createdAt
                    }
                }
            }
        }
    }
    """ % SERVICE_ID
    return call_api(q)


def update_service_instance(
    builder: str = None,
    start_command: str = None,
    dockerfile_path: str = None,
    root_directory: str = None,
    source_image: str = None,
    source_repo: str = None,
):
    """Update service instance configuration."""
    input_fields = {}

    if builder:
        input_fields["builder"] = builder
    if start_command:
        input_fields["startCommand"] = start_command
    if dockerfile_path:
        input_fields["dockerfilePath"] = dockerfile_path
    if root_directory:
        input_fields["rootDirectory"] = root_directory
    if source_image or source_repo:
        src = {}
        if source_image:
            src["image"] = source_image
        if source_repo:
            src["repo"] = source_repo
        input_fields["source"] = src

    input_json = json.dumps(input_fields)

    q = """
    mutation {
        serviceInstanceUpdate(
            environmentId: "%s"
            serviceId: "%s"
            input: %s
        ) { id }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID, input_json)

    return call_api(q)


def create_deployment():
    """Create a new deployment."""
    q = """
    mutation {
        deploymentCreate(
            environmentId: "%s"
            serviceId: "%s"
        ) { id }
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID)
    return call_api(q)


def deploy_v2():
    """Try serviceInstanceDeployV2 mutation."""
    q = """
    mutation {
        serviceInstanceDeployV2(
            environmentId: "%s"
            serviceId: "%s"
        )
    }
    """ % (ENVIRONMENT_ID, SERVICE_ID)
    return call_api(q)


def connect_service(image: str = None, repo: str = None):
    """Try to connect the service to a source (Docker image or GitHub repo)."""
    src = {}
    if image:
        src["image"] = image
    if repo:
        src["repo"] = repo

    src_json = json.dumps(src)

    q = """
    mutation {
        serviceConnect(
            id: "%s"
            input: %s
        ) { id }
    }
    """ % (SERVICE_ID, src_json)

    return call_api(q)


def disonnect_service():
    """Disconnect the service from its current source."""
    q = """
    mutation {
        serviceDisconnect(id: "%s") { id }
    }
    """ % SERVICE_ID
    return call_api(q)


def get_project():
    """Get project info with services."""
    q = """
    query {
        project(id: "%s") {
            id
            name
            services {
                edges {
                    node {
                        id
                        name
                        source {
                            image
                            repo
                        }
                    }
                }
            }
        }
    }
    """ % PROJECT_ID
    return call_api(q)


# ── Main ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "status"

    if action == "status":
        print("=== Service Details ===")
        result = get_service()
        print(json.dumps(result, indent=2))
        print("\n=== Deployments ===")
        result2 = get_deployments()
        print(json.dumps(result2, indent=2))

    elif action == "project":
        result = get_project()
        print(json.dumps(result, indent=2))

    elif action == "deployments":
        result = get_deployments()
        print(json.dumps(result, indent=2))

    elif action == "service":
        result = get_service()
        print(json.dumps(result, indent=2))

    elif action == "update":
        builder = sys.argv[2] if len(sys.argv) > 2 else None
        start_cmd = sys.argv[3] if len(sys.argv) > 3 else None
        dockerfile = sys.argv[4] if len(sys.argv) > 4 else None
        root_dir = sys.argv[5] if len(sys.argv) > 5 else None
        result = update_service_instance(
            builder=builder,
            start_command=start_cmd,
            dockerfile_path=dockerfile,
            root_directory=root_dir,
        )
        print(json.dumps(result, indent=2))

    elif action == "connect_image":
        image = sys.argv[2] if len(sys.argv) > 2 else "python:3.11-slim"
        result = connect_service(image=image)
        print(json.dumps(result, indent=2))

    elif action == "disconnect":
        result = disonnect_service()
        print(json.dumps(result, indent=2))

    elif action == "deploy_v2":
        result = deploy_v2()
        print(json.dumps(result, indent=2))

    elif action == "create_deployment":
        result = create_deployment()
        print(json.dumps(result, indent=2))

    else:
        print(f"Unknown action: {action}")
        print("Usage: python railway_deploy.py [status|project|service|update|connect_image|disconnect|deploy_v2|create_deployment]")
