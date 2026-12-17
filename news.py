"""Tin tức 30 ngày và giao dịch nội bộ 60 ngày theo mã (Vietcap IQ), gắn nhãn bằng từ khóa.
Nhãn: tot (tích cực), xau (tiêu cực), phap_ly (pháp lý), su_kien (sự kiện có thể thành câu chuyện).
Gắn nhãn theo từ khóa chỉ để biết mã nào cần đọc kỹ, không dùng để kết luận.
"""
import datetime as dt, re, time
import requests
from concurrent.futures import ThreadPoolExecutor

B = "https://iq.vietcap.com.vn/api/iq-insight-service/v1/"
s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0", "Referer": "https://trading.vietcap.com.vn/",
                  "Origin": "https://trading.vietcap.com.vn"})
VN = dt.timezone(dt.timedelta(hours=7))

KW = {
    "phap_ly": ["xử phạt", "phạt", "khởi tố", "bắt giam", "bị bắt", "điều tra", "truy thu", "vi phạm",
                "cảnh báo", "kiểm soát", "hạn chế giao dịch", "đình chỉ", "ngoại trừ", "hủy niêm yết",
                "huỷ niêm yết", "tạm ngừng giao dịch", "cưỡng chế", "kiện", "thanh tra",
                "nộp bổ sung thuế", "bổ sung thuế"],
    "xau": ["lỗ", "giảm", "sụt", "đăng ký bán", "đăng kí bán", "bán ra", "từ nhiệm", "miễn nhiệm",
            "chậm", "nợ xấu tăng", "đi lùi", "lao dốc"],
    "tot": ["lãi kỷ lục", "kỷ lục", "tăng trưởng", "tăng mạnh", "vượt kế hoạch", "hoàn thành", "đăng ký mua",
            "đăng kí mua", "mua vào", "trúng thầu", "ký hợp đồng", "khởi công", "mở rộng",
            "nâng hạng", "lãi tăng", "lợi nhuận tăng"],
    "su_kien": ["cổ tức", "thưởng", "phát hành", "esop", "đại hội", "đhđcđ", "thoái vốn", "sáp nhập",
                "m&a", "chuyển sàn", "niêm yết", "chào bán", "mua lại", "cổ phiếu quỹ", "chiến lược",
                "tăng vốn", "dự án", "nhà máy", "phân phối lợi nhuận", "chấm dứt hoạt động"],
}
ICON = {"phap_ly": "⚠️", "xau": "🔴", "tot": "🟢", "su_kien": "📌"}
# Tiêu đề thủ tục, không mang thông tin: bỏ qua
SKIP = re.compile(r"giải trình|đính chính|thay đổi nhân sự kế toán|báo cáo tình hình quản trị|"
                  r"cbtt|công bố thông tin về việc|thông báo ngày đăng ký cuối cùng lấy ý kiến", re.I)


def tag(title):
    t = title.lower()
    tags = [k for k, words in KW.items() if any(w in t for w in words)]
    # "giảm" trong "giảm nợ", "giảm lỗ" là tích cực -> bỏ nhãn xấu
    if "phap_ly" in tags and re.search(r"ra khỏi diện|thoát khỏi diện|hủy bỏ cảnh báo|huỷ bỏ cảnh báo", t):
        tags.remove("phap_ly"); tags.append("tot")
    if "tot" in tags and "kiểm toán" in t:
        tags.remove("tot")
    if "xau" in tags and re.search(r"giảm (lỗ|nợ|chi phí)", t):
        tags.remove("xau")
    return tags


def one(t):
    today = dt.datetime.now(VN).date()
    f30 = (today - dt.timedelta(days=30)).strftime("%Y%m%d")
    f60 = today - dt.timedelta(days=60)
    items = []
    for _ in range(2):
        try:
            r = s.get(B + "news", timeout=30, params=dict(
                ticker=t, fromDate=f30, toDate=today.strftime("%Y%m%d"), page=0, size=15, languageId=1)).json()
            for n in (r.get("data") or {}).get("content") or []:
                ti = (n.get("newsTitle") or "").strip()
                if ti and not SKIP.search(ti):
                    items.append(dict(d=(n.get("publicDate") or "")[:10], title=ti))
            break
        except Exception:
            time.sleep(2)
    try:
        r = s.get(B + f"company/{t}/insider-transaction", timeout=30, params=dict(page=0, size=10)).json()
        for e in (r.get("data") or {}).get("content") or []:
            d = (e.get("publicDate") or "")[:10]
            if d and dt.date.fromisoformat(d) >= f60:
                items.append(dict(d=d, title="Nội bộ: " + (e.get("eventTitleVi") or "").strip()))
    except Exception:
        pass
    seen, out = set(), []
    for it in sorted(items, key=lambda x: x["d"], reverse=True):
        k = it["title"].lower()
        if k in seen: continue
        seen.add(k)
        it["tags"] = tag(it["title"])
        out.append(it)
    cnt = {k: sum(1 for i in out if k in i["tags"]) for k in KW}
    return dict(items=out[:12], counts=cnt)


def fetch(tickers):
    with ThreadPoolExecutor(6) as ex:
        return dict(zip(tickers, ex.map(one, tickers)))


def summary(n):
    """Chuỗi ngắn: '⚠️1 🟢2 📌1' (bỏ nhãn bằng 0)."""
    if not n: return ""
    return " ".join(f"{ICON[k]}{v}" for k, v in n["counts"].items() if v)


if __name__ == "__main__":
    import json, sys
    print(json.dumps(fetch(sys.argv[1:]), ensure_ascii=False, indent=1))
