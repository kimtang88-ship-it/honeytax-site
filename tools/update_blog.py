"""네이버 블로그 최신 글 5개를 index.html의 블로그 칸에 넣는다.

블로그를 읽지 못하면 기존 글을 그대로 두고 끝낸다.
시험할 때는 저장해 둔 RSS 파일 경로를 인자로 줄 수 있다.
"""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path

BLOG_ID = "honeytax_kr"
COUNT = 5
PAGE = Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- 블로그 시작 -->", "<!-- 블로그 끝 -->"


def load():
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).read_bytes()
    req = urllib.request.Request(
        f"https://rss.blog.naver.com/{BLOG_ID}.xml", headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read()


def card(item):
    no = re.search(rf"blog\.naver\.com/{BLOG_ID}/(\d+)", item.findtext("link", ""))
    title = item.findtext("title", "").strip()
    if not no or not title:
        return None
    day = parsedate_to_datetime(item.findtext("pubDate"))
    # "제목｜설명 (검색어)" 형식에서 끝의 검색어 괄호를 떼고 제목과 설명으로 나눈다.
    short = re.sub(r"\s*\([^()]*\)\s*$", "", title) or title
    head, _, sub = short.partition("｜")
    sub = f"<p>{escape(sub.strip())}</p>" if sub.strip() else ""
    return (
        f'      <li><a href="https://blog.naver.com/{BLOG_ID}/{no[1]}" target="_blank" rel="noopener">'
        f'<small><span>{escape(item.findtext("category", "").strip())}</span>'
        f'<time datetime="{day:%Y-%m-%d}">{day.year}. {day.month}. {day.day}.</time></small>'
        f"<h3>{escape(head.strip())}</h3>{sub}</a></li>"
    )


def main():
    try:
        cards = [c for c in map(card, ET.fromstring(load()).iter("item")) if c][:COUNT]
    except Exception as e:
        print(f"::warning::블로그를 읽지 못해 기존 글을 유지합니다: {e}")
        return
    if len(cards) < COUNT:
        print("::warning::블로그 글이 부족해 기존 글을 유지합니다.")
        return
    page = PAGE.read_text("utf-8")
    before, rest = page.split(START)
    _, after = rest.split(END)
    new = before + START + "\n" + "\n".join(cards) + "\n" + END + after
    if new == page:
        print("새 글 없음")
        return
    PAGE.write_text(new, "utf-8", newline="\n")
    print("블로그 글을 바꿨습니다")


main()
