from typing import List, Dict, Any
from jinja2 import Template
import json
import os
from .models import ListItem


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
	<meta charset="utf-8" />
	<meta name="viewport" content="width=device-width, initial-scale=1" />
	<title>TechCrunch 최신 기사 리포트</title>
	<style>
		body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;line-height:1.5;margin:24px;color:#111}
		h1{font-size:24px;margin:0 0 12px}
		.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
		.card{border:1px solid #ddd;border-radius:10px;overflow:hidden;background:#fff;display:flex;flex-direction:column}
		.card img{width:100%;height:160px;object-fit:cover}
		.card .content{padding:12px}
		.meta{font-size:12px;color:#666;margin:6px 0}
		.badge{display:inline-block;background:#e6f2ff;color:#07499a;padding:2px 8px;border-radius:999px;font-size:12px;margin-right:6px}
		.keywords{margin:12px 0}
		.keywords a{display:inline-block;margin:3px 6px 0 0;padding:4px 8px;background:#f5f5f5;border-radius:8px;text-decoration:none;color:#222}
	</style>
</head>
<body>
	<h1>TechCrunch 최신 기사 리포트</h1>
	<p>총 {{ items|length }}건 · 키워드 상위: {% for kw in keywords %}<span class="badge">{{ kw }}</span>{% endfor %}</p>
	<div class="grid">
		{% for it in items %}
		<div class="card">
			{% if it.image_url %}<img src="{{ it.image_url }}" alt="" />{% endif %}
			<div class="content">
				<div class="meta">{{ it.category or 'Uncategorized' }} · {{ it.published_at or '' }}</div>
				<h3><a href="{{ it.url }}" target="_blank" rel="noopener">{{ it.title_translated or it.title }}</a></h3>
				{% if it.summary_ko %}<p>{{ it.summary_ko }}</p>{% endif %}
				<div class="keywords">
					{% for k in it.item_keywords or [] %}
						<a href="{{ it.url }}" target="_blank" rel="noopener">#{{ k }}</a>
					{% endfor %}
				</div>
			</div>
		</div>
		{% endfor %}
	</div>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang=\"ko\">
<head>
	<meta charset=\"utf-8\" />
	<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
	<title>오늘의 IT 대시보드</title>
	<style>
		body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;line-height:1.5;margin:24px;color:#111}
		h1{font-size:26px;margin:0 0 12px}
		.container{display:grid;grid-template-columns:360px 1fr;gap:24px}
		.panel{border:1px solid #e5e7eb;border-radius:12px;padding:16px;background:#fff}
		#cloud{height:320px;border:1px dashed #e5e7eb;border-radius:12px;display:flex;align-items:center;justify-content:center}
		.article{border-bottom:1px solid #eee;padding:12px 0}
		.article h3{margin:0 0 6px;font-size:16px}
		.article .meta{font-size:12px;color:#666}
		.tag{display:inline-block;margin:3px 6px 0 0;padding:3px 8px;background:#f5f5f5;border-radius:999px;font-size:12px}
		button{cursor:pointer}
		.modal{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;align-items:center;justify-content:center;padding:20px}
		.modal .box{background:#fff;border-radius:12px;max-width:900px;max-height:80vh;overflow:auto;padding:20px;width:100%}
	</style>
</head>
<body>
	<h1>오늘의 IT 대시보드</h1>
	<div class=\"container\">
		<div class=\"panel\">
			<h2>워드클라우드</h2>
			<canvas id=\"cloud\">키워드를 로드하는 중…</canvas>
		</div>
		<div class=\"panel\">
			<h2>기사 목록</h2>
			<div id=\"list\"></div>
		</div>
	</div>
	<div class=\"modal\" id=\"modal\">
		<div class=\"box\">
			<div id=\"modal-content\"></div>
			<div style=\"text-align:right;margin-top:12px;\"><button onclick=\"closeModal()\">닫기</button></div>
		</div>
	</div>
	<script>
	const ITEMS = {{ items_json | safe }};
	function init(){
		renderList(ITEMS);
		renderCloud(ITEMS);
	}
	function renderList(items){
		const root = document.getElementById('list');
		root.innerHTML = '';
		for(const it of items){
			const div = document.createElement('div');
			div.className = 'article';
			const title = it.title_translated || it.title;
			const a = document.createElement('a'); a.href = it.url; a.target='_blank'; a.rel='noopener'; a.textContent = title;
			const h3 = document.createElement('h3'); h3.appendChild(a);
			const meta = document.createElement('div'); meta.className='meta'; meta.textContent = (it.category||'') + ' · ' + (it.published_at||'');
			const p = document.createElement('p'); p.textContent = it.summary_ko || it.summary_en || '';
			const btn = document.createElement('button'); btn.textContent = '상세 보기'; btn.onclick = ()=> openModal(it);
			const kw = document.createElement('div');
			if(Array.isArray(it.item_keywords)){
				for(const k of it.item_keywords){ const span = document.createElement('span'); span.className='tag'; span.textContent = '#'+k; kw.appendChild(span);} }
			div.appendChild(h3); div.appendChild(meta); div.appendChild(p); div.appendChild(kw); div.appendChild(btn);
			root.appendChild(div);
		}
	}
	function openModal(it){
		const box = document.getElementById('modal-content');
		box.innerHTML = '';
		const h2 = document.createElement('h2'); h2.textContent = it.title_translated || it.title; box.appendChild(h2);
		const link = document.createElement('a'); link.href = it.url; link.target='_blank'; link.rel='noopener'; link.textContent = '원문 열기'; box.appendChild(link);
		const pre = document.createElement('pre'); pre.style.whiteSpace='pre-wrap'; pre.textContent = it.full_ko || it.summary_ko || it.summary_en || ''; box.appendChild(pre);
		document.getElementById('modal').style.display='flex';
	}
	function closeModal(){ document.getElementById('modal').style.display='none'; }
	function renderCloud(items){
		const counts = new Map();
		for(const it of items){
			if(Array.isArray(it.item_keywords)){
				for(const k of it.item_keywords){ counts.set(k, (counts.get(k)||0)+1); }
			}
		}
		const canvas = document.getElementById('cloud');
		const ctx = canvas.getContext('2d');
		const width = canvas.width = canvas.clientWidth; const height = canvas.height = canvas.clientHeight;
		ctx.clearRect(0,0,width,height);
		const entries = [...counts.entries()].sort((a,b)=>b[1]-a[1]).slice(0,50);
		let x = 16, y = 40, lineH = 36;
		for(const [word, freq] of entries){
			const fontSize = Math.max(12, Math.min(40, 12 + freq*4));
			ctx.font = `bold ${fontSize}px Arial`;
			ctx.fillStyle = `hsl(${(freq*40)%360},70%,30%)`;
			const w = ctx.measureText(word).width;
			if(x + w > width - 20){ x = 16; y += lineH; }
			ctx.fillText(word, x, y);
			x += w + 18;
		}
	}
	init();
	</script>
</body>
</html>
"""


def render_report(items: List[Dict[str, Any]], keywords: List[str], outdir: str) -> None:
	os.makedirs(outdir, exist_ok=True)
	# HTML
	tpl = Template(HTML_TEMPLATE)
	html = tpl.render(items=items, keywords=keywords)
	with open(os.path.join(outdir, "index.html"), "w", encoding="utf-8") as f:
		f.write(html)
	# JSON
	with open(os.path.join(outdir, "articles.json"), "w", encoding="utf-8") as f:
		json.dump(items, f, ensure_ascii=False, indent=2)
	# Dashboard with embedded data
	items_json = json.dumps(items, ensure_ascii=False)
	dash = Template(DASHBOARD_TEMPLATE).render(items_json=items_json)
	with open(os.path.join(outdir, "dashboard.html"), "w", encoding="utf-8") as f:
		f.write(dash)
