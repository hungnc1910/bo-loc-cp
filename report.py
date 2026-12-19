"""Tạo trang HTML báo cáo bộ lọc: danh sách gọn + trang chi tiết từng mã (mở bằng #MÃ)."""
import json

PAGE = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bộ lọc cổ phiếu VN</title>
<meta name="claude:search" content="Bảng kết quả bộ lọc cổ phiếu Việt Nam hằng ngày. Danh sách gọn các mã đạt tiêu chí cơ bản và định giá, đánh dấu mã đáng chú ý; bấm vào mã để xem chi tiết định giá, kỹ thuật, Wyckoff và tin tức. Giống một bảng sàng lọc cổ phiếu (stock screener).">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@700&family=Red+Hat+Text:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#070f26);--ink:light-dark(#0b1f4b,#e8ecf7);--band:#0b1f4b;--mut:light-dark(#5a6788,#9aa6c4);--line:light-dark(#e3e7f0,#1d2b52);--acc:#e0115f;--ok:#1a9e5a;--warn:#c27c00;--row:light-dark(#f5f7fb,#0d1a3a);--hot:light-dark(#fff4f8,#1e1036)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Red Hat Text",system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:"Red Hat Display",system-ui,sans-serif;line-height:1.05;margin:0}
.wrap{max-width:1100px;margin:0 auto;padding:0 16px}
.scroll{overflow-x:auto}
a{color:inherit}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
header{background:var(--band);color:#fff;padding:28px 0 22px}
header h1{font-size:clamp(28px,6vw,44px)}
header p{margin:8px 0 0;color:#c9d3ee}
.kpi{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:18px}
.kpi b{display:block;font:700 30px/1 "Red Hat Display",sans-serif}
.kpi b.hot{color:#ff5c97}
.kpi span{font-size:13px;color:#c9d3ee}
main.wrap{padding:24px 16px 40px}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px}
.bar button{font:600 15px "Red Hat Text",sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.bar button[aria-pressed=true]{background:var(--band);color:#fff;border-color:var(--band)}
.bar button:focus-visible,th button:focus-visible,a:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
table{border-collapse:collapse;width:100%;font-size:14px}
th{position:sticky;top:0;background:var(--bg);text-align:left;border-bottom:2px solid var(--ink);white-space:nowrap}
th button{all:unset;cursor:pointer;display:block;padding:10px 8px;font-weight:600}
th button[data-dir]::after{content:attr(data-dir);color:var(--acc);margin-left:4px}
td{padding:8px;border-bottom:1px solid var(--line);vertical-align:middle;white-space:nowrap}
td.n{text-align:right;font-variant-numeric:tabular-nums}
td:first-child,th:first-child{position:sticky;left:0;background:var(--bg);z-index:1}
tr.hot td{background:var(--hot)}tr.hot td:first-child{box-shadow:inset 3px 0 var(--acc)}
td:first-child a{text-decoration:none;display:block}
td:first-child b{font-family:"Red Hat Display",sans-serif;font-size:16px;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}
td:first-child a:hover b{text-decoration-color:var(--acc)}
td small{display:block;color:var(--mut);font-size:12px}
.cheap{color:var(--ok);font-weight:600}
.chip{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12.5px;font-weight:600;margin:1px 4px 1px 0;white-space:nowrap;background:var(--row);color:var(--mut)}
.chip.ok{background:var(--ok);color:#fff}.chip.acc{background:var(--acc);color:#fff}.chip.warn{background:var(--warn);color:#fff}
.chip.soft{background:var(--row);color:var(--ink)}
.mut{color:var(--mut)}
h2{font-size:24px;margin:34px 0 10px}
.foot{color:var(--mut);font-size:13px;margin-top:22px}
/* chi tiết */
#dv .back{display:inline-flex;align-items:center;min-height:44px;font-weight:600;text-decoration:none;color:var(--acc)}
#dv h2{font-size:clamp(30px,6vw,40px);margin:6px 0 4px}
.dsub{color:var(--mut);margin:0 0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:16px 0}
.card{border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.card h3{font-size:13px;font-family:"Red Hat Text",sans-serif;font-weight:600;color:var(--mut);margin:0 0 6px;text-transform:uppercase;letter-spacing:.03em}
.card .big{font:700 26px/1.1 "Red Hat Display",sans-serif}
.card dl{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin:8px 0 0;font-size:14px}
.card dt{color:var(--mut)}.card dd{margin:0;text-align:right;font-variant-numeric:tabular-nums}
.story{margin:10px 0;padding:10px 12px;border-left:3px solid var(--acc);background:var(--row)}
.news{list-style:none;padding:0;margin:8px 0 0}
.news li{padding:8px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:52px 1fr;gap:8px}
.news time{color:var(--mut);font-variant-numeric:tabular-nums}
.pn{display:flex;justify-content:space-between;gap:8px;margin-top:20px}
.pn a{min-height:44px;display:inline-flex;align-items:center;font-weight:600;text-decoration:none;color:var(--acc)}
</style></head><body>
<header><div class="wrap">
<h1 id="ttl"></h1>
<p id="sub"></p>
<div class="kpi" id="kpi"></div>
</div></header>
<main class="wrap">
<section id="lv">
<div class="bar" role="group" aria-label="Sắp xếp">
<span>Sắp theo:</span>
<button data-k="att" aria-pressed="true">Đáng chú ý</button>
<button data-k="tech">Kỹ thuật</button>
<button data-k="pe">P/E thấp</button>
<button data-k="pb">P/B thấp</button>
<button data-k="pe_disc">Rẻ hơn ngành</button>
<button data-k="up">Upside cao</button>
</div>
<div class="scroll"><table id="t"><thead><tr id="hd"></tr></thead><tbody id="tb"></tbody></table></div>
<section id="xs" hidden>
<h2>Đạt cơ bản, chưa đạt định giá nhưng có ✅ Wyckoff</h2>
<div class="scroll"><table><thead><tr><th>Mã</th><th>Giá</th><th>P/E / ngành</th><th>P/B / ngành</th><th>Wyckoff</th></tr></thead><tbody id="xb"></tbody></table></div>
</section>
<p class="foot">Bấm vào mã để xem chi tiết: P/E, P/B so với ngành và 5 năm, ROE, khuyến nghị Vietcap, ghi chú kỹ thuật, Wyckoff đầy đủ và tin 30 ngày. Dòng tô hồng = đáng chú ý (đạt kỹ thuật, ✅ Wyckoff hoặc có tin ⚠️ pháp lý). Số xanh: thấp hơn trung vị ngành (ICB cấp 2). Upside = giá mục tiêu Vietcap so với giá hiện tại (ý kiến của Vietcap, xem ngày báo cáo ở trang chi tiết). Nhãn tin gắn tự động theo từ khóa: ⚠️ pháp lý, 🔴 tiêu cực, 🟢 tích cực, 📌 sự kiện. ✅ Wyckoff = gợi ý cân nhắc mua (Spring hoặc LPS gần đây), cần xem lại biểu đồ. Dữ liệu: Vietcap. Tín hiệu sàng lọc, không phải khuyến nghị đầu tư.</p>
</section>
<section id="dv" hidden></section>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
{
const D=JSON.parse(document.getElementById('data').textContent);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const f0=x=>x==null?'–':Math.round(x).toLocaleString('vi-VN');
const f1=(x,d=1)=>x==null?'–':x.toLocaleString('vi-VN',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=x=>x==null?'–':(x>0?'+':'')+f1(x*100)+'%';
const IC={phap_ly:'⚠️',xau:'🔴',tot:'🟢',su_kien:'📌'};
const nsum=r=>{const c=r.nwc||{};return Object.keys(IC).filter(k=>c[k]).map(k=>IC[k]+c[k]).join(' ')};
const wshort=r=>String(r.wy||'').split(' | ')[0];
const ddmm=d=>String(d||'').slice(5).split('-').reverse().join('/');
document.getElementById('ttl').textContent=D.final>0?`${D.final} mã đạt đủ 3 lớp`:`${D.rows.length} mã đạt cơ bản, chờ kỹ thuật`;
document.getElementById('sub').textContent=`Bộ lọc cổ phiếu VN · dữ liệu phiên ${D.date} · quét ${D.all} mã`;
const tickN=D.rows.filter(r=>r.wbuy).length, legalN=D.rows.filter(r=>r.nwc&&r.nwc.phap_ly).length;
document.getElementById('kpi').innerHTML=[[D.AB,'đạt cơ bản + định giá'],[D.final,'đạt cả kỹ thuật',D.final>0],[tickN,'có ✅ Wyckoff',tickN>0],[legalN,'có tin ⚠️ pháp lý',legalN>0]].map(([v,l,h])=>`<div><b class="${h?'hot':''}">${esc(v)}</b><span>${esc(l)}</span></div>`).join('');
function chips(r){
 const c=[];
 if(r.tok)c.push('<span class="chip ok">Đạt kỹ thuật</span>');
 if(r.wbuy)c.push('<span class="chip ok">✅ Wyckoff</span>');
 if(r.nwc&&r.nwc.phap_ly)c.push('<span class="chip warn">⚠️ Pháp lý</span>');
 if(!r.tok&&r.tech>=6)c.push(`<span class="chip soft">Gần đạt ${esc(r.tech)}/7</span>`);
 if(r.story)c.push('<span class="chip acc">Có tóm tắt tin</span>');
 return c.join('');
}
for(const r of D.rows){
 r.pe_disc=r.pe&&r.pe_m?r.pe/r.pe_m:null;r.pb_disc=r.pb&&r.pb_m?r.pb/r.pb_m:null;
 r.hot=!!(r.tok||r.wbuy||(r.nwc&&r.nwc.phap_ly));
 r.att=(r.tok?1000:0)+(r.wbuy?500:0)+(r.nwc&&r.nwc.phap_ly?200:0)+(r.story?50:0)+(r.tech||0)*10;
 r.nwn=(r.nwc&&r.nwc.phap_ly?100:0)+(r.nwc?(r.nwc.xau||0)+(r.nwc.tot||0)+(r.nwc.su_kien||0):0);
}
const C=[['tk','Mã'],['att','Đáng chú ý'],['price','Giá'],['pe','P/E'],['pb','P/B'],['up','Upside'],['tech','Kỹ thuật'],['wbuy','Wyckoff'],['nwn','Tin 30N']];
const hd=document.getElementById('hd');
hd.innerHTML=C.map(([k,l])=>`<th><button data-k="${k}">${esc(l)}</button></th>`).join('');
let key='att',asc=false;
const desc={att:true,tech:true,wbuy:true,up:true,nwn:true};
function val(r,k){const v=r[k];return v==null?null:(typeof v==='boolean'?+v:v)}
let order=[];
function render(){
 const rows=[...D.rows].sort((a,b)=>{const x=val(a,key),y=val(b,key);if(x==null)return 1;if(y==null)return -1;const c=typeof x==='string'?x.localeCompare(y):x-y;return asc?c:-c});
 order=rows.map(r=>r.tk);
 document.getElementById('tb').innerHTML=rows.map(r=>`<tr class="${r.hot?'hot':''}">
<td><a href="#${esc(r.tk)}"><b>${esc(r.tk)}</b><small>${esc(r.ind)}</small></a></td>
<td>${chips(r)||'<span class="mut">–</span>'}</td>
<td class="n">${f0(r.price)}</td>
<td class="n ${r.pe&&r.pe_m&&r.pe<r.pe_m?'cheap':''}">${f1(r.pe)}</td>
<td class="n ${r.pb&&r.pb_m&&r.pb<r.pb_m?'cheap':''}">${f1(r.pb,2)}</td>
<td class="n ${r.up>0?'cheap':''}">${pct(r.up)}</td>
<td class="n">${esc(r.tech)}/7</td>
<td>${r.wbuy?'✅ ':''}${esc(wshort(r))}</td>
<td>${nsum(r)||'<span class="mut">–</span>'}</td></tr>`).join('');
 hd.querySelectorAll('button').forEach(b=>{if(b.dataset.k===key)b.dataset.dir=asc?'▲':'▼';else delete b.dataset.dir});
 document.querySelectorAll('.bar button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===key));
}
function sortBy(k,fromBar){if(fromBar){key=k;asc=!desc[k]}else{asc=key===k?!asc:!desc[k];key=k}render()}
hd.addEventListener('click',e=>{const b=e.target.closest('button');if(b)sortBy(b.dataset.k,false)});
document.querySelector('.bar').addEventListener('click',e=>{const b=e.target.closest('button');if(b)sortBy(b.dataset.k,true)});
render();
if(D.extra.length){document.getElementById('xs').hidden=false;document.getElementById('xb').innerHTML=D.extra.map(r=>`<tr><td><b>${esc(r.tk)}</b><small>${esc(r.ind)}</small></td><td class="n">${f0(r.price)}</td><td class="n">${f1(r.pe)} / ${f1(r.pe_m)}</td><td class="n">${f1(r.pb,2)} / ${f1(r.pb_m,2)}</td><td>✅ ${esc(r.wy)}</td></tr>`).join('')}
const cmp=(v,m,d)=>`<dd>${f1(m,d)}${v&&m&&v<m?' <span class="cheap">· rẻ hơn</span>':''}</dd>`;
function detail(r){
 const i=order.indexOf(r.tk),pv=order[i-1],nx=order[i+1];
 const nw=(r.nw||[]).map(n=>`<li><time>${esc(ddmm(n.d))}</time><span>${(n.tags||[]).map(k=>IC[k]).join('')} ${esc(n.title)}</span></li>`).join('');
 return `<a class="back" href="#">← Danh sách</a>
<h2>${esc(r.tk)}</h2><p class="dsub">${esc(r.ind)} · giá ${f0(r.price)} · phiên ${esc(D.date)}<br>Qua lớp định giá vì rẻ so với: ${esc(r.vs)}</p>
<div>${chips(r)}</div>
${r.story?`<p class="story">${esc(r.story)}</p>`:''}
<div class="grid">
<div class="card"><h3>P/E</h3><div class="big">${f1(r.pe)}</div><dl><dt>Trung vị ngành</dt>${cmp(r.pe,r.pe_m,1)}<dt>Trung vị 5 năm</dt>${cmp(r.pe,r.pe5,1)}</dl></div>
<div class="card"><h3>P/B</h3><div class="big">${f1(r.pb,2)}</div><dl><dt>Trung vị ngành</dt>${cmp(r.pb,r.pb_m,2)}<dt>Trung vị 5 năm</dt>${cmp(r.pb,r.pb5,2)}</dl></div>
<div class="card"><h3>ROE 3 năm</h3><div class="big">${f1(r.roe*100,0)}%</div><dl><dt>Nợ vay/VCSH</dt><dd>${r.bank?'Ngân hàng':f1(r.de,2)}</dd></dl></div>
<div class="card"><h3>Vietcap</h3><div class="big ${r.up>0?'cheap':''}">${pct(r.up)}</div>${r.up==null?'<p class="mut" style="margin:8px 0 0">Chưa có báo cáo</p>':`<dl><dt>Khuyến nghị</dt><dd>${esc(r.rt)}</dd><dt>Giá mục tiêu</dt><dd>${f0(r.tp)}</dd><dt>Ngày báo cáo</dt><dd>${esc(r.rtd)}</dd></dl>`}</div>
<div class="card"><h3>Kỹ thuật</h3><div class="big">${esc(r.tech)}/7</div><dl><dt>So với MA50</dt><dd>${pct(r.ma50)}</dd></dl><p class="mut" style="margin:6px 0 0">${esc(r.note)||'–'}</p></div>
<div class="card"><h3>Wyckoff</h3><div>${r.wbuy?'✅ ':''}${esc(r.wy)}</div></div>
</div>
<h3 style="font-size:20px;margin-top:24px">Tin 30 ngày ${nsum(r)?`<span class="mut" style="font-size:15px">· ${nsum(r)}</span>`:''}</h3>
${nw?`<ul class="news">${nw}</ul>`:'<p class="mut">Không có tin.</p>'}
<nav class="pn">${pv?`<a href="#${esc(pv)}">← ${esc(pv)}</a>`:'<span></span>'}${nx?`<a href="#${esc(nx)}">${esc(nx)} →</a>`:''}</nav>`;
}
const lv=document.getElementById('lv'),dv=document.getElementById('dv');
function route(){
 const tk=decodeURIComponent(location.hash.slice(1)),r=D.rows.find(x=>x.tk===tk);
 if(r){dv.innerHTML=detail(r);dv.hidden=false;lv.hidden=true;window.scrollTo(0,0)}
 else{dv.hidden=true;lv.hidden=false}
}
addEventListener('hashchange',route);route();
}
</script>
</body></html>"""


def write(path, meta, rows, extra):
    data = dict(meta, rows=rows, extra=extra)
    s = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    open(path, "w", encoding="utf-8").write(PAGE.replace("__DATA__", s))
