#!/usr/bin/env python3
"""섹터 강세 계산기 (매주 토요일 아침 자동 실행)
섹터마다 대표 ETF를 하나씩 정해 두고, 같은 날짜의 종가로 한 주·한 달 등락률을 계산해 sectors.json에 저장한다.
국내에 맞는 ETF가 없는 테마(보안·양자·희토류)는 네이버 증권 테마에 든 종목들의 중간값을 쓴다.
원본 시세는 저장하지 않고 등락률만 남긴다."""
import datetime as dt, json, re, statistics as st, sys, time, urllib.parse, urllib.request
KR = [('반도체', '091160', 'KODEX 반도체'), ('2차전지', '305720', 'KODEX 2차전지산업'), ('자동차', '091180', 'KODEX 자동차'), ('로봇', '445290', 'KODEX 로봇액티브'),
      ('방산', '449450', 'PLUS K방산'), ('우주', '421320', 'PLUS 우주항공'), ('조선', '466920', 'SOL 조선TOP3플러스'), ('원전', '0091P0', 'TIGER 코리아원자력'),
      ('전력', '487240', 'KODEX AI전력핵심설비'), ('AI 소프트웨어', '0105D0', 'SOL 한국AI소프트웨어'), ('통신장비', '367760', 'RISE 네트워크인프라'), ('인터넷', '365000', 'TIGER 인터넷TOP10'),
      ('게임', '300950', 'KODEX 게임산업'), ('엔터', '475050', 'ACE KPOP포커스'), ('바이오', '244580', 'KODEX 바이오'), ('의료기기', '307510', 'TIGER 의료기기'),
      ('화장품', '228790', 'TIGER 화장품'), ('음식료', '438900', 'HANARO Fn K-푸드'), ('여행', '228800', 'TIGER 여행레저'), ('운송', '140710', 'KODEX 운송'),
      ('지주회사', '307520', 'TIGER 지주회사'), ('증권', '102970', 'KODEX 증권'), ('은행', '091170', 'KODEX 은행'), ('보험', '140700', 'KODEX 보험'),
      ('건설', '117700', 'KODEX 건설'), ('기계', '102960', 'KODEX 기계장비'), ('철강', '117680', 'KODEX 철강'), ('화학', '117460', 'KODEX 에너지화학'),
      ('신재생', '385510', 'KODEX 신재생에너지액티브'), ('수소', '367770', 'RISE 수소경제테마')]
THEME = [('보안', '보안주(정보)'), ('양자', '양자암호'), ('희토류', '희귀금속')]
US = [('통신서비스', 'XLC'), ('에너지', 'XLE'), ('산업재', 'XLI'), ('금융', 'XLF'), ('부동산', 'XLRE.K'), ('헬스케어', 'XLV'), ('유틸리티', 'XLU'), ('소재', 'XLB'),
      ('경기소비재', 'XLY'), ('필수소비재', 'XLP'), ('기술', 'XLK'), ('반도체', 'SMH.O'), ('소프트웨어', 'IGV'), ('사이버보안', 'CIBR.O'), ('클라우드', 'SKYY.O'),
      ('양자', 'QTUM.O'), ('로봇', 'BOTZ.O'), ('방산', 'ITA'), ('우주', 'UFO.O'), ('전력망', 'GRID.O'), ('원전', 'NLR'), ('바이오', 'XBI'), ('희토류', 'REMX.K'),
      ('구리', 'COPX.K'), ('금광', 'GDX'), ('태양광', 'TAN'), ('2차전지', 'LIT'), ('지역은행', 'KRE'), ('주택건설', 'ITB'), ('운송', 'IYT'), ('소매', 'XRT')]
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36', 'Accept': 'application/json, text/plain, */*'}
KST = dt.timezone(dt.timedelta(hours=9)); TODAY = dt.datetime.now(KST).date(); FROM = TODAY - dt.timedelta(days=200)

def get(u):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as f: return f.read().decode('utf-8', 'replace')
        except Exception as e:
            err = e; time.sleep(1.5 * (i + 1))
    raise err
def kr(code):
    t = get('https://api.finance.naver.com/siseJson.naver?symbol=%s&requestType=1&startTime=%s&endTime=%s&timeframe=day' % (code, FROM.strftime('%Y%m%d'), TODAY.strftime('%Y%m%d')))
    return [(dt.date(int(a[:4]), int(a[4:6]), int(a[6:])), float(c)) for a, c in re.findall(r'\["(\d{8})",\s*[\d.]+,\s*[\d.]+,\s*[\d.]+,\s*([\d.]+)', t) if float(c) > 0]
def us(code, kind='item'):
    j = json.loads(get('https://api.stock.naver.com/chart/foreign/%s/%s/day?startDateTime=%s0000&endDateTime=%s0000' % (kind, urllib.parse.quote(code), FROM.strftime('%Y%m%d'), TODAY.strftime('%Y%m%d'))))
    j = j if isinstance(j, list) else j.get('priceInfos') or []
    return [(dt.date(int(x['localDate'][:4]), int(x['localDate'][4:6]), int(x['localDate'][6:8])), float(str(x['closePrice']).replace(',', ''))) for x in j]
def theme(name):
    for p in range(1, 5):
        g = json.loads(get('https://m.stock.naver.com/api/stocks/theme?page=%d&pageSize=100' % p)).get('groups') or []
        for x in g:
            if (x.get('name') or '').startswith(name):
                S = []
                for q in range(1, 6):
                    s = json.loads(get('https://m.stock.naver.com/api/stocks/theme/%s?page=%d&pageSize=60' % (x['no'], q))).get('stocks') or []; S += [y['itemCode'] for y in s]
                    if len(s) < 60: break
                return x['name'], S
        if len(g) < 100: break
    raise RuntimeError('테마 없음 ' + name)
def at(r, d):
    v = None
    for a, x in r:
        if a <= d: v = (a, x)
        else: break
    return v
def month_back(d):
    y, m = (d.year, d.month - 1) if d.month > 1 else (d.year - 1, 12)
    for k in range(d.day, 27, -1):
        try: return dt.date(y, m, k)
        except ValueError: pass
    return dt.date(y, m, min(d.day, 28))
def ret(r, a, b):
    x, y = at(r, a), at(r, b)
    return None if not x or not y or (a - x[0]).days > 12 or (b - y[0]).days > 6 else round((y[1] / x[1] - 1) * 100, 2)
def calc(r, mon):
    fri = mon + dt.timedelta(days=4); return ret(r, mon - dt.timedelta(days=1), mon + dt.timedelta(days=6)), ret(r, month_back(fri), fri)

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1; out = sys.argv[2] if len(sys.argv) > 2 else 'sectors.json'
    mon = TODAY - dt.timedelta(days=TODAY.weekday())
    if TODAY.weekday() < 5: mon -= dt.timedelta(days=7)          # 주말이면 이번 주, 평일이면 지난주까지
    bad = []; P = {'kr': [], 'us': []}
    I = {'kr': [('코스피', kr('KOSPI')), ('코스닥', kr('KOSDAQ'))], 'us': [('S&P500', us('.INX', 'index'))]}
    for name, code, b in KR:
        try: P['kr'].append((name, b, [kr(code)]))
        except Exception as e: bad.append((name, repr(e)[:80]))
        time.sleep(0.1)
    for name, key in THEME:
        try:
            full, S = theme(key); R = []
            for c in S:
                try: R.append(kr(c))
                except Exception: pass
                time.sleep(0.05)
            P['kr'].append((name, '네이버 테마 %s, %d종목 중간값' % (full, len(R)), R))
        except Exception as e: bad.append((name, repr(e)[:80]))
    for name, code in US:
        try: P['us'].append((name, code.split('.')[0], [us(code)]))
        except Exception as e: bad.append((name, repr(e)[:80]))
        time.sleep(0.1)
    try: old = {w['mon']: w for w in json.load(open(out, encoding='utf-8'))['weeks']}
    except Exception: old = {}
    for i in range(n):
        m = mon - dt.timedelta(days=7 * i); days = [a for a, _ in I['kr'][0][1] if m <= a <= m + dt.timedelta(days=6)]
        if not days: continue
        w = {'mon': m.isoformat(), 'range': '%d/%d~%d/%d' % (days[0].month, days[0].day, days[-1].month, days[-1].day), 'mk': {}}
        for k in ('kr', 'us'):
            L = []
            for name, b, R in P[k]:
                V = [calc(r, m) for r in R]; a = [x for x, _ in V if x is not None]; c = [y for _, y in V if y is not None]
                if a and c: L.append({'n': name, 'w': round(st.median(a), 2), 'm': round(st.median(c), 2)})
            w['mk'][k] = {'idx': [[nm] + list(calc(r, m)) for nm, r in I[k]], 'sec': sorted(L, key=lambda x: -x['w'])}
        if i == 0 and (len(w['mk']['kr']['sec']) < 28 or len(w['mk']['us']['sec']) < 27): sys.exit('받은 섹터가 너무 적어서 저장하지 않음: %s' % bad)
        old[w['mon']] = w
    basis = {k: {name: b for name, b, _ in P[k]} for k in P}
    json.dump({'basis': basis, 'weeks': [old[k] for k in sorted(old, reverse=True)][:30]}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('저장', out, '주', len(old), '못 받은 것', bad)
if __name__ == '__main__': main()
