# TechCrunch 최신 기사 크롤러/번역/키워드 리포터

`https://techcrunch.com/latest/`에서 기사 목록을 크롤링하고, 한국어 번역(요약/전체), 키워드 분석, 링크 포함 HTML 리포트를 생성합니다.

## 설치

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## 사용법

```bash
# 요약 번역 + 키워드 + HTML/JSON 출력
python -m tc_crawler.cli --limit 20 --translate-summary --provider google --outdir output

# 전체 본문 번역 포함
python -m tc_crawler.cli --limit 10 --translate-full --provider google --outdir output

# 번역 없이 구조만 수집
python -m tc_crawler.cli --limit 20 --provider none --outdir output
```

옵션
- `--limit`: 수집 기사 수
- `--translate-summary`: 요약 번역 활성화
- `--translate-full`: 전체 본문 번역(요약 포함)
- `--provider`: `none`(미번역), `google`(deep-translator 기반), `deepl`, `openai`
- `--outdir`: 결과 저장 폴더. `index.html`, `articles.json` 생성

## 주의/권장
- TechCrunch 약관/robots.txt 준수, 요청 간 간격 필요 시 코드에서 `sleep_sec` 사용
- 무료 번역기 품질/제한이 있으므로 상업용은 정식 API 사용 권장
