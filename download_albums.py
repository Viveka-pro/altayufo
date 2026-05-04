import re
import urllib.request
import os
import time
import json

# Read the main album page
content = open('D:\\AI WEB\\ufo\\content\\picture_album.htm', 'rb').read().decode('windows-1251', errors='ignore')

# Extract all album links and titles
albums = []
pattern = r'<a\s+href="(foto_\d+\.htm|foto/rerik/1\.htm|india-4_1\.htm|foto\.htm)"[^>]*>\s*<img[^>]+src="([^"]+)"[^>]*>.*?<a[^>]*href="\1"[^>]*>(.*?)</a>'
matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)

base_url = 'https://web.archive.org/web/20111210032456/http://ligis.ru/'
download_dir = 'D:\\AI WEB\\ufo\\static\\images\\albums'
os.makedirs(download_dir, exist_ok=True)

for link, thumb, title_html in matches:
    album_id = link.replace('.htm', '').replace('/', '_')
    title = re.sub(r'<[^>]+>', '', title_html).strip()
    title = re.sub(r'\s+', ' ', title)[:100]
    thumb_url = 'https://web.archive.org' + thumb if thumb.startswith('/web/') else thumb
    
    # Download album page
    album_url = base_url + link
    album_filename = os.path.join(download_dir, album_id + '.htm')
    
    print(f"Processing: {title}")
    
    try:
        if not os.path.exists(album_filename):
            req = urllib.request.Request(album_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as response:
                html = response.read()
                with open(album_filename, 'wb') as f:
                    f.write(html)
            time.sleep(1)
        
        # Parse album page for images
        with open(album_filename, 'rb') as f:
            album_content = f.read().decode('windows-1251', errors='ignore')
        
        # Find all photo links in album
        photo_pattern = r'<a\s+href="([^"]*\.JPG|[^"]*\.jpg|[^"]*\.png)"[^>]*>\s*<img[^>]+src="([^"]+)"[^>]*width="(\d+)"[^>]*height="(\d+)"'
        photos = re.findall(photo_pattern, album_content, re.IGNORECASE)
        
        photo_list = []
        for full_path, thumb_path, w, h in photos[:20]:  # Max 20 photos per album
            full_url = 'https://web.archive.org' + full_path if full_path.startswith('/web/') else base_url + full_path
            thumb_url_local = 'https://web.archive.org' + thumb_path if thumb_path.startswith('/web/') else base_url + thumb_path
            
            photo_list.append({
                'full': full_url,
                'thumb': thumb_url_local,
                'width': int(w),
                'height': int(h)
            })
        
        albums.append({
            'id': album_id,
            'title': title,
            'thumb': thumb_url,
            'photos': photo_list
        })
        
        print(f"  Found {len(photo_list)} photos")
        
    except Exception as e:
        print(f"  ERROR: {e}")

# Save albums data
with open(os.path.join(download_dir, 'albums.json'), 'w', encoding='utf-8') as f:
    json.dump(albums, f, ensure_ascii=False, indent=2)

print(f"\nSaved {len(albums)} albums to albums.json")
