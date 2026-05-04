import re

content = open('D:\\AI WEB\\ufo\\content\\albums\\foto_28.htm', 'rb').read().decode('windows-1251', errors='ignore')

# Find image links in the album page
pattern = r'<a\s+href="([^"]+)"[^>]*>\s*<img[^>]+src="([^"]+)"[^>]*alt="([^"]*)"'
matches = re.findall(pattern, content, re.IGNORECASE)

print(f'Found {len(matches)} images')
for m in matches[:5]:
    print(f'Full: {m[0]}')
    print(f'Thumb: {m[1]}')
    print(f'Alt: {m[2]}')
    print('---')
