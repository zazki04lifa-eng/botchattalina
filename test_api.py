"""Test DeepSeek API connectivity"""
import httpx
import json
import asyncio

async def test():
    async with httpx.AsyncClient(timeout=30) as client:
        # Test DeepSeek API
        url = 'https://api.deepseek.com/v1/chat/completions'
        payload = {
            'model': 'deepseek-chat',
            'messages': [{'role': 'user', 'content': 'Halo, balas 1 kata saja'}],
            'max_tokens': 50
        }
        headers = {
            'Authorization': 'Bearer sk-3ed8eed526b14c40b13dac2a902295b7',
            'Content-Type': 'application/json'
        }
        try:
            r = await client.post(url, json=payload, headers=headers)
            print('DeepSeek Status:', r.status_code)
            print('DeepSeek Response:', r.text[:500])
        except Exception as e:
            print('DeepSeek Error:', e)
        
        # Test Telegram API
        try:
            r2 = await client.get('https://api.telegram.org/bot8679879780:AAFCiYeiwyTjA-2uQu1UcNvViT9XCp9Jgqo/getMe')
            print('\nTelegram Status:', r2.status_code)
            print('Telegram Response:', r2.text[:300])
        except Exception as e:
            print('Telegram Error:', e)

asyncio.run(test())
