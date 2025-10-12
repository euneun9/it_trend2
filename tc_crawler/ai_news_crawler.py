import time
from typing import List
import requests
from bs4 import BeautifulSoup
from dateutil import parser as dateparser
from .models import ListItem


BASE_URL = "https://www.artificialintelligence-news.com/artificial-intelligence-news/"
HEADERS = {
	"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36",
}


def fetch_latest_html(url: str = BASE_URL, timeout: int = 20) -> str:
	resp = requests.get(url, headers=HEADERS, timeout=timeout)
	resp.raise_for_status()
	return resp.text


def parse_list_items(html: str, limit: int = 20, sleep_sec: float = 0.0) -> List[ListItem]:
	soup = BeautifulSoup(html, "lxml")
	items: List[ListItem] = []
	
	# AI 뉴스 사이트의 구조에 맞게 파싱
	for item in soup.select("div[data-elementor-type='loop-item']"):
		# title and link
		title_tag = item.select_one("h1.elementor-heading-title a")
		if not title_tag:
			continue
		title = title_tag.get_text(strip=True)
		url = title_tag.get("href") or ""
		
		# category - AI 뉴스 사이트에서는 카테고리가 클래스에 포함되어 있음
		category = None
		category_classes = item.get("class", [])
		for cls in category_classes:
			if cls.startswith("category-"):
				category = cls.replace("category-", "").replace("-", " ").title()
				break
		
		# authors - AI 뉴스 사이트에서는 작성자 정보가 명시적으로 표시되지 않음
		authors = []
		
		# published date
		published_at = None
		date_tag = item.select_one("p.elementor-heading-title")
		if date_tag:
			date_text = date_tag.get_text(strip=True)
			try:
				published_at = dateparser.parse(date_text)
			except Exception:
				published_at = None
		
		# image
		img_tag = item.select_one("img")
		image_url = img_tag.get("src") if img_tag else None
		
		# excerpt - AI 뉴스 사이트에서는 요약이 명시적으로 표시되지 않음
		excerpt = None
		
		items.append(ListItem(
			title=title,
			url=url,
			category=category,
			authors=authors,
			published_at=published_at,
			image_url=image_url,
			excerpt=excerpt,
		))
		
		if len(items) >= limit:
			break
		if sleep_sec:
			time.sleep(sleep_sec)
	
	return items
