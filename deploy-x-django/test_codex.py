import requests

payload = {
    "language": "js",
    "code": "console.log('test')"
}

try:
    res = requests.post("https://api.codex.design/", data=payload)
    print(f"Status: {res.status_code}")
    print(f"Response: {res.text}")
except Exception as e:
    print(f"Error: {e}")
