import requests

# We need a token. I'll try to get one from the logs or just use a dummy one if I can disable auth for a second.
# But I can't easily get a token.

# I'll just check if the URL exists and returns 401 (meaning it's reached).
res = requests.post("http://127.0.0.1:5000/api/compile")
print(f"Status: {res.status_code}")
print(f"Response: {res.text}")
