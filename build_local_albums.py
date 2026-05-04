import json
import os
import re
import time
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed


ROOT = os.path.dirname(__file__)
ALBUMS_JSON = os.path.join(ROOT, "static", "images", "albums", "albums.json")
ALBUM_HTML_DIR = os.path.join(ROOT, "static", "images", "albums")
OUT_DIR = os.path.join(ROOT, "static", "images", "albums_data")
ZIP_DIR = os.path.join(ROOT, "static", "images", "albums_zip")
OUT_JSON = os.path.join(ROOT, "static", "images", "albums", "albums_local.json")
WAYBACK_PREFIX = "https://web.archive.org/web/20111210032456/http://ligis.ru/"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def ext_from_url(url):
    parsed = urllib.parse.urlparse(url)
    ext = os.path.splitext(parsed.path)[1].lower()
    if ext in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
        return ext
    return ".jpg"


def to_absolute(url, album_id):
    if not url:
        return None
    url = url.strip()
    if url.startswith("http://") or url.startswith("https://"):
        return url
    if url.startswith("/web/"):
        return "https://web.archive.org" + url
    if url.startswith("rerik_foto/"):
        return WAYBACK_PREFIX + "foto/rerik/" + url
    if url.startswith("images/"):
        return WAYBACK_PREFIX + url
    if url.startswith("../"):
        url = url[3:]
    return WAYBACK_PREFIX + url


def original_from_wayback(url):
    m = re.search(r"/web/\d+(?:[a-z_]+)?/(https?://.+)$", url)
    if m:
        return m.group(1)
    return None


def candidate_urls(url):
    urls = [url]
    original = original_from_wayback(url)
    if original:
        urls.append(f"https://web.archive.org/web/0if_/{original}")
        urls.append(f"https://web.archive.org/web/0im_/{original}")
    return urls


def download_file(url, target_path):
    if os.path.exists(target_path):
        return True
    for candidate in candidate_urls(url):
        req = urllib.request.Request(candidate, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                data = response.read()
            with open(target_path, "wb") as f:
                f.write(data)
            return True
        except Exception:
            continue
    return False


def parse_special_album(album_id, html_path):
    if not os.path.exists(html_path):
        return []
    with open(html_path, "rb") as f:
        content = f.read().decode("windows-1251", errors="ignore")

    pattern = re.compile(
        r'<a[^>]+href="([^"]+\.(?:jpg|jpeg|png|gif))"[^>]*>.*?<img[^>]+src="([^"]+\.(?:jpg|jpeg|png|gif))"',
        re.IGNORECASE | re.DOTALL,
    )
    seen = set()
    photos = []
    for full_raw, thumb_raw in pattern.findall(content):
        full_abs = to_absolute(full_raw, album_id)
        thumb_abs = to_absolute(thumb_raw, album_id)
        if not full_abs or full_abs in seen:
            continue
        seen.add(full_abs)
        photos.append({"full": full_abs, "thumb": thumb_abs})
    return photos


def create_zip(album_id, album_full_dir):
    ensure_dir(ZIP_DIR)
    zip_path = os.path.join(ZIP_DIR, f"{album_id}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(os.listdir(album_full_dir)):
            src = os.path.join(album_full_dir, name)
            if os.path.isfile(src):
                zf.write(src, arcname=name)


def download_one_photo(album_id, idx, photo):
    full_url = to_absolute(photo.get("full"), album_id)
    if not full_url:
        return None

    ext = ext_from_url(full_url)
    photo_name = f"{idx:04d}{ext}"
    full_dir = os.path.join(OUT_DIR, album_id, "full")
    full_path = os.path.join(full_dir, photo_name)

    ok = download_file(full_url, full_path)
    if not ok:
        return None

    return {
        "index": idx,
        "full": f"/static/images/albums_data/{album_id}/full/{photo_name}",
        "thumb": f"/static/images/albums_data/{album_id}/full/{photo_name}",
        "filename": photo_name,
    }


def main():
    ensure_dir(OUT_DIR)
    ensure_dir(ZIP_DIR)

    with open(ALBUMS_JSON, "r", encoding="utf-8") as f:
        albums = json.load(f)

    result = []
    total_downloaded = 0

    for album in albums:
        album_id = album["id"]
        title = album.get("title", album_id)
        print(f"[album] {album_id} :: {title}")

        full_dir = os.path.join(OUT_DIR, album_id, "full")
        thumb_dir = os.path.join(OUT_DIR, album_id, "thumb")
        ensure_dir(full_dir)
        ensure_dir(thumb_dir)

        photos = album.get("photos", [])[:]
        if not photos:
            html_file = os.path.join(ALBUM_HTML_DIR, f"{album_id}.htm")
            photos = parse_special_album(album_id, html_file)
            print(f"  parsed special photos: {len(photos)}")

        local_photos = []
        with ThreadPoolExecutor(max_workers=16) as pool:
            futures = {
                pool.submit(download_one_photo, album_id, idx, p): (idx, p)
                for idx, p in enumerate(photos, 1)
            }
            for future in as_completed(futures):
                idx, p = futures[future]
                item = future.result()
                if not item:
                    print(f"  failed full: {p.get('full')}")
                    continue
                local_photos.append(item)
                total_downloaded += 1

        local_photos.sort(key=lambda x: x["index"])
        for item in local_photos:
            item.pop("index", None)

        if not local_photos:
            print("  no downloadable photos")
            continue

        create_zip(album_id, full_dir)
        album_thumb = f"/static/images/albums_data/{album_id}/thumb/0001.jpg"
        first_thumb = local_photos[0]["thumb"]
        result.append(
            {
                "id": album_id,
                "title": title,
                "thumb": first_thumb if first_thumb else album_thumb,
                "zip": f"/static/images/albums_zip/{album_id}.zip",
                "photos": local_photos,
            }
        )
        print(f"  saved photos: {len(local_photos)}")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\nDone. Albums: {len(result)}, downloaded files: {total_downloaded}")
    print(f"Saved JSON: {OUT_JSON}")


if __name__ == "__main__":
    main()
