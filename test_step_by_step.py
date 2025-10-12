#!/usr/bin/env python3
"""
AI 뉴스 크롤러 단계별 테스트
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    print("AI 뉴스 크롤러 단계별 테스트")
    
    try:
        # 1단계: 크롤링
        print("\n1단계: HTML 크롤링")
        from tc_crawler.ai_news_crawler import fetch_latest_html, parse_list_items
        html = fetch_latest_html()
        print(f"HTML 길이: {len(html)} 문자")
        
        items = parse_list_items(html, limit=3)
        print(f"파싱된 기사 수: {len(items)}")
        
        # 2단계: 기사 처리
        print("\n2단계: 기사 처리")
        from tc_crawler.ai_news_parser import extract_article
        from tc_crawler.translator import Translator
        from tc_crawler.keywords import extract_keywords
        
        translator = Translator(provider="none")
        records = []
        corpus_for_keywords = []
        
        for i, item in enumerate(items):
            print(f"기사 {i+1} 처리 중: {item.title[:50]}...")
            
            # 본문 추출
            article_text = ""
            try:
                art = extract_article(item.url)
                article_text = art.content_text
                print(f"  본문 길이: {len(article_text)} 문자")
            except Exception as e:
                print(f"  본문 추출 실패: {e}")
            
            # 요약 생성
            summary_en = " ".join(article_text.split("\n")[:2]).strip() if article_text else ""
            
            # 키워드 추출
            base_text = item.title + "\n" + summary_en + "\n" + article_text
            terms, _ = extract_keywords([base_text], top_n=7)
            
            record = {
                "title": item.title,
                "url": item.url,
                "category": item.category,
                "authors": item.authors,
                "published_at": item.published_at.isoformat() if item.published_at else "",
                "image_url": item.image_url,
                "summary_en": summary_en,
                "title_translated": item.title,
                "item_keywords": terms
            }
            
            records.append(record)
            corpus_for_keywords.append(base_text)
        
        # 3단계: 전체 키워드 분석
        print("\n3단계: 키워드 분석")
        top_terms, _ = extract_keywords(corpus_for_keywords, top_n=25)
        print(f"상위 키워드: {top_terms[:10]}")
        
        # 4단계: 리포트 생성
        print("\n4단계: 리포트 생성")
        from tc_crawler.ai_news_report import render_report
        render_report(records, top_terms, "ai_output")
        
        print(f"\n완료! 총 {len(records)}개 기사 처리")
        print("결과 파일:")
        print("- ai_output/index.html")
        print("- ai_output/articles.json")
        print("- ai_output/dashboard.html")
        
    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
