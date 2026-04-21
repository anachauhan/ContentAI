import urllib.request
import urllib.error
import json

req=urllib.request.Request('http://127.0.0.1:5000/generate', data=json.dumps({'topic': 'The future of AI'}).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')

try:
  res=urllib.request.urlopen(req)
  print(res.read().decode('utf-8')[:200])
except urllib.error.HTTPError as e:  
  print('HTTPError:', e.code, e.read().decode('utf-8'))
