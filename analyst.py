"""Lấy khuyến nghị và giá mục tiêu của Vietcap cho danh sách mã (chỉ các mã trong báo cáo)."""
import json, sys, time
import requests
from concurrent.futures import ThreadPoolExecutor

B = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/company/"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0", "Referer": "https://trading.vietcap.com.vn/",
                  "Origin": "https://trading.vietcap.com.vn"})
RATING_VI = {"BUY": "Mua", "OUTPERFORM": "Khả quan", "HOLD": "Nắm giữ", "NEUTRAL": "Trung lập",
             "UNDERPERFORM": "Kém khả quan", "SELL": "Bán", "NOT RATED": None, "NOT_RATED": None,
             "O-PF": "Khả quan", "M-PF": "Trung lập", "U-PF": "Kém khả quan"}


def one(t):
    for _ in range(3):
        try:
            d = s.get(B + t, timeout=30).json().get("data") or {}
            tp, rt = d.get("targetPrice"), (d.get("rating") or "").upper()
            if not tp or rt in ("", "NOT RATED", "NOT_RATED"):
                return None
            return dict(rating=RATING_VI.get(rt, rt.title()), target=tp, asof=d.get("ratingAsOf"))
        except Exception:
            time.sleep(2)
    return None


def fetch(tickers):
    with ThreadPoolExecutor(6) as ex:
        return {t: r for t, r in zip(tickers, ex.map(one, tickers)) if r}


if __name__ == "__main__":
    print(json.dumps(fetch(sys.argv[1:]), ensure_ascii=False, indent=1))
