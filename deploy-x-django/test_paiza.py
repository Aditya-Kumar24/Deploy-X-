import requests
import time

payload = {
    "source_code": "print('hello')",
    "language": "python",
    "api_key": "guest"
}

try:
    res = requests.post("https://api.paiza.io/runners/create", data=payload)
    print(f"Create Status: {res.status_code}")
    job_id = res.json().get('id')
    print(f"Job ID: {job_id}")
    
    if job_id:
        while True:
            status_res = requests.get(f"https://api.paiza.io/runners/get_details?id={job_id}&api_key=guest")
            details = status_res.json()
            print(f"Status: {details.get('status')}")
            if details.get('status') == 'completed':
                print(f"Output: {details.get('stdout')}")
                break
            time.sleep(1)
except Exception as e:
    print(f"Error: {e}")
