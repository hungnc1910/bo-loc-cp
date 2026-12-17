"""Tải giá lịch sử theo ngày cho toàn bộ cổ phiếu HOSE/HNX/UPCoM từ Vietcap."""
import json, time, sys, os
import requests

BASE = "https://trading.vietcap.com.vn"
HDR = {"User-Agent": "Mozilla/5.0", "Referer": BASE + "/", "Origin": BASE,
       "Content-Type": "application/json"}
OUT = sys.argv[1] if len(sys.argv) > 1 else "data"
os.makedirs(OUT, exist_ok=True)

s = requests.Session(); s.headers.update(HDR)
syms = s.get(BASE + "/api/price/symbols/getAll", timeout=60).json()
json.dump(syms, open(f"{OUT}/symbols.json", "w"), ensure_ascii=False)
tickers = [x["symbol"] for x in syms
           if x.get("type") == "STOCK" and x.get("board") in ("HSX", "HNX", "UPCOM")]
print("tickers:", len(tickers))

from concurrent.futures import ThreadPoolExecutor
prices = {}
to = int(time.time())

def one(t):
    # API chỉ trả dữ liệu khi gửi 1 mã mỗi lần
    for attempt in range(3):
        try:
            r = s.post(BASE + "/api/chart/OHLCChart/gap-chart", timeout=30,
                       json={"timeFrame": "ONE_DAY", "symbols": [t], "to": to, "countBack": 320})
            rows = r.json()
            return {k: rows[0][k] for k in ("o", "h", "l", "c", "v", "t")} if rows else None
        except Exception:
            time.sleep(2)
    return None

with ThreadPoolExecutor(8) as ex:
    for t, res in zip(tickers, ex.map(one, tickers)):
        if res: prices[t] = res
json.dump(prices, open(f"{OUT}/prices.json", "w"))
print("got prices:", len(prices))
