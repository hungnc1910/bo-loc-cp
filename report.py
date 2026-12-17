"""Tạo trang HTML báo cáo bộ lọc, bảng sắp xếp được theo mọi cột (P/E, P/B...)."""
import json

PAGE = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bộ lọc cổ phiếu VN</title>
<meta name="claude:search" content="Bảng kết quả bộ lọc cổ phiếu Việt Nam hằng ngày. Liệt kê các mã đạt tiêu chí cơ bản và định giá, kèm P/E, P/B so với ngành, trạng thái kỹ thuật và giai đoạn Wyckoff. Bấm tiêu đề cột để sắp xếp. Giống một bảng sàng lọc cổ phiếu (stock screener).">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@700&family=Red+Hat+Text:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#070f26);--ink:light-dark(#0b1f4b,#e8ecf7);--band:#0b1f4b;--mut:light-dark(#5a6788,#9aa6c4);--line:light-dark(#e3e7f0,#1d2b52);--acc:#e0115f;--ok:#1a9e5a;--row:light-dark(#f5f7fb,#0d1a3a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Red Hat Text",system-ui,sans-serif;overflow-x:clip}
h1,h2{font-family:"Red Hat Display",system-ui,sans-serif;line-height:1.05;margin:0}
.wrap{max-width:1240px;margin:0 auto;padding:0 16px}
.scroll{overflow-x:auto}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>
<style>
header{background:var(--band);color:#fff;padding:28px 0 22px}
header h1{font-size:clamp(28px,6vw,44px)}
header p{margin:8px 0 0;color:#c9d3ee}
.kpi{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:18px}
.kpi b{display:block;font:700 30px/1 "Red Hat Display",sans-serif}
.kpi b.hot{color:#ff5c97}
.kpi span{font-size:13px;color:#c9d3ee}
</style>
<header><div class="wrap">
<h1 id="ttl"></h1>
<p id="sub"></p>
<div class="kpi" id="kpi"></div>
</div></header>
<style>
main{padding:20px 0 40px}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px}
.bar button{font:600 15px "Red Hat Text",sans-serif;min-height:44px;padding:0 16px;border-radius:22px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.bar button[aria-pressed=true]{background:var(--band);color:#fff;border-color:var(--band)}
.bar button:focus-visible,th button:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
table{border-collapse:collapse;width:100%;font-size:14px}
th{position:sticky;top:0;background:var(--bg);text-align:left;border-bottom:2px solid var(--ink);white-space:nowrap}
th button{all:unset;cursor:pointer;display:block;padding:10px 8px;font-weight:600}
th button[data-dir]::after{content:attr(data-dir);color:var(--acc);margin-left:4px}
td{padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td:first-child,th:first-child{position:sticky;left:0;background:var(--bg);z-index:1}
td:first-child{min-width:110px}td:first-child b{font-family:"Red Hat Display",sans-serif;font-size:16px}
td small{display:block;color:var(--mut);font-size:12px}
.cheap{color:var(--ok);font-weight:600}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;font-size:13px;font-weight:600;white-space:nowrap}
.tag.y{background:var(--ok);color:#fff}.tag.no{background:var(--row);color:var(--mut)}
.wy{min-width:220px}.note{min-width:200px;color:var(--mut)}
.tick{color:var(--ok);font-weight:700}
.nw{min-width:300px;font-size:13px}.ni{margin:2px 0}.ni span,.mut{color:var(--mut)}.ns{display:block;margin-bottom:2px}
.st{margin:0 0 6px;padding:6px 8px;border-left:3px solid var(--acc);background:var(--row);font-size:13px}
h2{font-size:24px;margin:34px 0 10px}
.foot{color:var(--mut);font-size:13px;margin-top:22px}
</style>
<main class="wrap">
<div class="bar" role="group" aria-label="Sắp xếp">
<span>Sắp theo:</span>
<button data-k="tech" aria-pressed="true">Kỹ thuật</button>
<button data-k="pe">P/E thấp</button>
<button data-k="pb">P/B thấp</button>
<button data-k="pe_disc">Rẻ hơn ngành (P/E)</button>
<button data-k="pb_disc">Rẻ hơn ngành (P/B)</button>
<button data-k="pe_hist">Rẻ hơn 5 năm (P/E)</button>
<button data-k="up">Upside cao</button>
</div>
<div class="scroll"><table id="t"><thead><tr id="hd"></tr></thead><tbody id="tb"></tbody></table></div>
<section id="xs" hidden>
<h2>Đạt cơ bản, chưa đạt định giá nhưng có ✅ Wyckoff</h2>
<div class="scroll"><table><thead><tr><th>Mã</th><th>Giá</th><th>P/E / ngành</th><th>P/B / ngành</th><th>Wyckoff</th></tr></thead><tbody id="xb"></tbody></table></div>
</section>
<p class="foot">P/E, P/B ngành là trung vị nhóm ngành ICB cấp 2; 5N là trung vị 5 năm của chính mã. Qua lớp định giá khi rẻ hơn ngành, hoặc cả P/E và P/B thấp hơn mức 5 năm. Số xanh: thấp hơn mức so sánh. Upside Vietcap = giá mục tiêu của Vietcap so với giá hiện tại, kèm khuyến nghị và ngày ra báo cáo; mã không có báo cáo để trống. Tin 30 ngày: tiêu đề công bố thông tin và giao dịch nội bộ, gắn nhãn tự động theo từ khóa (⚠️ pháp lý, 🔴 tiêu cực, 🟢 tích cực, 📌 sự kiện), chỉ để biết cần đọc kỹ mã nào. Đoạn viền hồng là tóm tắt câu chuyện do Claude viết cho các mã nổi bật. ✅ Wyckoff = gợi ý cân nhắc mua (Spring hoặc LPS gần đây), cần xem lại biểu đồ. Dữ liệu: Vietcap. Tín hiệu sàng lọc, không phải khuyến nghị đầu tư.</p>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
{
const D=JSON.parse(document.getElementById('data').textContent);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const f0=x=>x==null?'–':Math.round(x).toLocaleString('vi-VN');
const f1=(x,d=1)=>x==null?'–':x.toLocaleString('vi-VN',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=x=>x==null?'–':(x>0?'+':'')+f1(x*100)+'%';
document.getElementById('ttl').textContent=D.final>0?`${D.final} mã đạt đủ 3 lớp`:`${D.rows.length} mã đạt cơ bản, chờ kỹ thuật`;
document.getElementById('sub').textContent=`Bộ lọc cổ phiếu VN · dữ liệu phiên ${D.date} · quét ${D.all} mã`;
const tickN=D.rows.filter(r=>r.wbuy).length;
document.getElementById('kpi').innerHTML=[[D.AB,'đạt cơ bản + định giá'],[D.final,'đạt cả kỹ thuật',D.final>0],[tickN,'có ✅ Wyckoff',tickN>0]].map(([v,l,h])=>`<div><b class="${h?'hot':''}">${esc(v)}</b><span>${esc(l)}</span></div>`).join('');
const C=[['tk','Mã'],['price','Giá'],['ma50','vs MA50'],['pe','P/E'],['pe_m','P/E ngành'],['pb','P/B'],['pb_m','P/B ngành'],['pe5','P/E 5N'],['pb5','P/B 5N'],['vs','Rẻ so với'],['up','Upside Vietcap'],['roe','ROE 3N'],['de','Nợ vay/VCSH'],['tech','Kỹ thuật'],['wbuy','Wyckoff'],['note','Ghi chú'],['nwn','Tin 30 ngày']];
const hd=document.getElementById('hd');
hd.innerHTML=C.map(([k,l])=>`<th><button data-k="${k}">${esc(l)}</button></th>`).join('');
const IC={phap_ly:'⚠️',xau:'🔴',tot:'🟢',su_kien:'📌'};
const nsum=r=>{const c=r.nwc||{};const t=Object.keys(IC).filter(k=>c[k]).map(k=>IC[k]+c[k]).join(' ');return t?`<b class="ns">${t}</b>`:''};
for(const r of D.rows){r.nwn=(r.nwc&&r.nwc.phap_ly?100:0)+(r.nw||[]).length;r.pe_disc=r.pe&&r.pe_m?r.pe/r.pe_m:null;r.pb_disc=r.pb&&r.pb_m?r.pb/r.pb_m:null;r.pe_hist=r.pe&&r.pe5?r.pe/r.pe5:null}
let key='tech',asc=false;
const desc={tech:true,wbuy:true,roe:true,up:true,nwn:true};
function val(r,k){const v=r[k];return v==null?null:(typeof v==='boolean'?+v:v)}
function render(){
 const rows=[...D.rows].sort((a,b)=>{const x=val(a,key),y=val(b,key);if(x==null)return 1;if(y==null)return -1;const c=typeof x==='string'?x.localeCompare(y):x-y;return asc?c:-c});
 document.getElementById('tb').innerHTML=rows.map(r=>`<tr>
<td><b>${esc(r.tk)}</b><small>${esc(r.ind)}</small></td>
<td class="n">${f0(r.price)}</td><td class="n">${pct(r.ma50)}</td>
<td class="n ${r.pe&&r.pe_m&&r.pe<r.pe_m?'cheap':''}">${f1(r.pe)}</td><td class="n">${f1(r.pe_m)}</td>
<td class="n ${r.pb&&r.pb_m&&r.pb<r.pb_m?'cheap':''}">${f1(r.pb,2)}</td><td class="n">${f1(r.pb_m,2)}</td>
<td class="n ${r.pe&&r.pe5&&r.pe<r.pe5?'cheap':''}">${f1(r.pe5)}</td><td class="n ${r.pb&&r.pb5&&r.pb<r.pb5?'cheap':''}">${f1(r.pb5,2)}</td><td>${esc(r.vs)}</td>
<td class="n">${r.up==null?'–':`<b class="${r.up>0?'cheap':''}">${pct(r.up)}</b><small>${esc(r.rt)} · MT ${f0(r.tp)}<br>${esc(r.rtd)}</small>`}</td>
<td class="n">${f1(r.roe*100,0)}%</td><td class="n">${r.bank?'NH':f1(r.de,2)}</td>
<td><span class="tag ${r.tok?'y':'no'}">${r.tok?'Đạt':'Chưa đạt'} ${esc(r.tech)}/7</span></td>
<td class="wy">${r.wbuy?'<span class="tick">✅ </span>':''}${esc(r.wy)}</td>
<td class="note">${esc(r.note)}</td>
<td class="nw">${r.story?`<p class="st">${esc(r.story)}</p>`:''}${nsum(r)}${(r.nw||[]).map(i=>`<div class="ni">${(i.tags||[]).map(k=>IC[k]).join('')} <span>${esc(i.d.slice(5).split('-').reverse().join('/'))}</span> ${esc(i.title)}</div>`).join('')||'<span class="mut">Không có tin</span>'}</td></tr>`).join('');
 hd.querySelectorAll('button').forEach(b=>{if(b.dataset.k===key)b.dataset.dir=asc?'▲':'▼';else delete b.dataset.dir});
 document.querySelectorAll('.bar button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===key));
}
function sortBy(k,fromBar){if(fromBar){key=k;asc=!desc[k]}else{asc=key===k?!asc:!desc[k];key=k}render()}
hd.addEventListener('click',e=>{const b=e.target.closest('button');if(b)sortBy(b.dataset.k,false)});
document.querySelector('.bar').addEventListener('click',e=>{const b=e.target.closest('button');if(b)sortBy(b.dataset.k,true)});
render();
if(D.extra.length){document.getElementById('xs').hidden=false;document.getElementById('xb').innerHTML=D.extra.map(r=>`<tr><td><b>${esc(r.tk)}</b><small>${esc(r.ind)}</small></td><td class="n">${f0(r.price)}</td><td class="n">${f1(r.pe)} / ${f1(r.pe_m)}</td><td class="n">${f1(r.pb,2)} / ${f1(r.pb_m,2)}</td><td>✅ ${esc(r.wy)}</td></tr>`).join('')}
}
</script>
</body></html>"""


def write(path, meta, rows, extra):
    data = dict(meta, rows=rows, extra=extra)
    s = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    open(path, "w", encoding="utf-8").write(PAGE.replace("__DATA__", s))
