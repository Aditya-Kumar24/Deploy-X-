import requests

payload = {
    "language": "javascript",
    "version": "*",
    "files": [{"content": "console.log('test')"}]
}

try:
    res = requests.post("https://emkc.org/api/v2/piston/execute", json=payload)
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Error: {e}")
