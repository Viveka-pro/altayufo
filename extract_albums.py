import re
from html import unescape

content = open('D:\\AI WEB\\ufo\\content\\picture_album.htm', 'rb').read().decode('windows-1251', errors='ignore')
content = unescape(content)

# Find album blocks with thumbnails and titles
pattern = r'<a href=\"(foto_\d+\.htm)\"><img.*?src=\"([^\"]+)\".*?</a>.*?<b>.*?<a[^>]*>.*?href=\"foto_\d+\.htm\"[^>]*>(.*?)</a>.*?</b>'
matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)

print(f'Found {len(matches)} albums')
for m in matches[:5]:
    print(f'Link: {m[0]}')
    print(f'Thumb: {m[1]}')
    print(f'Title: {m[2][:60]}...')
    print('---')
