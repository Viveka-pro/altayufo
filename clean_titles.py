import json
import os

albums_file = 'D:\\AI WEB\\ufo\\static\\images\\albums\\albums.json'

with open(albums_file, 'r', encoding='utf-8') as f:
    albums = json.load(f)

# Clean up HTML entities in titles
for album in albums:
    album['title'] = (album['title']
                      .replace('&quot;', '"')
                      .replace('&#39;', "'")
                      .replace('&amp;', '&')
                      .replace('&lt;', '<')
                      .replace('&gt;', '>')
                      .replace('\u00a0', ' ')
                      .strip())

with open(albums_file, 'w', encoding='utf-8') as f:
    json.dump(albums, f, ensure_ascii=False, indent=2)

print(f'Cleaned {len(albums)} albums')
for album in albums[:3]:
    print(f"  - {album['title'][:60]}...")
