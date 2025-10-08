from typing import Optional
import requests
from bs4 import BeautifulSoup
from readability import Document
from .models import Article
from .crawler import HEADERS


def fetch_article_html(url: str, timeout: int = 30) -> str:
	resp = requests.get(url, headers=HEADERS, timeout=timeout)
	resp.raise_for_status()
	return resp.text


def extract_article(url: str, html: Optional[str] = None) -> Article:
	if html is None:
		html = fetch_article_html(url)
	doc = Document(html)
	title = doc.short_title()
	content_html = doc.summary(html_partial=True)
	soup = BeautifulSoup(content_html, "lxml")
	# Remove share buttons, asides, scripts, styles
	for sel in ["script", "style", "aside", ".share", ".ad", ".advert", "nav", "header", "footer"]:
		for tag in soup.select(sel):
			tag.decompose()
	# Normalize whitespace
	text = soup.get_text("\n", strip=True)
	return Article(url=url, title=title, content_text=text, html=str(soup), language="en")
