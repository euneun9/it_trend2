# AI 뉴스 크롤러

`https://www.artificialintelligence-news.com/artificial-intelligence-news/`에서 최신 AI 뉴스 기사 목록을 크롤링하고, 한국어 번역(요약/전체), 키워드 분석, 링크 포함 HTML 리포트를 생성합니다.

## 설치

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## 사용법

### 기본 사용법

```bash
# 요약 번역 + 키워드 + HTML/JSON 출력
python -m tc_crawler.ai_news_cli --limit 20 --translate-summary --provider google --outdir ai_output

# 전체 본문 번역 포함
python -m tc_crawler.ai_news_cli --limit 10 --translate-full --provider google --outdir ai_output

# 번역 없이 구조만 수집
python -m tc_crawler.ai_news_cli --limit 20 --provider none --outdir ai_output
```

### 간단한 테스트

```bash
# 단계별 테스트 실행
python test_step_by_step.py

# 직접 실행
python run_ai_news.py
```

## 옵션

- `--limit`: 수집 기사 수 (기본값: 20)
- `--translate-summary`: 요약 번역 활성화
- `--translate-full`: 전체 본문 번역(요약 포함)
- `--provider`: `none`(미번역), `google`(deep-translator 기반), `deepl`, `openai`
- `--outdir`: 결과 저장 폴더. `index.html`, `articles.json`, `dashboard.html` 생성

## 출력 파일

- `index.html`: 웹 리포트 (기사 카드 형태)
- `articles.json`: 기사 데이터와 키워드 정보 (JSON)
- `dashboard.html`: 대시보드 (워드클라우드 포함)

## 생성된 파일들

### tc_crawler/ai_news_crawler.py
- AI 뉴스 사이트에서 기사 목록 크롤링
- 기사 제목, URL, 카테고리, 이미지 등 메타데이터 추출

### tc_crawler/ai_news_parser.py
- 개별 기사 본문 추출
- 불필요한 요소 제거 (쿠키 동의, 광고 등)

### tc_crawler/ai_news_cli.py
- 명령행 인터페이스
- 크롤링, 번역, 키워드 분석 통합 실행

### tc_crawler/ai_news_report.py
- HTML 리포트 생성
- 대시보드 및 워드클라우드 포함

## 주의사항

- AI 뉴스 사이트 약관/robots.txt 준수
- 요청 간 간격 필요 시 코드에서 `sleep_sec` 사용
- 무료 번역기 품질/제한이 있으므로 상업용은 정식 API 사용 권장

## 테스트 결과

현재 구현된 크롤러는 다음과 같이 작동합니다:

1. ✅ AI 뉴스 사이트에서 기사 목록 크롤링
2. ✅ 기사 메타데이터 추출 (제목, URL, 카테고리, 이미지)
3. ✅ 개별 기사 본문 추출 (필터링 적용)
4. ✅ 키워드 분석 (TF-IDF 기반)
5. ✅ HTML 리포트 생성 (카드 형태)
6. ✅ JSON 데이터 출력
7. ✅ 대시보드 생성 (워드클라우드 포함)

## 예시 실행 결과

```bash
$ python test_step_by_step.py
AI 뉴스 크롤러 단계별 테스트

1단계: HTML 크롤링
HTML 길이: 293840 문자
파싱된 기사 수: 3

2단계: 기사 처리
기사 1 처리 중: Gemini Enterprise: Google aims to put an AI agent ...
  본문 길이: 1191 문자
기사 2 처리 중: Can Cisco's new AI data centre router tackle the i...
  본문 길이: 1191 문자
기사 3 처리 중: AI value remains elusive despite soaring investmen...
  본문 길이: 1191 문자

3단계: 키워드 분석
상위 키워드: ['ai value', 'despite', 'despite soaring', 'elusive', 'elusive despite', 'investment', 'investment store', 'remains', 'remains elusive', 'soaring']

4단계: 리포트 생성

완료! 총 3개 기사 처리
결과 파일:
- ai_output/index.html
- ai_output/articles.json
- ai_output/dashboard.html
```
