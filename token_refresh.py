"""
Try to refresh the Railway API token and check account details.
"""
import json
import httpx

REFRESH_TOKEN = "mp4zM2mYGzCBgRXkxhJ0Ahb9eN3UEOcI6yt448O9gY-"
ACCESS_TOKEN = "50xRjxRVsKJIRS-TTM1uA1ykFDlk1vG5WzThF6jXD2s"
API_URL = "https://backboard.railway.app/graphql/v2"
HEADERS = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json",
}

def call(query: str) -> dict:
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(API_URL, json={"query": query}, headers=HEADERS)
        return resp.json()

# Basic me query
q = """
{
    me {
        id
        name
        email
    }
}
"""

print("=== Account Info ===")
result = call(q)
print(json.dumps(result, indent=2))

# Try listing workspaces
q2 = """
{
    me {
        workspaces {
            id
            name
            plan
        }
    }
}
"""

print("\n=== Workspaces ===")
result = call(q2)
print(json.dumps(result, indent=2))

# Try to get notifications or check if there's a way to resolve restriction
q3 = """
{
    me {
        email
        workspaces {
            id
            name
            plan
        }
    }
}
"""
print("\n=== Simplified Me ===")
result = call(q3)
print(json.dumps(result, indent=2))
