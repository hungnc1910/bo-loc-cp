"""Chạy toàn bộ: tải dữ liệu -> lọc -> tin tức -> in tóm tắt ngắn + tạo trang report.html.
Dùng: python3 run.py [thư_mục_dữ_liệu]
      python3 run.py [thư_mục_dữ_liệu] --render-only   # chỉ dựng lại report.html (dùng dữ liệu đã lưu
                                                         # và data/stories.json do Claude viết), không tải lại
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wyckoff, report, analyst, news

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
RENDER_ONLY = "--render-only" in sys.argv
D = ARGS[0] if ARGS else os.path.join(HERE, "data")
os.makedirs(D, exist_ok=True)
J = lambda f: os.path.join(D, f)
if not RENDER_ONLY:
    for step in ("fetch_prices.py", "fetch_ratios.py", "screen.py"):
        subprocess.run([sys.executable, os.path.join(HERE, step), D], check=True,
                       stdout=subprocess.DEVNULL)

R = json.load(open(J("results.json")))
TICKERS = sorted({r["ticker"] for r in R["ab"] + R.get("wyk_a", [])})
if RENDER_ONLY:
    AN = json.load(open(J("analyst.json"))) if os.path.exists(J("analyst.json")) else {}
    NW = json.load(open(J("news.json"))) if os.path.exists(J("news.json")) else {}
else:
    try: AN = analyst.fetch(TICKERS)
    except Exception: AN = {}
    try: NW = news.fetch(TICKERS)
    except Exception: NW = {}
    json.dump(AN, open(J("analyst.json"), "w"), ensure_ascii=False)
    json.dump(NW, open(J("news.json"), "w"), ensure_ascii=False)
    if os.path.exists(J("stories.json")): os.remove(J("stories.json"))
ST = json.load(open(J("stories.json"))) if os.path.exists(J("stories.json")) else {}


def upside(r):
    a = AN.get(r["ticker"])
    return a["target"] / r["tech"]["close"] - 1 if a else None
NAME = {"giam_dai": "giảm dài", "day_hop_le": "đáy hợp lệ", "dao_chieu": "đảo chiều",
        "tich_luy_tren_MA50": "tích lũy trên MA50", "ve_vung_mua": "về vùng mua",
        "giu_day": "giữ đáy", "can_cung": "cạn cung"}


def note(r):
    """Ghi chú ngắn lý do kỹ thuật chưa đạt (tối đa 2 ý quan trọng nhất)."""
    t, ck = r["tech"], r["tech"]["checks"]
    out = []
    # Thứ tự ưu tiên: lý do quan trọng nhất đứng trước
    if not ck["dao_chieu"]: out.append("chưa đảo chiều vượt MA50")
    if not ck["ve_vung_mua"]:
        d = t["dist_ma50"]
        out.append(f"cao hơn MA50 {d:.1%}, chờ chỉnh" if d > 0.05 else
                   f"dưới MA50 {abs(d):.1%}" if d < -0.03 else "đang sát đỉnh hồi")
    if not ck["tich_luy_tren_MA50"]:
        out.append(f"tích lũy chưa vững ({t['above_ma50']:.0%} phiên trên MA50)")
    if not ck["giu_day"]:
        out.append("MA50 còn dốc xuống" if t["ma50_slope"] <= -0.01 else "giá còn sát đáy")
    if not ck["day_hop_le"]: out.append("đáy mới hình thành, chưa xác nhận")
    if not ck["giam_dai"]:
        out.append(f"mới giảm {t['drop']:.0%} từ đỉnh" if t["drop"] < 0.25 else "nhịp giảm trước đáy chưa rõ")
    if not ck["can_cung"]: out.append(f"KL chưa cạn ({t['dry']:.1f}x nhịp tăng)")
    return "; ".join(out[:2])


def line(r):
    t = r["tech"]
    ok = t["tech_pass"]
    s = (f"{r['ticker']} ({r['nganh']}) {t['close']:,.0f} | MA50 {t['dist_ma50']:+.1%}"
         f" | P/E {r['pe']:.1f} (ngành {r['pe_nganh'] or 0:.1f}, 5N {r['pe_5y'] or 0:.1f})"
         f" | P/B {r['pb']:.2f} (ngành {r['pb_nganh'] or 0:.2f}, 5N {r['pb_5y'] or 0:.2f})"
         f" | Rẻ so với: {r['re_so_voi']} | ROE {r['roe_avg3']:.0%}"
         f" | Kỹ thuật: {'ĐẠT' if ok else 'Chưa đạt'} ({r['tech_score']}/7)")
    if ok:
        s += f" -> vùng mua {t['buy_lo']:,.0f}-{t['buy_hi']:,.0f}, cắt lỗ {t['stop']:,.0f}"
    else:
        s += " - " + note(r)
    a = AN.get(r["ticker"])
    if a:
        s += f" | Vietcap: {a['rating']}, mục tiêu {a['target']:,.0f} ({upside(r):+.0%}, {a['asof']})"
    ns = news.summary(NW.get(r["ticker"]))
    if ns: s += f" | Tin 30N: {ns}"
    w = t.get("wyckoff")
    s += f" | Wyckoff: {'✅ ' if w and w['buy'] else ''}{wyckoff.label(w)}"
    return s


c = R["counts"]
ab = sorted(R["ab"], key=lambda r: (-r["tech"]["tech_pass"], -r["tech_score"], -r.get("score", 0)))
if RENDER_ONLY:
    print = lambda *a, **k: None
print(f"BỘ LỌC CỔ PHIẾU VN - dữ liệu phiên {R['last_date']}")
print(f"Quét {c['all']} mã | đạt cơ bản + định giá: {c['AB']} | ĐẠT CẢ KỸ THUẬT: {c['final']}")
print("\nCÁC MÃ ĐẠT CƠ BẢN + ĐỊNH GIÁ (chờ kỹ thuật):")
print("\n".join("- " + line(r) for r in ab) or "- Không có")
if R.get("wyk_a"):
    print("\nĐẠT CƠ BẢN, CHƯA ĐẠT ĐỊNH GIÁ NHƯNG CÓ ✅ WYCKOFF:")
    for r in R["wyk_a"]:
        print(f"- {r['ticker']} ({r['nganh']}) {r['tech']['close']:,.0f} | P/E {r['pe'] or 0:.1f}/{r['pe_nganh'] or 0:.1f} | {wyckoff.label(r['tech']['wyckoff'])}")
legal = [(r["ticker"], i) for r in R["ab"] + R.get("wyk_a", [])
         for i in (NW.get(r["ticker"]) or {}).get("items", []) if "phap_ly" in i["tags"]]
if legal:
    print("\n⚠️ TIN PHÁP LÝ CẦN ĐỌC:")
    for tk, i in legal: print(f"- {tk} ({i['d']}): {i['title']}")
# Mã nổi bật để Claude viết "câu chuyện" (tầng 2): ✅ Wyckoff, đạt kỹ thuật, hoặc >= 6/7
hl = [r for r in R["ab"] + R.get("wyk_a", [])
      if r["tech"]["tech_pass"] or (r["tech"].get("wyckoff") or {}).get("buy") or r["tech_score"] >= 6]
hl = sorted(hl, key=lambda r: (-r["tech"]["tech_pass"], -r["tech_score"]))[:3]
json.dump({r["ticker"]: [f"{i['d']} {i['title']}" for i in (NW.get(r["ticker"]) or {}).get("items", [])[:10]]
           for r in hl}, open(J("highlights.json"), "w"), ensure_ascii=False, indent=1)
print("\n✅ Wyckoff = gợi ý cân nhắc mua (Spring hoặc LPS gần đây), cần xem lại biểu đồ trước khi quyết định.")
def row(r):
    t, w = r["tech"], r["tech"].get("wyckoff")
    return dict(tk=r["ticker"], ind=r["nganh"], price=t["close"], ma50=t["dist_ma50"], pe=r["pe"],
                pe_m=r["pe_nganh"], pb=r["pb"], pb_m=r["pb_nganh"],
                pe5=r.get("pe_5y"), pb5=r.get("pb_5y"), vs=r.get("re_so_voi", ""),
                rt=(AN.get(r["ticker"]) or {}).get("rating"), tp=(AN.get(r["ticker"]) or {}).get("target"),
                rtd=(AN.get(r["ticker"]) or {}).get("asof"), up=upside(r), roe=r["roe_avg3"], de=r["debt_eq"],
                bank=r["icb"] == "8300", tech=r["tech_score"], tok=t["tech_pass"],
                wbuy=bool(w and w["buy"]), wy=wyckoff.label(w),
                nw=(NW.get(r["ticker"]) or {}).get("items", [])[:4], nwc=(NW.get(r["ticker"]) or {}).get("counts", {}),
                story=ST.get(r["ticker"]),
                note=(f"Vùng mua {t['buy_lo']:,.0f}-{t['buy_hi']:,.0f}, cắt lỗ {t['stop']:,.0f}"
                      if t["tech_pass"] else note(r)))


report.write(os.path.join(D, "report.html"),
             dict(date=R["last_date"], all=c["all"], AB=c["AB"], final=c["final"]),
             [row(r) for r in ab], [row(r) for r in R.get("wyk_a", [])])
print("\nTín hiệu sàng lọc, không phải khuyến nghị đầu tư.")
