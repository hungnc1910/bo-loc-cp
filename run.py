"""Chạy toàn bộ: tải dữ liệu -> lọc -> in tóm tắt ngắn (để gửi thông báo).
Dùng: python3 run.py [thư_mục_dữ_liệu]
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "data")
os.makedirs(D, exist_ok=True)
for step in ("fetch_prices.py", "fetch_ratios.py", "screen.py"):
    subprocess.run([sys.executable, os.path.join(HERE, step), D], check=True,
                   stdout=subprocess.DEVNULL)

R = json.load(open(os.path.join(D, "results.json")))
NAME = {"giam_dai": "giảm dài", "day_hop_le": "đáy hợp lệ", "dao_chieu": "đảo chiều",
        "tich_luy_tren_MA50": "tích lũy trên MA50", "ve_vung_mua": "về vùng mua",
        "giu_day": "giữ đáy", "can_cung": "cạn cung"}


def line(r):
    t = r["tech"]
    s = (f"{r['ticker']} ({r['nganh']}) giá {t['close']:,.0f} | MA50 {t['ma50']:,.0f} ({t['dist_ma50']:+.1%})"
         f" | P/E {r['pe']:.1f} vs ngành {r['pe_nganh']:.1f} | ROE TB3N {r['roe_avg3']:.0%}"
         f" | nợ vay/VCSH {r['debt_eq']:.2f}")
    if t.get("buy_lo"):
        s += f" | vùng mua {t['buy_lo']:,.0f}-{t['buy_hi']:,.0f}, cắt lỗ {t['stop']:,.0f}"
    miss = [NAME[k] for k, v in t["checks"].items() if not v]
    if miss: s += " | còn thiếu: " + ", ".join(miss)
    return s


c = R["counts"]
print(f"BỘ LỌC CỔ PHIẾU VN - dữ liệu phiên {R['last_date']}")
print(f"Quét {c['all']} mã | đạt cơ bản: {c['A']} | + định giá: {c['AB']} | ĐẠT ĐỦ 3 LỚP: {c['final']}")
print("\nĐẠT ĐỦ 3 LỚP (tín hiệu mua):")
print("\n".join("- " + line(r) for r in R["final"]) or "- Không có mã nào hôm nay")
print("\nTHEO DÕI (đạt cơ bản + định giá, mô hình giá đạt >= 5/7):")
print("\n".join("- " + line(r) for r in R["watch"]) or "- Không có")
print("\nTín hiệu sàng lọc, không phải khuyến nghị đầu tư.")
