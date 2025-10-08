import time
from typing import List
import requests
from bs4 import BeautifulSoup
from dateutil import parser as dateparser
from .models import ListItem


BASE_URL = "https://techcrunch.com/latest/"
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
	for li in soup.select("li.wp-block-post"):
		# title and link
		title_tag = li.select_one("h3.loop-card__title a.loop-card__title-link")
		if not title_tag:
			continue
		title = title_tag.get_text(strip=True)
		url = title_tag.get("href") or ""
		# category
		cat_tag = li.select_one(".loop-card__cat-group .loop-card__cat, .loop-card__cat-group span.loop-card__cat")
		category = cat_tag.get_text(strip=True) if cat_tag else None
		# authors
		author_tags = li.select(".loop-card__author-list a.loop-card__author")
		authors = [a.get_text(strip=True) for a in author_tags]
		# time
		time_tag = li.select_one("time.loop-card__time")
		published_at = None
		if time_tag and time_tag.has_attr("datetime"):
			try:
				published_at = dateparser.parse(time_tag["datetime"])
			except Exception:
				published_at = None
		# image
		img_tag = li.select_one("figure img")
		image_url = img_tag.get("src") if img_tag else None

		items.append(ListItem(
			title=title,
			url=url,
			category=category,
			authors=authors,
			published_at=published_at,
			image_url=image_url,
		))

		if len(items) >= limit:
			break
		if sleep_sec:
			time.sleep(sleep_sec)
	return items
