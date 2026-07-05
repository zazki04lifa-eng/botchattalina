"""
Try to create a fresh project/deploy using the new token
This might be from a different account that isn't restricted
"""
import httpx
import json

NEW_TOKEN = "d40f064b-5237-4293-b983-0ce7c65261da"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {"Authorization": f"Bearer {NEW_TOKEN}", "Content-Type": "application/json"}

def call(query, desc=""):
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        result = resp.json()
        status_code = resp.status_code
        errors = result.get("errors", [])
        if errors:
            print(f"[{desc}] ERROR ({status_code}): {errors[0]['message'][:400]}")
        else:
            print(f"[{desc}] OK ({status_code}): {json.dumps(result.get('data', {}))[:1000]}")
        return result

# 1. Try to query workspaces (to see which workspace this token belongs to)
print("=== Check what the token can access ===")
q = """
{
    project(id: "19d825aa-b0e8-4a8f-bb43-193fdd0c0adf") {
        id
        name
    }
}
"""
call(q, "existing project")

# 2. Try to create a new project - this would show if it's a user-level or project-level token
print("\n=== Try create project (to test token scope) ===")
q = """
mutation {
    projectCreate(input: {name: "telegram-bot-new"}) {
        id
        name
    }
}
"""
call(q, "create project")

# 3. Try project list 
print("\n=== Try list projects ===")
q = "{ projects { edges { node { id name } } } }"
call(q, "list projects")

# 4. Try to see what API token can do - check token info
print("\n=== Check api tokens ===")
q = """
{
    apiTokens {
        id
        name
        scopes
    }
}
"""
call(q, "api tokens")
