import urllib.request

routes = [
    '/', '/kosmos', '/mega', '/xfiles', '/effects', '/tech', 
    '/expeditions', '/library', '/news', '/photo', '/video', '/contacts'
]

for route in routes:
    try:
        r = urllib.request.urlopen(f'http://127.0.0.1:5000{route}', timeout=5)
        print(f'{route}: {r.status}')
    except Exception as e:
        print(f'{route}: ERROR - {e}')
