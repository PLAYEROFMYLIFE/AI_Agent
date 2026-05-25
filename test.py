import ollama
import requests
import json

base_url = 'http://localhost:11434/api/generate'

headers = {'Content-Type': 'application/json'}

payload = {
    "model": "llama3.1:8b",
    "prompt": "你好",
    "stream": False,
    "temperature": 0.8
}


response = requests.post(url=base_url, headers=headers, data=json.dumps(payload))

if response.status_code == 200:
    response_text = response.text
    data = json.loads(response_text)
    print("Raw response from Ollama API:", data)  # 打印原始响应数据，帮助调试和验证数据结构
    actual_response = data['response']
    print(actual_response)
else:
    print("Error:", response.status_code, response.text)

