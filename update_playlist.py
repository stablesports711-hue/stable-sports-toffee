from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import requests

USER_AGENT = "Dalvik/2.1.0 (Linux; U; Android 10; SM-G975F Build/QP1A.190711.020)"
BASE_URL = "http://cdn.pishow.tv/live/{}/master.m3u8"
START_ID = 1
END_ID = 5000
MAX_WORKERS = 25
TIMEOUT = 6
OUTPUT_FILE = "playlist.m3u"

HEADERS = {
    "User-Agent": USER_AGENT,
    "Referer": "http://cdn.pishow.tv/",
}


def check_channel(ch_id: int):
    url = BASE_URL.format(ch_id)
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if resp.status_code == 200 and "#EXTM3U" in resp.text:
            has_stream = any(
                line.strip() and not line.strip().startswith("#")
                for line in resp.text.splitlines()
            )
            if has_stream:
                return ch_id, url, True
    except requests.RequestException:
        pass
    return ch_id, url, False


def main():
    working_channels = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(check_channel, ch_id): ch_id
            for ch_id in range(START_ID, END_ID + 1)
        }

        for future in as_completed(futures):
            ch_id, url, is_ok = future.result()
            if is_ok:
                print(f"[ACTIVE] Channel {ch_id}")
                working_channels.append((ch_id, url))

    # চ্যানেল নম্বর অনুযায়ী সাজানো
    working_channels.sort(key=lambda item: item[0])

    out_dir = os.path.dirname(OUTPUT_FILE)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for ch_id, url in working_channels:
            f.write(f"#EXTINF:-1 tvg-id=\"{ch_id}\",Channel {ch_id}\n")
            f.write(f"#EXTVLCOPT:http-user-agent={USER_AGENT}\n")
            f.write(f"{url}\n")

    print(f"\nসম্পন্ন! মোট {len(working_channels)}টি সচল চ্যানেল '{OUTPUT_FILE}' ফাইলে সেভ হয়েছে।")


if __name__ == "__main__":
    main()
