"""Check if Railway service has GitHub source"""
import httpx, json

def call(query):
    with httpx.Client(timeout=30) as client:
        r = client.post(
            'https://backboard.railway.app/graphql/v2',
            json={'query': query},
            headers={
                'Authorization': 'Bearer d40f064b-5237-4293-b983-0ce7c65261da',
                'Content-Type': 'application/json'
            }
        )
        return r.json()

# Check service source
q = '''{
  service(id: "c024c16d-5b37-461c-a900-643a5462269c") {
    id
    name
    source {
      ... on GitHubSource {
        __typename
        repo
        branch
      }
      ... on ImageSource {
        __typename
        image
      }
    }
  }
}'''

result = call(q)
print(json.dumps(result, indent=2))
