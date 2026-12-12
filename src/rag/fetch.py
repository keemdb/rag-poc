"""정책브리핑(korea.kr) 보도자료 본문 10건을 data/raw/ 에 txt로 저장."""
import re
import requests
from bs4 import BeautifulSoup
from .config import RAW_DIR

BASE = "https://www.korea.kr/briefing"
LIST_URL = f"{BASE}/policyBriefingList.do"
VIEW_URL = f"{BASE}/policyBriefingView.do?newsId={{}}"
HEADERS = {"User-Agent": "Mozilla/5.0 (rag-poc)"}
WANT = 10
MIN_CHARS = 1200


def news_ids(pages=3):
    ids = []
    for p in range(1, pages + 1):
        html = requests.get(LIST_URL, params={"pageIndex": p}, headers=HEADERS, timeout=20).text
        for i in re.findall(r"policyBriefingView\.do\?newsId=(\d+)", html):
            if i not in ids:
                ids.append(i)
    return ids


def fetch_one(news_id):
    html = requests.get(VIEW_URL.format(news_id), headers=HEADERS, timeout=20).text
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1").get_text(strip=True)
    body = soup.select_one(".view_cont") or soup.select_one(".article_body")
    for t in body.find_all(["script", "style"]):
        t.decompose()
    text = body.get_text("\n", strip=True)
    return title, re.sub(r"\n{3,}", "\n\n", text)


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    saved = 0
    for nid in news_ids():
        if saved >= WANT:
            break
        try:
            title, text = fetch_one(nid)
        except Exception as e:
            print("skip", nid, e)
            continue
        if len(text) < MIN_CHARS:
            continue
        path = RAW_DIR / f"{nid}.txt"
        path.write_text(f"{title}\n\n{text}", encoding="utf-8")
        saved += 1
        print(f"[{saved}] {nid} {title} ({len(text)}자)")
    print("saved", saved)


if __name__ == "__main__":
    main()
