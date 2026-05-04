import re
import urllib.request
import os
import time

content = open('D:\\AI WEB\\ufo\\content\\picture_album.htm', 'rb').read().decode('windows-1251', errors='ignore')

# Extract all album links and titles
pattern = r'<a\s+href="(foto_\d+\.htm|foto/rerik/1\.htm|india-4_1\.htm|foto\.htm)"[^>]*>\s*<img[^>]+src="([^"]+)"[^>]*>.*?<a[^>]*href="\1"[^>]*>(.*?)</a>'
matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)

print(f'Found {len(matches)} albums')

albums = []
for link, thumb, title_html in matches:
    # Clean title
    title = re.sub(r'<[^>]+>', '', title_html).strip()
    title = re.sub(r'\s+', ' ', title)[:100]
    thumb_url = 'https://web.archive.org' + thumb if thumb.startswith('/web/') else thumb
    albums.append({
        'id': link.replace('.htm', '').replace('/', '_'),
        'link': link,
        'thumb': thumb_url,
        'title': title
    })

for a in albums:
    print(f"ID: {a['id']}")
    print(f"Title: {a['title']}")
    print(f"Thumb: {a['thumb']}")
    print("---")

# Download individual album pages
base_url = 'https://web.archive.org/web/20111210032456/http://ligis.ru/'
download_dir = 'D:\\AI WEB\\ufo\\content\\albums'
os.makedirs(download_dir, exist_ok=True)

for album in albums[:3]:  # First 3 for testing
    album_url = base_url + album['link']
    filename = os.path.join(download_dir, album['id'] + '.htm')
    print(f"Downloading {album_url}...")
    try:
        req = urllib.request.Request(album_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=30) as response:
            html = response.read()
            with open(filename, 'wb') as f:
                f.write(html)
        print(f"  OK ({len(html)} bytes)")
    except Exception as e:
        print(f"  ERROR: {e}")
    time.sleep(1)
