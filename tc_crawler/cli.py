import argparse
import os
from typing import Any, Dict, List

from .crawler import fetch_latest_html, parse_list_items
from .parser import extract_article
from .translator import Translator
from .keywords import extract_keywords
from .models import ListItem
from datetime import datetime


def format_dt(dt: datetime) -> str:
	return dt.isoformat() if dt else ""


def main() -> None:
	ap = argparse.ArgumentParser(description="TechCrunch latest crawler & translator")
	ap.add_argument("--limit", type=int, default=20)
	ap.add_argument("--translate-summary", action="store_true")
	ap.add_argument("--translate-full", action="store_true")
	ap.add_argument("--provider", choices=["none", "google", "deepl", "openai"], default="none")
	ap.add_argument("--outdir", type=str, default="output")
	args = ap.parse_args()

	html = fetch_latest_html()
	items = parse_list_items(html, limit=args.limit)
	translator = Translator(provider=args.provider, api_key=os.getenv("TRANSLATOR_API_KEY"))

	records: List[Dict[str, Any]] = []
	corpus_for_keywords: List[str] = []
	for it in items:
		rec: Dict[str, Any] = {
			"title": it.title,
			"url": it.url,
			"category": it.category,
			"authors": it.authors,
			"published_at": format_dt(it.published_at),
			"image_url": it.image_url,
		}

		# 항상 본문을 시도: 키워드 품질 향상
		article_text = ""
		try:
			art = extract_article(it.url)
			article_text = art.content_text
		except Exception:
			article_text = ""

		# summary: 첫 단락 2~3문장 수준 간단 요약 대용
		summary_en = " ".join(article_text.split("\n")[:2]).strip() if article_text else ""
		rec["summary_en"] = summary_en

		if args.translate_summary:
			try:
				rec["summary_ko"] = translator.translate(summary_en, target_lang="ko")
			except Exception:
				rec["summary_ko"] = summary_en
		if args.translate_full:
			try:
				rec["full_ko"] = translator.translate(article_text, target_lang="ko")
			except Exception:
				rec["full_ko"] = article_text

		# 제목 번역(가독성 개선용)
		try:
			rec["title_translated"] = translator.translate(it.title, target_lang="ko") if (args.translate_summary or args.translate_full) else it.title
		except Exception:
			rec["title_translated"] = it.title

		# 개별 아이템 키워드: 제목+요약+본문 일부 기반
		base_text = ((it.title or "") + "\n" + (summary_en or "") + "\n" + (article_text or ""))
		terms, _scores = extract_keywords([base_text], top_n=7)
		rec["item_keywords"] = terms

		records.append(rec)
		corpus_for_keywords.append(base_text)

	# 전체 키워드: 모든 본문 합성 기반
	top_terms, _ = extract_keywords(corpus_for_keywords, top_n=25)

	from .report import render_report
	render_report(records, top_terms, args.outdir)
	print(f"Saved report to {os.path.join(args.outdir, 'index.html')} and articles.json")


if __name__ == "__main__":
	main()
