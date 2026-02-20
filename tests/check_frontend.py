import requests

try:
    r = requests.get('http://127.0.0.1:3001')
    print('status', r.status_code)
    print(r.text[:400])
except Exception as e:
    print('error', e)
