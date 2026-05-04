import subprocess
import time
import urllib.request
import sys

# Start Flask server in background
proc = subprocess.Popen([sys.executable, 'D:\\AI WEB\\ufo\\app.py'], 
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
time.sleep(3)

try:
    r = urllib.request.urlopen('http://127.0.0.1:5000/photo', timeout=5)
    print(f'Status: {r.status}')
except Exception as e:
    print(f'Error: {e}')
finally:
    proc.terminate()
