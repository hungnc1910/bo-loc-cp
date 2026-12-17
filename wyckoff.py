"""Dò gần đúng các sự kiện tích lũy Wyckoff trên dữ liệu ngày (OHLCV).

Sự kiện: SC (cao trào bán), AR (hồi tự động), ST (kiểm định), Spring (rũ bỏ),
SOS (dấu hiệu mạnh), LPS (điểm hỗ trợ cuối), UTAD/SOW (cảnh báo phân phối), hấp thụ.
Giai đoạn: A, B, C, D, E theo Wyckoff. Đây là quy tắc gần đúng, chỉ để gợi ý xem biểu đồ.
"""
import numpy as np

PHASE_NAME = {"down": "Đang giảm", "A": "Giai đoạn A (dừng giảm)", "B": "Giai đoạn B (đi ngang)",
              "C": "Giai đoạn C (rũ bỏ)", "D": "Giai đoạn D (bứt lên)", "E": "Giai đoạn E (tăng giá)",
              "dist": "Cảnh báo phân phối", "old": "Đã qua nền cũ, chưa có nền mới", "none": "Chưa rõ nền"}


def _sma(a, n):
    out = np.full(len(a), np.nan)
    if len(a) >= n:
        c = np.cumsum(np.insert(a, 0, 0.0)); out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def detect(p):
    o, h, l, c, v = (np.array(p[k], float) for k in ("o", "h", "l", "c", "v"))
    n = len(c)
    if n < 150: return None
    rng = h - l
    arng, vma, ma50 = _sma(rng, 20), _sma(v, 20), _sma(c, 50)
    last = n - 1

    # 1) Ứng viên SC: phiên lập đáy mới 20 phiên sau nhịp giảm >= 18%, khối lượng >= 1.8x TB20
    cands = []
    for i in range(max(121, n - 220), n - 8):
        if (l[i] <= l[i - 20:i].min() and l[i] <= 0.82 * h[i - 120:i].max()
                and v[i] >= 1.8 * vma[i - 1] and rng[i] >= 1.2 * arng[i - 1]):
            cands.append(i)

    # Không có phiên cao trào rõ: dùng đáy thấp nhất 200 phiên (cách hiện tại >= 10 phiên) làm SC gần đúng
    w0 = max(121, n - 200)
    ilow = w0 + int(np.argmin(l[w0:n - 10]))
    if l[ilow] <= 0.80 * h[max(0, ilow - 120):ilow].max() and ilow not in cands:
        cands.append(ilow); cands.sort()

    tr = None
    for isc in reversed(cands):          # nền gần nhất còn hiệu lực
        sup = l[isc]
        if np.min(c[isc + 1:]) < sup * 0.93:   # đã gãy nền quá sâu -> nền này hết hiệu lực
            continue
        iar = isc + 1 + int(np.argmax(h[isc + 1:min(n, isc + 16)]))
        res = h[iar]
        if not (1.08 <= res / sup <= 1.45):
            continue
        tr = (isc, iar, sup, res)
        break

    ev = []  # (index, mã sự kiện, mô tả)
    if tr is None:
        down = c[-1] < ma50[-1] and ma50[-1] < ma50[-11]
        phase = "down" if down else "none"
        return _pack(phase, ev, n, p, None, False, c, ma50)

    isc, iar, sup, res = tr
    vsc = v[max(0, isc - 2):isc + 3].max()
    ev += [(isc, "SC", "cao trào bán"), (iar, "AR", "hồi tự động")]

    # 2) ST, Spring, SOS, LPS, cảnh báo
    st = spring = sos = lps = warn = None
    for j in range(iar + 1, n):
        if sos is None and abs(l[j] / sup - 1) <= 0.04 and v[j] < 0.7 * vsc and l[j] <= l[j - 3:j].min():
            st = j
        if sos is None and sup * 0.93 <= l[j] < sup * 0.99 and np.max(c[j:min(n, j + 4)]) >= sup:
            spring = j
        if (c[j] > res * 0.99 and c[j] >= c[j - 1] * 1.025 and v[j] >= 1.3 * vma[j - 1]):
            if sos is None:          # chỉ tính cú bứt lên đầu tiên khỏi nền
                sos = j
        if sos is not None and j > sos:
            # Phân phối: vượt đỉnh rồi rơi lại, hoặc phiên giảm mạnh khối lượng lớn
            if c[j] < sup or (c[j] <= c[j - 1] * 0.95 and v[j] >= 2 * vma[j - 1] and c[j] < res):
                warn = j
    for x, code, txt in ((st, "ST", "kiểm định đáy"), (spring, "Spring", "rũ bỏ thủng nền"),
                         (sos, "SOS", "bứt lên khối lượng lớn")):
        if x is not None: ev.append((x, code, txt))

    # LPS: sau SOS, giá chỉnh về quanh cạnh trên nền cũ hoặc MA50, khối lượng chỉnh thấp hơn nhịp bứt
    fresh = sos is not None and last - sos <= 60 and h[sos:].max() <= res * 1.25
    if fresh and sos < last:
        ipk = sos + int(np.argmax(h[sos:]))
        if ipk < last and 1 - c[-1] / h[ipk] <= 0.15:
            pull_v = v[ipk + 1:].mean()
            up_v = v[max(isc, sos - 5):ipk + 1].mean()
            near = (abs(c[-1] / res - 1) <= 0.06) or (abs(c[-1] / ma50[-1] - 1) <= 0.04)
            pulling = c[-1] <= c[-4] * 1.02          # đang chỉnh/đi ngang, không phải phiên bật mạnh
            if near and pulling and c[-1] >= sup * 1.02 and pull_v < 0.85 * up_v and 1 - c[-1] / h[ipk] >= 0.04:
                lps = last
                ev.append((last, "LPS", "chỉnh về hỗ trợ, khối lượng thấp"))
    if warn is not None:
        ev.append((warn, "SOW", "gãy nền" if c[warn] < sup else "dấu hiệu phân phối"))

    # Hấp thụ: 10 phiên gần nhất có phiên KL >= 2x TB20 nhưng biên độ hẹp
    for j in range(n - 10, n):
        if v[j] >= 2 * vma[j - 1] and rng[j] <= 0.7 * arng[j - 1]:
            ev.append((j, "Hấp thụ", "khối lượng lớn, giá đi hẹp"))

    # 3) Giai đoạn
    if warn is not None and warn >= (sos or 0):
        phase = "dist"
    elif sos is not None and c[-1] > res * 1.15 and ma50[-1] > ma50[-11]:
        phase = "E"
    elif sos is not None and fresh:
        phase = "D"
    elif sos is not None:
        phase = "old"
    elif spring is not None:
        phase = "C"
    elif st is not None:
        phase = "B"
    else:
        phase = "A"

    # 4) Gợi ý cân nhắc mua (tick xanh)
    buy = False
    ma50_ok = ma50[-1] >= ma50[-11] * 0.985   # MA50 không còn dốc xuống mạnh
    if phase == "D" and lps is not None and ma50_ok:
        buy = True
    if (phase == "C" and last - spring <= 10 and sup <= c[-1] <= sup * 1.10
            and v[-5:].mean() < vma[-1] * 1.2):
        buy = True
    return _pack(phase, ev, n, p, (sup, res), buy, c, ma50)


def _pack(phase, ev, n, p, tr, buy, c, ma50):
    ev.sort()
    lastev = ev[-1] if ev else None
    return dict(phase=phase, phase_name=PHASE_NAME[phase],
                last_event=lastev[1] if lastev else None,
                last_event_desc=lastev[2] if lastev else None,
                last_event_ago=(n - 1 - lastev[0]) if lastev else None,
                events=[(e[1], n - 1 - e[0]) for e in ev],
                support=float(tr[0]) if tr else None, resistance=float(tr[1]) if tr else None,
                buy=bool(buy))


def label(w):
    if not w: return "-"
    s = w["phase_name"]
    if w["last_event"]:
        ago = w["last_event_ago"]
        s += f" | {w['last_event']} ({w['last_event_desc']}, {'hôm nay' if ago == 0 else f'{ago} phiên trước'})"
    return s
