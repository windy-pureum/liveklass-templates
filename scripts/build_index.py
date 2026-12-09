"""review.html에서 카드 목록·제목·예시 이미지를 읽어, 수정 후(현재 발송) 버전만 보여주는 index.html(사이트 첫 화면)을 만든다.
사용: python3 scripts/build_index.py .  (review.html의 카드·제목을 바꾼 뒤 다시 실행)
"""
import html
import json
import pathlib
import re
import sys

repo = pathlib.Path(sys.argv[1])
src = (repo / "review.html").read_text()

# ── 탭(카테고리) 이름
tab_labels = dict(re.findall(r"showTab\('([a-z]+)',this\);return false\">([^<]+?)\s*<span", src))

# ── 카테고리별 카드
cats = []
for m in re.finditer(r'<div id="tab-([a-z]+)" class="category-section[^"]*">', src):
    key = m.group(1)
    end = src.find('<div id="tab-', m.end())
    seg = src[m.end(): end if end > 0 else len(src)]
    cards = []
    for c in re.finditer(r'<div class="card" data-id="([^"]+)">(.*?)class="after-iframe" data-src="([^"]+)"', seg, re.S):
        cid, body, path = c.groups()
        name = re.search(r'<span class="card-name">([^<]*)</span>', body)
        desc = re.search(r'<span class="card-desc">([^<]*)</span>', body)
        cards.append({
            "id": cid,
            "name": html.unescape(name.group(1)) if name else cid,
            "desc": html.unescape(desc.group(1)) if desc else "",
            "src": path,
        })
    cats.append({"key": key, "label": tab_labels.get(key, key).strip(), "cards": cards})

# ── 제목·예시 이미지 데이터(JS 그대로 재사용)
js_start = src.rfind("/*", 0, src.find("const SUBJ_BEFORE"))
js_end = src.find("function fillSubjects")
data_js = src[js_start:js_end]

total = sum(len(c["cards"]) for c in cats)

page = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>현재 발송 메일 — Liveklass</title>
<style>
:root{--bg:#F5F7FA;--card:#fff;--line:#E2E8F0;--text:#1E293B;--sub:#64748B;--weak:#94A3B8;--accent:#2E8CFF;--accent-bg:#EFF6FF}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Noto Sans KR',sans-serif;font-size:14px}
.top{position:sticky;top:0;z-index:10;background:#fff;border-bottom:1px solid var(--line)}
.top-inner{max-width:1180px;margin:0 auto;padding:14px 16px 0}
.title-row{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center}
h1{font-size:18px;margin:0}
h1 small{font-size:13px;color:var(--sub);font-weight:500;margin-left:6px}
.links{display:flex;gap:12px;font-size:12.5px;flex-wrap:wrap}.links a{color:var(--accent);text-decoration:none;font-weight:600}
.tools{margin-left:auto;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.search{border:1px solid var(--line);border-radius:8px;padding:7px 10px;font-size:13px;width:200px;max-width:100%}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.seg button{border:0;background:#fff;padding:7px 12px;font-size:13px;cursor:pointer;color:var(--sub)}
.seg button.on{background:var(--accent);color:#fff;font-weight:600}
nav{display:flex;gap:4px;overflow-x:auto;padding:12px 0 0;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
nav a{white-space:nowrap;text-decoration:none;color:var(--sub);padding:8px 12px;border-bottom:2px solid transparent;font-weight:600;font-size:13px}
nav a.on{color:var(--accent);border-bottom-color:var(--accent)}
nav a .n{font-size:11px;background:#F1F5F9;color:var(--sub);border-radius:10px;padding:1px 6px;margin-left:4px}
main{max-width:1180px;margin:0 auto;padding:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:16px}
body.mobile .grid{grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr))}
.card{min-width:0;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.card[hidden]{display:none}
.head{padding:14px 16px;border-bottom:1px solid var(--line)}
.name{font-weight:700;font-size:15px}
.id{font-family:ui-monospace,Menlo,monospace;font-size:11.5px;color:var(--sub);background:#F1F5F9;border-radius:4px;padding:1px 6px;margin-left:6px;vertical-align:1px}
.desc{color:var(--sub);font-size:12.5px;margin-top:4px}
.subj{margin-top:8px;font-size:12.5px;background:var(--accent-bg);border-radius:6px;padding:6px 8px;word-break:break-all}
.subj b{color:var(--accent);margin-right:6px}
.frame-wrap{background:#fff;display:flex;justify-content:center;padding:8px 0}
iframe{min-width:0;border:0;width:100%;max-width:630px;height:600px;display:block;background:#fff}
body.mobile iframe{max-width:360px;outline:1px solid var(--line)}
.foot{border-top:1px solid var(--line);padding:8px 16px;font-size:12px;display:flex;justify-content:space-between;color:var(--weak)}
.foot a{color:var(--accent);text-decoration:none;font-weight:600}
@media (max-width:640px){.tools{margin-left:0;width:100%}.search{flex:1;width:auto}main{padding:12px}}
.empty{color:var(--sub);text-align:center;padding:40px 0;display:none}
</style>
</head>
<body>
<div class="top"><div class="top-inner">
  <div class="title-row">
    <h1>현재 발송 메일<small>""" + str(total) + """종 · 변수는 $%이름%$ 그대로 표시</small></h1>
    <div class="links"><a href="/review.html">수정 전·후 비교</a><a href="/mobile.html">모바일</a><a href="/darkmode.html">다크모드</a><a href="/legacy.html">이전 전체 목록(알림톡 포함)</a></div>
    <div class="tools">
      <input class="search" type="search" placeholder="이름·ID·제목 검색" oninput="filter(this.value)">
      <div class="seg"><button class="on" onclick="setView(false,this)">PC</button><button onclick="setView(true,this)">모바일</button></div>
    </div>
  </div>
  <nav id="nav"></nav>
</div></div>
<main><div class="grid" id="grid"></div><p class="empty" id="empty">검색 결과가 없어요.</p></main>
<script>
const CATS = """ + json.dumps(cats, ensure_ascii=False) + """;
""" + data_js + """
function replaceVars(html, map){return html.replace(/\\$%([^%]+)%\\$/g,(_,k)=>(map[k]!==undefined?map[k]:`$%${k}%$`));}
const subj = id => (SUBJ_AFTER_OVERRIDES[id] || SUBJ_BEFORE[id] || '');
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let cur = 'all';

function render(){
  const nav = document.getElementById('nav');
  const all = CATS.reduce((n,c)=>n+c.cards.length,0);
  nav.innerHTML = `<a href="#" data-k="all" class="on">전체<span class="n">${all}</span></a>` +
    CATS.map(c=>`<a href="#" data-k="${c.key}">${esc(c.label)}<span class="n">${c.cards.length}</span></a>`).join('');
  nav.onclick = e => { const a = e.target.closest('a'); if(!a) return; e.preventDefault();
    nav.querySelectorAll('a').forEach(x=>x.classList.toggle('on', x===a)); cur = a.dataset.k; filter(document.querySelector('.search').value); };
  document.getElementById('grid').innerHTML = CATS.flatMap(c=>c.cards.map(k=>{
    const s = subj(k.id);
    return `<article class="card" data-cat="${c.key}" data-q="${esc((k.name+' '+k.id+' '+s+' '+k.desc).toLowerCase())}">
      <div class="head"><div><span class="name">${esc(k.name)}</span><span class="id">${esc(k.id)}</span></div>
      ${k.desc?`<div class="desc">${esc(k.desc)}</div>`:''}
      ${s?`<div class="subj"><b>제목</b>${esc(s)}</div>`:''}</div>
      <div class="frame-wrap"><iframe data-src="${k.src}" title="${esc(k.name)}"></iframe></div>
      <div class="foot"><span>${esc(c.label)}</span><a href="${k.src}" target="_blank">새 창으로 열기 ↗</a></div>
    </article>`;})).join('');
  const io = new IntersectionObserver(es => es.forEach(e => { if(e.isIntersecting){ load(e.target); io.unobserve(e.target);} }), {rootMargin:'600px'});
  document.querySelectorAll('iframe[data-src]').forEach(f=>io.observe(f));
}

async function load(f){
  try{
    const html = await fetch(f.dataset.src).then(r=>{ if(!r.ok) throw 0; return r.text(); });
    f.srcdoc = replaceVars(html, EX_IMG);
    f.onload = () => fit(f);
  }catch(e){ f.srcdoc = '<p style="padding:20px;color:#94A3B8;font-family:sans-serif">불러오기 실패</p>'; }
}
function fit(f){ try{ const d=f.contentDocument; f.style.height='10px'; f.style.height = Math.max(200, d.documentElement.scrollHeight) + 'px'; }catch(e){} }
function setView(m,btn){ document.body.classList.toggle('mobile',m); btn.parentNode.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b===btn));
  setTimeout(()=>document.querySelectorAll('iframe').forEach(fit),50); }
function filter(q){ q=(q||'').trim().toLowerCase(); let n=0;
  document.querySelectorAll('.card').forEach(c=>{ const ok=(cur==='all'||c.dataset.cat===cur)&&(!q||c.dataset.q.includes(q)); c.hidden=!ok; if(ok) n++; });
  document.getElementById('empty').style.display = n?'none':'block'; }
render();
</script>
</body>
</html>
"""
(repo / "index.html").write_text(page)
print("cards", total, [(c["label"], len(c["cards"])) for c in cats])
