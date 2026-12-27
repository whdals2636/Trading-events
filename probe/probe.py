# 시험용: 섹터 ETF 시세를 받을 수 있는지 확인만 함 (공개 시장 자료를 읽어서 출력, 저장·전송 없음)
import json, re, urllib.request, urllib.parse, time, datetime as dt
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'}
def get(u, enc='utf-8'):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as f: return f.read().decode(enc, 'replace')
def yahoo(s):
    j = json.loads(get('https://query1.finance.yahoo.com/v8/finance/chart/%s?range=6mo&interval=1d' % urllib.parse.quote(s)))
    q = j['chart']['result'][0]; off = q['meta'].get('gmtoffset', 0); c = q['indicators']['quote'][0]['close']
    return [(dt.datetime.utcfromtimestamp(t + off).strftime('%Y-%m-%d'), x) for t, x in zip(q['timestamp'], c) if x is not None], q['meta'].get('longName') or q['meta'].get('shortName')
def naver(code):
    e = dt.date.today(); s = e - dt.timedelta(days=130)
    t = get('https://api.finance.naver.com/siseJson.naver?symbol=%s&requestType=1&startTime=%s&endTime=%s&timeframe=day' % (code, s.strftime('%Y%m%d'), e.strftime('%Y%m%d')))
    return [(a[:4] + '-' + a[4:6] + '-' + a[6:], float(c)) for a, c in re.findall(r'\["(\d{8})",\s*[\d.]+,\s*[\d.]+,\s*[\d.]+,\s*([\d.]+)', t)]
def at(r, d):
    v = None
    for a, x in r:
        if a <= d: v = (a, x)
    return v
def ret(r, d0, d1):
    a, b = at(r, d0), at(r, d1); return None if not a or not b else round((b[1] / a[1] - 1) * 100, 2)
END, W0, M0, Q0 = '2026-12-25', '2026-12-18', '2026-11-25', '2026-09-25'
def show(tag, code, name, r): print('%s|%s|%s|%s|%s|1w %s|1m %s|3m %s|n %d' % (tag, code, name, r[-1][0], r[-1][1], ret(r, W0, END), ret(r, M0, END), ret(r, Q0, END), len(r)))
print('== US Yahoo')
for s in '^GSPC SPY QQQ XLK XLC XLY XLP XLV XLF XLI XLE XLB XLU XLRE SMH SOXX IGV CIBR HACK XBI IBB QTUM BOTZ ROBO ITA PPA UFO ARKX GRID PAVE NLR URA REMX COPX XME GDX TAN ICLN LIT KRE KBE KIE IAI ITB IYT JETS SKYY FDN ESPO XRT XOP OIH AIQ DRIV'.split():
    try:
        r, n = yahoo(s); show('US', s, n, r)
    except Exception as e: print('US|%s|ERR %s' % (s, repr(e)[:120]))
    time.sleep(0.3)
print('== KR index Yahoo')
for s in ('^KS11', '^KQ11', '091160.KS'):
    try:
        r, n = yahoo(s); show('KI', s, n, r)
    except Exception as e: print('KI|%s|ERR %s' % (s, repr(e)[:120]))
print('== KR list Naver')
L = []
try:
    L = json.loads(get('https://finance.naver.com/api/sise/etfItemList.nhn?etfType=0', 'cp949'))['result']['etfItemList']; print('KRLIST', len(L), json.dumps(L[0], ensure_ascii=False))
except Exception as e: print('KRLIST ERR', repr(e)[:200])
NO = re.compile('레버리지|인버스|선물|채권|국채|커버드콜|미국|글로벌|차이나|중국|일본|인도|유럽|베트남|대만|합성|혼합|머니마켓|금리|회사채|달러|2X|나스닥|S&P|월배당|프리미엄|TDF|CD|KOFR|아시아|심천|항셍|과창판|독일|니케이|TOPIX|신흥국|선진국|원유|골드|금현물')
TH = [('반도체', '반도체'), ('2차전지', '2차전지|이차전지|배터리'), ('자동차', '자동차|현대차'), ('로봇', '로봇|휴머노이드|로보'), ('방산', '방산'), ('우주', '우주'), ('조선', '조선'), ('원전', '원자력|원전|SMR'), ('전력', '전력'), ('바이오', '바이오|헬스케어|제약'), ('화장품', '화장품|뷰티'), ('지주', '지주'), ('증권', '증권'), ('은행', '은행'), ('보험', '보험'), ('건설', '건설'), ('철강소재', '철강|소재'), ('화학', '화학'), ('보안양자', '보안|양자'), ('소프트웨어', '소프트웨어|인터넷|플랫폼|AI'), ('엔터게임', '게임|엔터|미디어|콘텐츠|컬처|팝'), ('음식소비', '음식료|필수소비재|푸드|소비재'), ('여행운송', '여행|레저|운송|항공'), ('희토류', '희토류|핵심광물|전략자원'), ('통신', '통신'), ('친환경', '태양광|신재생|풍력|수소|친환경|에너지'), ('리츠', '리츠')]
print('== KR themes (top 4 by size)')
for k, rx in TH:
    c = sorted([x for x in L if re.search(rx, x['itemname']) and not NO.search(x['itemname'])], key=lambda x: -(x.get('marketSum') or 0))[:4]
    print('TH|%s|%d개' % (k, len(c)))
    for x in c:
        try:
            r = naver(x['itemcode']); show('KR', x['itemcode'], x['itemname'] + '(%s억)' % x.get('marketSum'), r)
        except Exception as e: print('KR|%s|%s|ERR %s' % (x['itemcode'], x['itemname'], repr(e)[:120]))
        time.sleep(0.15)
print('== KR ALL names')
for x in L:
    if not NO.search(x['itemname']): print('E|%s|%s|%s' % (x['itemcode'], x['itemname'], x.get('marketSum')))
