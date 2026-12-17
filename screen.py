"""Bộ lọc cổ phiếu VN 3 lớp: (A) cơ bản an toàn, (B) định giá dưới trung vị ngành,
(C) mô hình giá: giảm dài -> đảo chiều vượt MA50 -> tích lũy -> quay về vùng MA50.
Dùng: python3 screen.py <thư_mục_dữ_liệu>  -> ghi results.json
"""
import json, sys, datetime as dt
import numpy as np
import wyckoff

D = sys.argv[1] if len(sys.argv) > 1 else "data"
syms = {x["symbol"]: x for x in json.load(open(f"{D}/symbols.json"))}
prices = json.load(open(f"{D}/prices.json"))
ratios = json.load(open(f"{D}/ratios.json"))
VN = dt.timezone(dt.timedelta(hours=7))

ICB = {"0500": "Dầu khí", "1300": "Hóa chất", "1700": "Tài nguyên cơ bản",
       "2300": "Xây dựng & Vật liệu", "2700": "Hàng & DV công nghiệp", "3300": "Ô tô & phụ tùng",
       "3500": "Thực phẩm & đồ uống", "3700": "Hàng cá nhân & gia dụng", "4500": "Y tế",
       "5300": "Bán lẻ", "5500": "Truyền thông", "5700": "Du lịch & giải trí", "6500": "Viễn thông",
       "7500": "Điện, nước & khí đốt", "8300": "Ngân hàng", "8500": "Bảo hiểm",
       "8600": "Bất động sản", "8700": "Dịch vụ tài chính", "9500": "Công nghệ thông tin"}
EXCLUDE_ICB = {"8500", "8700"}   # bảo hiểm, chứng khoán: chỉ số nợ không so sánh được
NO_DEBT_CHECK_ICB = {"8300"}     # ngân hàng: giữ lại nhưng bỏ qua tiêu chí nợ vay/VCSH

# ---- Ngưỡng (chỉnh ở đây) ----
MIN_CAP = 1_000e9          # vốn hóa >= 1.000 tỷ
MIN_VALUE20 = 5_000        # GTGD TB 20 phiên >= 5 tỷ (đơn vị triệu đồng)
MAX_DEBT_EQ = 0.5          # nợ vay / VCSH
MIN_ROE_AVG = 0.15         # ROE TB 3 năm
MIN_ROE_NOW = 0.10         # ROE TTM hiện tại
MIN_DROP = 0.25            # đã giảm >= 25% từ đỉnh trước khi tạo đáy
PULLBACK_BAND = (-0.03, 0.05)  # giá so với MA50


def sma(a, n):
    out = np.full(len(a), np.nan)
    if len(a) >= n:
        c = np.cumsum(np.insert(a, 0, 0.0)); out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def date_of(ts):
    return dt.datetime.fromtimestamp(int(ts), VN).date()


def technical(p, board):
    c, h, l, v = (np.array(p[k], float) for k in ("c", "h", "l", "v"))
    n = len(c)
    if n < 200: return None
    # Bỏ qua mã có bước nhảy giá vượt biên độ sàn (dữ liệu có thể chưa điều chỉnh chia tách/thưởng)
    lim = {"HSX": 0.075, "HNX": 0.105, "UPCOM": 0.16}.get(board, 0.16)
    if np.any(np.abs(c[1:] / c[:-1] - 1) > lim + 0.02): return None
    ma10, ma50, vma20 = sma(c, 10), sma(c, 50), sma(v, 20)
    value20 = float(np.mean(c[-20:] * v[-20:]) / 1e6)  # triệu đồng
    i_now = n - 1
    # Đáy của chu kỳ giảm: thấp nhất trong 150 phiên gần nhất, cách hiện tại 15..150 phiên
    w0 = max(0, n - 150)
    ib = w0 + int(np.argmin(l[w0:]))
    since_bottom = i_now - ib
    bottom = l[ib]
    pk0 = max(0, ib - 250)
    if ib - pk0 < 40: return None
    ip = pk0 + int(np.argmax(h[pk0:ib]))
    peak = h[ip]
    drop = 1 - bottom / peak
    ma50_falling = (ib >= 110 and not np.isnan(ma50[ib - 60]) and ma50[ib] < ma50[ib - 60] * 0.97)
    # Đảo chiều sau đáy: phiên đóng cửa vượt MA50 với khối lượng >= 1.5x TB20, và MA10 cắt lên MA50
    post = range(ib + 1, n)
    breakout = [i for i in post if c[i] > ma50[i] and v[i] >= 1.5 * vma20[i - 1] and c[i - 1] <= ma50[i - 1] * 1.02]
    cross = [i for i in post if ma10[i] > ma50[i] and ma10[i - 1] <= ma50[i - 1]]
    rally_high = float(np.max(h[ib:])) if since_bottom > 0 else bottom
    irh = ib + int(np.argmax(h[ib:]))
    rally = rally_high / bottom - 1
    now = c[-1]
    dist_ma50 = now / ma50[-1] - 1
    off_high = 1 - now / rally_high
    # Cạn cung: KL TB 10 phiên gần nhất < KL TB nhịp tăng (đáy -> đỉnh hồi)
    up_vol = float(np.mean(v[ib:irh + 1])) if irh > ib else np.nan
    dry = float(np.mean(v[-10:]) / up_vol) if up_vol and up_vol > 0 else np.nan
    ma50_slope = ma50[-1] / ma50[-11] - 1
    # Tích lũy trên MA50: số phiên đóng cửa trên MA50 kể từ cú vượt đầu tiên
    above = (np.mean(c[breakout[0]:] > ma50[breakout[0]:]) if breakout else 0.0)
    checks = {
        "giam_dai": bool(drop >= MIN_DROP and ma50_falling),
        "day_hop_le": bool(15 <= since_bottom <= 150),
        "dao_chieu": bool(breakout and cross and rally >= 0.15),
        "tich_luy_tren_MA50": bool(above >= 0.6),
        "ve_vung_mua": bool(PULLBACK_BAND[0] <= dist_ma50 <= PULLBACK_BAND[1] and off_high >= 0.05),
        "giu_day": bool(now > bottom * 1.08 and ma50_slope > -0.01),
        "can_cung": bool(dry == dry and dry < 0.9),
    }
    return dict(close=float(now), value20=value20, ma10=float(ma10[-1]), ma50=float(ma50[-1]),
                bottom=float(bottom), bottom_date=str(date_of(p["t"][ib])), peak=float(peak),
                peak_date=str(date_of(p["t"][ip])), drop=float(drop), rally=float(rally),
                rally_high=float(rally_high), dist_ma50=float(dist_ma50), off_high=float(off_high),
                dry=dry, ma50_slope=float(ma50_slope), above_ma50=float(above),
                breakout_date=str(date_of(p["t"][breakout[0]])) if breakout else None,
                last_date=str(date_of(p["t"][-1])), checks=checks,
                tech_pass=all(checks.values()))


def q_end(y, q):
    m = q * 3
    return dt.date(int(y), m, 30 if m in (6, 9) else 31)


def close_on(p, d):
    ds = [date_of(t) for t in p["t"]]
    idx = [i for i, x in enumerate(ds) if x <= d]
    return p["c"][idx[-1]] if idx else None


def fundamentals(t, p, rows):
    rows = [r for r in rows if r.get("year") and r.get("quarter")]
    if not rows: return None
    rows.sort(key=lambda r: (int(r["year"]), int(r["quarter"])))
    last = rows[-1]
    if (int(last["year"]), int(last["quarter"])) < (2026, 2): return None  # số liệu quá cũ
    # Bản ghi mới nhất của Vietcap đã tính vốn hóa, P/E, P/B theo giá hiện tại (lợi nhuận 4 quý gần nhất)
    cap = last.get("marketCap")
    if not cap: return None
    pe = last.get("pe") if (last.get("pe") or 0) > 0 else None
    pb = last.get("pb") if (last.get("pb") or 0) > 0 else None
    q4 = [r for r in rows if int(r["quarter"]) == 4][-5:]
    roe_hist = [r.get("roe") or 0 for r in rows[-12:]]
    pcf_q4 = [r.get("priceToCashFlow") or 0 for r in q4[-3:]]
    # Mức định giá quen thuộc của chính mã: trung vị P/E, P/B 20 quý trước (5 năm), bỏ quý hiện tại
    hist = rows[-21:-1]
    pes5 = [r["pe"] for r in hist if r.get("pe") and 0 < r["pe"] < 100]
    pbs5 = [r["pb"] for r in hist if r.get("pb") and 0 < r["pb"] < 20]
    return dict(cap=cap, pe=pe, pb=pb,
                pe_5y=float(np.median(pes5)) if len(pes5) >= 8 else None,
                pb_5y=float(np.median(pbs5)) if len(pbs5) >= 8 else None, roe=last.get("roe") or 0,
                roe_avg3=float(np.mean(roe_hist)) if roe_hist else 0,
                debt_eq=last.get("debtPerEquity") or 0, liab_eq=last.get("debtToEquity") or 0,
                profit_years=sum(1 for r in q4 if (r.get("roe") or 0) > 0), years=len(q4),
                ocf_pos=sum(1 for x in pcf_q4 if x > 0), ocf_n=len(pcf_q4),
                div_yield=last.get("dividendYield") or 0,
                period=f"Q{last['quarter']}/{last['year']}")


res = {}
for t, p in prices.items():
    info = syms.get(t, {})
    icb = info.get("icbCode2")
    if not p.get("c") or len(p["c"]) < 200: continue
    f = fundamentals(t, p, ratios.get(t, []))
    tech = technical(p, info.get("board"))
    if tech: tech["wyckoff"] = wyckoff.detect(p)
    if not f or not tech: continue
    res[t] = dict(ticker=t, board=info.get("board"), icb=icb, nganh=ICB.get(icb, icb),
                  ten=info.get("organShortName") or info.get("organName"), **f, tech=tech)

# Trung vị P/E, P/B theo ngành (các mã vốn hóa >= 500 tỷ, P/E dương, loại ngoại lệ > 100)
med = {}
for icb in set(r["icb"] for r in res.values()):
    g = [r for r in res.values() if r["icb"] == icb and r["cap"] >= 500e9]
    pes = [r["pe"] for r in g if r["pe"] and 0 < r["pe"] < 100]
    pbs = [r["pb"] for r in g if r["pb"] and 0 < r["pb"] < 20]
    pbroe = [r["pb"] / r["roe"] for r in g if r["pb"] and 0 < r["pb"] < 20 and r["roe"] > 0.02]
    med[icb] = (float(np.median(pes)) if len(pes) >= 3 else None,
                float(np.median(pbs)) if len(pbs) >= 3 else None, len(g),
                float(np.median(pbroe)) if len(pbroe) >= 3 else None)

out = []
for r in res.values():
    pe_m, pb_m, _, pbroe_m = med.get(r["icb"], (None, None, 0, None))
    r["pe_nganh"], r["pb_nganh"], r["pbroe_nganh"] = pe_m, pb_m, pbroe_m
    r["pbroe"] = r["pb"] / r["roe"] if r["pb"] and r["roe"] > 0 else None
    A = {
        "khong_phai_tai_chinh": r["icb"] not in EXCLUDE_ICB,
        "von_hoa": r["cap"] >= MIN_CAP,
        "thanh_khoan": r["tech"]["value20"] >= MIN_VALUE20,
        "it_no_vay": r["icb"] in NO_DEBT_CHECK_ICB or r["debt_eq"] < MAX_DEBT_EQ,
        "roe_3nam": r["roe_avg3"] >= MIN_ROE_AVG and r["roe"] >= MIN_ROE_NOW,
        "lai_lien_tuc": r["years"] >= 3 and r["profit_years"] == r["years"],
        "dong_tien_kd": r["ocf_n"] >= 2 and r["ocf_pos"] >= 2,
    }
    B = {
        "pe_duoi_nganh": bool(r["pe"] and pe_m and r["pe"] < pe_m),
        # P/B thấp hơn ngành, HOẶC P/B đã điều chỉnh theo ROE (P/B ÷ ROE) thấp hơn ngành:
        # doanh nghiệp ROE cao xứng đáng P/B cao hơn mặt bằng ngành
        "pb_duoi_nganh": bool((r["pb"] and pb_m and r["pb"] < pb_m)
                              or (r["pbroe"] and pbroe_m and r["pbroe"] < pbroe_m)),
    }
    # Hoặc rẻ hơn chính mình: P/E và P/B đều thấp hơn trung vị 5 năm của mã đó
    B["re_hon_lich_su"] = bool(r["pe"] and r["pe_5y"] and r["pb"] and r["pb_5y"]
                               and r["pe"] < r["pe_5y"] and r["pb"] < r["pb_5y"])
    nganh_ok = B["pe_duoi_nganh"] and B["pb_duoi_nganh"]
    r["re_so_voi"] = ("Ngành + lịch sử 5N" if nganh_ok and B["re_hon_lich_su"] else
                      "Ngành" if nganh_ok else "Lịch sử 5N" if B["re_hon_lich_su"] else "")
    r["A"], r["B"] = A, B
    r["A_pass"], r["B_pass"] = all(A.values()), bool(nganh_ok or B["re_hon_lich_su"])
    tc = r["tech"]["checks"]
    r["tech_score"] = sum(tc.values())
    # Điểm xếp hạng: ưu tiên gần MA50, cạn cung, ROE cao, chiết khấu định giá
    if r["A_pass"] and r["B_pass"]:
        t = r["tech"]
        disc = ((1 - r["pe"] / pe_m) if pe_m else 0) + (1 - r["pbroe"] / pbroe_m if r["pbroe"] and pbroe_m else 0)
        r["score"] = round(r["tech_score"] * 10 + 20 * min(r["roe_avg3"], 0.4)
                           + 10 * disc - 50 * abs(t["dist_ma50"] - 0.01)
                           + (5 * (1 - t["dry"]) if t["dry"] == t["dry"] else 0), 1)
        # Vùng mua tham khảo: quanh MA50 (-2% .. +3%); cắt lỗ: dưới đáy nhịp chỉnh gần nhất / MA50 -7%
        t["buy_lo"], t["buy_hi"] = t["ma50"] * 0.98, t["ma50"] * 1.03
        t["stop"] = max(t["bottom"] * 1.0, t["ma50"] * 0.93)
    out.append(r)

final = sorted([r for r in out if r["A_pass"] and r["B_pass"] and r["tech"]["tech_pass"]],
               key=lambda r: -r["score"])
wyk = sorted([r for r in out if r["A_pass"] and not r["B_pass"] and (r["tech"].get("wyckoff") or {}).get("buy")],
             key=lambda r: r["ticker"])
watch = sorted([r for r in out if r["A_pass"] and r["B_pass"] and not r["tech"]["tech_pass"]
                and r["tech_score"] >= 5], key=lambda r: -r["score"])
json.dump(dict(generated=dt.datetime.now(VN).isoformat(timespec="minutes"),
               last_date=max(r["tech"]["last_date"] for r in out),
               counts=dict(all=len(out), A=sum(r["A_pass"] for r in out),
                           AB=sum(r["A_pass"] and r["B_pass"] for r in out),
                           final=len(final), watch=len(watch)),
               medians={k: list(v) for k, v in med.items()}, final=final, watch=watch,
               ab=[r for r in out if r["A_pass"] and r["B_pass"]], wyk_a=wyk),
          open(f"{D}/results.json", "w"), ensure_ascii=False, default=float)
print(json.dumps(dict(all=len(out), A=sum(r["A_pass"] for r in out),
                      AB=sum(r["A_pass"] and r["B_pass"] for r in out),
                      tech=sum(r["tech"]["tech_pass"] for r in out), final=len(final), watch=len(watch))))
for r in final: print("FINAL", r["ticker"], r["nganh"], r["score"])
for r in watch: print("WATCH", r["ticker"], r["nganh"], r["score"], [k for k, v in r["tech"]["checks"].items() if not v])
