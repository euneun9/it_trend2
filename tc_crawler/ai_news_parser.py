from typing import Optional
import requests
from bs4 import BeautifulSoup
from .models import Article
from .ai_news_crawler import HEADERS


def fetch_article_html(url: str, timeout: int = 30) -> str:
	resp = requests.get(url, headers=HEADERS, timeout=timeout)
	resp.raise_for_status()
	return resp.text


def extract_article(url: str, html: Optional[str] = None) -> Article:
	if html is None:
		html = fetch_article_html(url)
	
	soup = BeautifulSoup(html, "lxml")
	
	# Extract title
	title_tag = soup.find("title")
	title = title_tag.get_text(strip=True) if title_tag else ""
	
	# Extract main content - look for article content with more specific selectors
	content_selectors = [
		"article .entry-content", "article .post-content", "article .article-content",
		".entry-content", ".post-content", ".article-content", ".content",
		"article", "main", ".main-content", ".post-body",
		".single-post .content", ".post .content"
	]
	
	content_element = None
	for selector in content_selectors:
		content_element = soup.select_one(selector)
		if content_element:
			break
	
	if not content_element:
		# Fallback: use body content but exclude navigation and header
		body = soup.find("body")
		if body:
			# Remove navigation, header, footer, sidebar
			for unwanted in body.select("nav, header, footer, .sidebar, .menu, .navigation, .cookie, .consent"):
				unwanted.decompose()
			content_element = body
	
	if content_element:
		# Remove unwanted elements specific to AI news site
		for sel in [
			"script", "style", "aside", ".share", ".ad", ".advert", 
			"nav", "header", "footer", ".elementor-widget", 
			".elementor-element", ".wp-block-", ".social-share",
			".newsletter", ".subscribe", ".related-posts", ".comments",
			".sidebar", ".menu", ".navigation", ".cookie", ".consent",
			".skip", ".skip-content", ".manage-cookie", ".cookie-consent"
		]:
			for tag in content_element.select(sel):
				tag.decompose()
		
		# Get text and clean it up
		text = content_element.get_text("\n", strip=True)
		
		# Remove common unwanted text patterns
		unwanted_patterns = [
			"Skip to content",
			"Manage Cookie Consent",
			"Cookie Consent",
			"Accept All",
			"Reject All",
			"Manage preferences",
			"Technical storage",
			"Storage access",
			"We use technologies like cookies",
			"Consenting to these technologies",
			"Not consenting or withdrawing consent",
			"may adversely affect certain features",
			"Functional",
			"Analytics",
			"Marketing",
			"Personalized ads",
			"browsing behavior",
			"unique IDs"
		]
		
		for pattern in unwanted_patterns:
			text = text.replace(pattern, "")
		
		# Remove lines that are too short or contain only common words
		lines = text.split("\n")
		filtered_lines = []
		for line in lines:
			line = line.strip()
			if len(line) < 10:  # Skip very short lines
				continue
			if any(word in line.lower() for word in ["cookie", "consent", "accept", "reject", "preferences"]):
				continue
			filtered_lines.append(line)
		
		text = "\n".join(filtered_lines)
		
	else:
		text = soup.get_text("\n", strip=True)
	
	return Article(url=url, title=title, content_text=text, html=str(content_element) if content_element else "", language="en")