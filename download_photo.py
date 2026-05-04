import urllib.request
import os
import time

content_dir = r'D:\AI WEB\ufo\content'

pages = [
    ('https://web.archive.org/web/20111116002921/http://ligis.ru/picture_album.htm', 'picture_album.htm'),
    ('https://web.archive.org/web/20111116002921/http://ligis.ru/altai_1.htm', 'altai_1.htm'),
]

for url, filename in pages:
    filepath = os.path.join(content_dir, filename)
    try:
        print(f'Downloading {filename}...')
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
            with open(filepath, 'wb') as f:
                f.write(data)
            print(f'  OK ({len(data)} bytes)')
        time.sleep(2)
    except Exception as e:
        print(f'  FAILED: {e}')

print('Done')
