# 시험용 3: 국내 ETF가 없는 테마(보안·양자·희토류)의 종목 묶음을 받을 수 있는지 (읽어서 출력만)
import json, re, urllib.request, time, datetime as dt, statistics as st
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36', 'Accept': 'application/json, text/plain, */*'}
def get(u, enc='utf-8'):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as f: return f.read().decode(enc, 'replace')
def at(r, d):
    v = None
    for a, x in r:
        if a <= d: v = (a, x)
    return v
def ret(r, d0, d1):
    a, b = at(r, d0), at(r, d1); return None if not a or not b else round((b[1] / a[1] - 1) * 100, 2)
END, W0, M0 = '2026-12-25', '2026-12-18', '2026-11-25'
def naver(code):
    e = dt.date.today(); s = e - dt.timedelta(days=60)
    t = get('https://api.finance.naver.com/siseJson.naver?symbol=%s&requestType=1&startTime=%s&endTime=%s&timeframe=day' % (code, s.strftime('%Y%m%d'), e.strftime('%Y%m%d')))
    return [(a[:4] + '-' + a[4:6] + '-' + a[6:], float(c)) for a, c in re.findall(r'\["(\d{8})",\s*[\d.]+,\s*[\d.]+,\s*[\d.]+,\s*([\d.]+)', t)]
try:
    t = get('https://finance.naver.com/sise/theme.naver?&page=1', 'cp949'); i = t.find('theme'); print('HTML', len(t), re.sub(r'\s+', ' ', t[max(0, t.find('group_detail') - 200):t.find('group_detail') + 300]) if 'group_detail' in t else re.sub(r'\s+', ' ', t[:400]))
except Exception as e: print('HTML ERR', repr(e)[:160])
TH = {}
for p in range(1, 6):
    try:
        j = json.loads(get('https://m.stock.naver.com/api/stocks/theme?page=%d&pageSize=100' % p)); g = j.get('groups') or j.get('themes') or []
        if p == 1: print('MKEYS', list(j.keys()), json.dumps(g[:1], ensure_ascii=False)[:400])
        for x in g: TH[x.get('name')] = x.get('no')
        if not g: break
    except Exception as e: print('M ERR', p, repr(e)[:160]); break
print('THN', len(TH), ' / '.join(sorted(k for k in TH if k))[:4500])
want = [k for k in TH if k and re.search('보안|양자|희귀|희토', k)]
for k in want:
    try:
        S = []
        for p in range(1, 4):
            j = json.loads(get('https://m.stock.naver.com/api/stocks/theme/%s?page=%d&pageSize=60' % (TH[k], p))); g = j.get('stocks') or []
            S += [(x.get('itemCode'), x.get('stockName')) for x in g]
            if len(g) < 60: break
        V = []
        for c, n in S:
            try: r = naver(c); V.append((n, ret(r, W0, END), ret(r, M0, END)))
            except Exception: pass
            time.sleep(0.05)
        w = [x[1] for x in V if x[1] is not None]; m = [x[2] for x in V if x[2] is not None]
        print('TD|%s|no %s|%d종목|1w 중간값 %.2f 평균 %.2f|1m 중간값 %.2f|오른 비율 %d%%|%s' % (k, TH[k], len(V), st.median(w), sum(w) / len(w), st.median(m), round(100 * sum(1 for x in w if x > 0) / len(w)), json.dumps(sorted(V, key=lambda x: -(x[1] or -99)), ensure_ascii=False)[:1400]))
    except Exception as e: print('TD|%s|ERR %s' % (k, repr(e)[:160]))
