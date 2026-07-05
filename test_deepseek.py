"""Quick test script for DeepSeek API connectivity."""
import asyncio
import os

import httpx

# Set env vars for testing
os.environ.setdefault("DEEPSEEK_API_KEY", "sk-2a2204dcc8884af381ad9267334f865d")
os.environ.setdefault("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")


async def test():
    api_key = os.environ["DEEPSEEK_API_KEY"]
    base_url = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")

    async with httpx.AsyncClient(timeout=30) as client:
        url = f"{base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": "Say hello in exactly 5 words"}],
            "max_tokens": 100,
            "temperature": 0.7,
        }
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        print(f"Testing DeepSeek API at {url}")
        print(f"Model: deepseek-chat")
        print("-" * 50)

        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        content = data["choices"][0]["message"]["content"]
        print(f"Status: {response.status_code}")
        print(f"Response: {content}")
        print(f"Model used: {data.get('model', 'unknown')}")
        print(f"Tokens: {data.get('usage', {})}")
        print("-" * 50)
        print("SUCCESS: DeepSeek API is working correctly!")


if __name__ == "__main__":
    asyncio.run(test())
