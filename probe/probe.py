# 시험용 2: 미국 섹터 ETF를 다른 출처에서 받을 수 있는지, 국내 ETF가 없는 테마(보안·양자·희토류)는 종목 묶음으로 볼 수 있는지 (읽어서 출력만)
import json, re, urllib.request, urllib.parse, time, datetime as dt, statistics as st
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
END, W0, M0, Q0 = '2026-12-25', '2026-12-18', '2026-11-25', '2026-09-25'
def line(r): return '%s|%s|1w %s|1m %s|3m %s|n %d' % (r[-1][0], r[-1][1], ret(r, W0, END), ret(r, M0, END), ret(r, Q0, END), len(r))
num = lambda x: float(str(x).replace(',', ''))
def ac(q):
    j = json.loads(get('https://ac.stock.naver.com/ac?q=%s&target=stock,index' % q)); return j.get('items', [])
print('== sample'); 
try: print(json.dumps(ac('SMH')[:2], ensure_ascii=False)[:700])
except Exception as e: print('AC ERR', repr(e)[:200])
def chart(code, kind='item'):
    u = 'https://api.stock.naver.com/chart/foreign/%s/%s/day?startDateTime=202609010000&endDateTime=202612270000' % (kind, urllib.parse.quote(code))
    j = json.loads(get(u)); j = j if isinstance(j, list) else j.get('priceInfos') or j.get('result') or []
    return [(x['localDate'][:4] + '-' + x['localDate'][4:6] + '-' + x['localDate'][6:8], num(x['closePrice'])) for x in j]
def page(code):
    out = []
    for t in ('stock', 'etf'):
        try:
            for p in (1, 2):
                j = json.loads(get('https://api.stock.naver.com/%s/%s/price?pageSize=60&page=%d' % (t, code, p))); out += [(x['localTradedAt'][:10], num(x['closePrice'])) for x in j]
            if out: return sorted(set(out))
        except Exception as e: err = e
    raise err
T = 'SPY XLK XLC XLY XLP XLV XLF XLI XLE XLB XLU XLRE SMH SOXX IGV CIBR XBI IBB QTUM BOTZ ITA UFO ARKX GRID PAVE NLR URA REMX COPX XME GDX TAN LIT KRE IAI ITB IYT JETS SKYY XRT XOP AIQ'.split()
print('== US Naver')
for s in T:
    code = None
    try:
        it = [x for x in ac(s) if (x.get('code') or '').upper() == s and (x.get('nationCode') or 'USA') in ('USA', 'US')]
        code = it[0].get('reutersCode') if it else s; name = it[0].get('name') if it else ''
    except Exception as e: name = 'AC ' + repr(e)[:60]
    ok = False
    for f, nm in ((chart, 'chart'), (page, 'page')):
        try:
            r = f(code)
            if r: print('US|%s|%s|%s|%s|%s' % (s, code, name, nm, line(r))); ok = True; break
        except Exception as e: last = '%s %s' % (nm, repr(e)[:90])
    if not ok: print('US|%s|%s|%s|ERR %s' % (s, code, name, last))
    time.sleep(0.15)
for c in ('.INX', '.IXIC'):
    try: print('IX|%s|%s' % (c, line(chart(c, 'index'))))
    except Exception as e: print('IX|%s|ERR %s' % (c, repr(e)[:120]))
print('== US Nasdaq API')
for s in ('SMH', 'XLK', 'CIBR', 'GRID'):
    try:
        j = json.loads(get('https://api.nasdaq.com/api/quote/%s/historical?assetclass=etf&fromdate=2026-09-01&todate=2026-12-27&limit=120' % s)); R = j['data']['tradesTable']['rows']
        r = sorted((x['date'][6:] + '-' + x['date'][:2] + '-' + x['date'][3:5], num(x['close'])) for x in R); print('NQ|%s|%s' % (s, line(r)))
    except Exception as e: print('NQ|%s|ERR %s' % (s, repr(e)[:120]))
print('== US Stooq')
for s in ('smh.us', 'xlk.us'):
    try: t = get('https://stooq.com/q/d/l/?s=%s&i=d' % s); print('SQ|%s|%s' % (s, t[:120].replace('\n', ' / ')))
    except Exception as e: print('SQ|%s|ERR %s' % (s, repr(e)[:120]))
def naver(code):
    e = dt.date.today(); s = e - dt.timedelta(days=130)
    t = get('https://api.finance.naver.com/siseJson.naver?symbol=%s&requestType=1&startTime=%s&endTime=%s&timeframe=day' % (code, s.strftime('%Y%m%d'), e.strftime('%Y%m%d')))
    return [(a[:4] + '-' + a[4:6] + '-' + a[6:], float(c)) for a, c in re.findall(r'\["(\d{8})",\s*[\d.]+,\s*[\d.]+,\s*[\d.]+,\s*([\d.]+)', t)]
print('== KR index')
for c in ('KOSPI', 'KOSDAQ'):
    try: print('KI|%s|%s' % (c, line(naver(c))))
    except Exception as e: print('KI|%s|ERR %s' % (c, repr(e)[:120]))
print('== KR extra ETFs')
for c, n in (('0105D0', 'SOL 한국AI소프트웨어'), ('0115E0', 'KODEX 코리아소버린AI'), ('157490', 'TIGER 소프트웨어'), ('365000', 'TIGER 인터넷TOP10'), ('300950', 'KODEX 게임산업'), ('475050', 'ACE KPOP포커스'), ('367760', 'RISE 네트워크인프라'), ('102960', 'KODEX 기계장비'), ('140710', 'KODEX 운송'), ('307510', 'TIGER 의료기기'), ('143860', 'TIGER 헬스케어')):
    try: print('KR|%s|%s|%s' % (c, n, line(naver(c))))
    except Exception as e: print('KR|%s|%s|ERR %s' % (c, n, repr(e)[:120]))
print('== KR themes')
TH = {}
for p in range(1, 9):
    try:
        t = get('https://finance.naver.com/sise/theme.naver?&page=%d' % p, 'cp949')
        for no, nm in re.findall(r'type=theme&no=(\d+)"[^>]*>([^<]+)</a>', t): TH[nm.strip()] = no
    except Exception as e: print('THL ERR', repr(e)[:120])
print('THN', len(TH), ' / '.join(sorted(TH))[:5000])
for key in ('보안주(정보)', '양자암호', '희귀금속(희토류 등)', '양자컴퓨팅', '보안주(물리)'):
    no = TH.get(key) or next((v for k, v in TH.items() if key[:3] in k), None)
    if not no: print('TD|%s|없음' % key); continue
    try:
        t = get('https://finance.naver.com/sise/sise_group_detail.naver?type=theme&no=%s' % no, 'cp949'); C = []
        for c, n in re.findall(r'/item/main\.naver\?code=([0-9A-Z]{6})"[^>]*>([^<]+)</a>', t):
            if c not in [x[0] for x in C]: C.append((c, n))
        V = []
        for c, n in C:
            try: r = naver(c); V.append((n, ret(r, W0, END), ret(r, M0, END)))
            except Exception: pass
            time.sleep(0.05)
        w = [x[1] for x in V if x[1] is not None]; m = [x[2] for x in V if x[2] is not None]
        print('TD|%s|no %s|%d종목|1w 중간값 %.2f 평균 %.2f|1m 중간값 %.2f|오른 비율 %d%%|%s' % (key, no, len(V), st.median(w), sum(w) / len(w), st.median(m), round(100 * sum(1 for x in w if x > 0) / len(w)), json.dumps(sorted(V, key=lambda x: -(x[1] or -99)), ensure_ascii=False)[:1500]))
    except Exception as e: print('TD|%s|ERR %s' % (key, repr(e)[:160]))
