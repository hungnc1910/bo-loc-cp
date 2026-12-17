"""Tải chỉ số tài chính TTM theo quý (P/E, P/B, ROE, nợ vay/VCSH...) từ Vietcap IQ."""
import json, sys, time, os
import requests
from concurrent.futures import ThreadPoolExecutor

OUT = sys.argv[1] if len(sys.argv) > 1 else "data"
B = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0", "Referer": "https://trading.vietcap.com.vn/",
                  "Origin": "https://trading.vietcap.com.vn"})
KEEP = ("year", "quarter", "marketCap", "pe", "pb", "roe", "roa", "debtPerEquity",
        "debtToEquity", "priceToCashFlow", "currentRatio", "dividendYield", "afterTaxProfitMargin")

syms = json.load(open(f"{OUT}/symbols.json"))
tickers = [x["symbol"] for x in syms
           if x.get("type") == "STOCK" and x.get("board") in ("HSX", "HNX", "UPCOM")]

def one(t):
    for _ in range(3):
        try:
            d = s.get(B + t + "/statistics-financial", timeout=30).json().get("data") or []
            return [{k: r.get(k) for k in KEEP} for r in d]
        except Exception:
            time.sleep(2)
    return None

ratios = {}
with ThreadPoolExecutor(8) as ex:
    for t, res in zip(tickers, ex.map(one, tickers)):
        if res: ratios[t] = res
json.dump(ratios, open(f"{OUT}/ratios.json", "w"))
print("ratios:", len(ratios))
