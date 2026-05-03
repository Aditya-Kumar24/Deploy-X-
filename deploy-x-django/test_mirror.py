import requests

payload = {
    "language": "js",
    "version": "18.15.0",
    "files": [{"content": "console.log('test')"}]
}

try:
    res = requests.post("https://piston.engineer/api/v2/execute", json=payload)
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Error: {e}")
