#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""시장 스냅샷 정본 — 브리핑·엔진·사이트가 읽는 시장 수치를 한 곳에서 수집한다.

    python3 scripts/market_snapshot.py              # 수집 + 저장 + 표 출력
    python3 scripts/market_snapshot.py --no-write   # 저장 없이 표만

저장:
    knowledge-base/market/market_snapshot.json   기계용 원본 (브리핑은 이 수치를 쓴다)
    knowledge-base/market/daily_snapshot.md      사람·기존 파서용 표 (손으로 고치지 않는다)
    knowledge-db/market/daily_closes.json        확정 종가 누적 (yfinance 가 봉을 빠뜨려도 유지)

"종가"는 마감이 끝난 마지막 세션의 값이다. 아직 열려 있는 세션의 값은 "장중·실시간" 칸에 따로 둔다.
일봉에 없는 날짜는 시간봉과 누적 종가로 메운다(일봉 누락·개별주 일봉 지연 대응).
선물은 일봉 종가가 세션 마감과 0.7% 넘게 어긋나면 시간봉 값을 쓴다.
"""
import datetime as dt
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "knowledge-base/market/market_snapshot.json"
OUT_MD = ROOT / "knowledge-base/market/daily_snapshot.md"
CACHE = ROOT / "knowledge-db/market/daily_closes.json"
FRED = ROOT / "knowledge-base/macro/fred_snapshot.json"
KST = ZoneInfo("Asia/Seoul")

# 정규장 마감 시각(현지). None = 24시간 시장 — 지난 날짜만 확정으로 본다.
CLOSE = {"US": (16, 0), "KR": (15, 30), "JP": (15, 30), "TW": (13, 30), "CN": (15, 0), "HK": (16, 0),
         "IN": (15, 30), "FUT": (17, 0), "FX": None, "CRYPTO": None}
DEFAULT_TZ = {"US": "America/New_York", "KR": "Asia/Seoul", "JP": "Asia/Tokyo", "TW": "Asia/Taipei",
              "CN": "Asia/Shanghai", "HK": "Asia/Hong_Kong", "IN": "Asia/Kolkata", "FUT": "America/New_York",
              "FX": "Europe/London", "CRYPTO": "UTC"}

# (묶음, 표시명, yfinance 심볼, 시장, 소수 자릿수)
SYMBOLS = [
    ("us_index", "S&P 500", "^GSPC", "US", 2), ("us_index", "NASDAQ", "^IXIC", "US", 2),
    ("us_index", "Dow Jones", "^DJI", "US", 2), ("us_index", "Russell 2000", "^RUT", "US", 2),
    ("us_index", "SOX(반도체)", "^SOX", "US", 2), ("us_index", "VIX", "^VIX", "US", 2),
    ("us_stock", "NVDA", "NVDA", "US", 2), ("us_stock", "AMD", "AMD", "US", 2),
    ("us_stock", "AVGO", "AVGO", "US", 2), ("us_stock", "MU", "MU", "US", 2),
    ("us_stock", "TSM", "TSM", "US", 2), ("us_stock", "SMH", "SMH", "US", 2),
    ("us_stock", "MSFT", "MSFT", "US", 2), ("us_stock", "AAPL", "AAPL", "US", 2),
    ("us_stock", "GOOGL", "GOOGL", "US", 2), ("us_stock", "AMZN", "AMZN", "US", 2),
    ("us_stock", "META", "META", "US", 2), ("us_stock", "TSLA", "TSLA", "US", 2),
    ("rates", "US 10Y Yield", "^TNX", "US", 2), ("rates", "US 5Y Yield", "^FVX", "US", 2),
    ("rates", "US 30Y Yield", "^TYX", "US", 2),
    ("fx", "DXY", "DX-Y.NYB", "FUT", 2), ("fx", "USD/KRW", "KRW=X", "FX", 1),
    ("fx", "USD/JPY", "JPY=X", "FX", 2), ("fx", "EUR/USD", "EURUSD=X", "FX", 4),
    ("commodity", "Gold Futures", "GC=F", "FUT", 1), ("commodity", "Silver Futures", "SI=F", "FUT", 2),
    ("commodity", "Copper Futures", "HG=F", "FUT", 3), ("commodity", "WTI Crude Oil", "CL=F", "FUT", 2),
    ("commodity", "Brent Crude Oil", "BZ=F", "FUT", 2),
    ("crypto", "Bitcoin", "BTC-USD", "CRYPTO", 0), ("crypto", "Ethereum", "ETH-USD", "CRYPTO", 0),
    ("crypto", "Solana", "SOL-USD", "CRYPTO", 2),
    ("asia", "KOSPI", "^KS11", "KR", 2), ("asia", "KOSDAQ", "^KQ11", "KR", 2),
    ("asia", "Nikkei 225", "^N225", "JP", 2), ("asia", "대만 가권", "^TWII", "TW", 2),
    ("asia", "상하이종합", "000001.SS", "CN", 2), ("asia", "Hang Seng", "^HSI", "HK", 2),
    ("asia", "센섹스", "^BSESN", "IN", 2),
    ("kr_stock", "삼성전자", "005930.KS", "KR", 0), ("kr_stock", "SK하이닉스", "000660.KS", "KR", 0),
    ("us_futures", "S&P 500 선물", "ES=F", "FUT", 2), ("us_futures", "나스닥 100 선물", "NQ=F", "FUT", 2),
]
GROUPS = [("us_index", "미국 지수", "지수"), ("us_stock", "반도체·메가캡 개별", "종목"),
          ("rates", "채권 수익률", "항목"), ("fx", "환율", "항목"), ("commodity", "원자재", "항목"),
          ("crypto", "크립토", "항목"), ("asia", "아시아 지수", "항목"), ("kr_stock", "한국 대표주", "종목"),
          ("us_futures", "미 지수 선물", "항목")]


def fetch(sym):
    import yfinance as yf
    t = yf.Ticker(sym)
    out = []
    for period, interval in (("1mo", "1d"), ("5d", "1h")):
        try:
            df = t.history(period=period, interval=interval, auto_adjust=False)
            out.append(df.dropna(subset=["Close"]) if df is not None and len(df) else None)
        except Exception:
            out.append(None)
    return out


def trade_date(ts, market):
    """봉이 속한 거래일. 선물은 뉴욕 18시 이후가 다음 거래일, 주말에 찍힌 봉은 월요일 세션."""
    if market == "FUT":
        ts = ts + dt.timedelta(hours=6)
    d = ts.date()
    while market != "CRYPTO" and d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d.isoformat()


def build_item(group, label, sym, market, nd, frames, cache, now):
    daily_df, hourly_df = frames
    item = {"group": group, "label": label, "symbol": sym, "decimals": nd, "notes": []}
    if daily_df is None and hourly_df is None and not cache.get(sym):
        item["status"] = "unavailable"
        return item
    ref = daily_df if daily_df is not None else hourly_df
    tz = (ref.index.tz if ref is not None and ref.index.tz is not None else None) or ZoneInfo(DEFAULT_TZ[market])
    now_l = now.astimezone(tz)

    daily = {}
    if daily_df is not None:
        for ts, c in zip(daily_df.index, daily_df["Close"]):
            d = ts.date()
            while market != "CRYPTO" and d.weekday() >= 5:
                d += dt.timedelta(days=1)
            daily[d.isoformat()] = float(c)
    hourly, last_bar = {}, None
    if hourly_df is not None:
        idx = hourly_df.index.tz_convert(tz) if hourly_df.index.tz is not None else hourly_df.index.tz_localize(tz)
        for ts, c in zip(idx, hourly_df["Close"]):
            hourly[trade_date(ts, market)] = float(c)  # 같은 거래일의 뒤 봉이 덮어씀 → 마지막 봉
            last_bar = (ts, float(c))

    def complete(day):
        d = dt.date.fromisoformat(day)
        if d < now_l.date():
            return True
        if d > now_l.date() or CLOSE[market] is None:
            return False
        hh, mm = CLOSE[market]
        return now_l >= now_l.replace(hour=hh, minute=mm, second=0, microsecond=0) + dt.timedelta(minutes=20)

    merged = dict(cache.get(sym) or {})  # 예전에 확정으로 본 종가 — yfinance 가 봉을 빠뜨려도 남는다
    for day, c in hourly.items():
        if day not in daily:
            merged[day] = c
            if complete(day):
                item["notes"].append(f"{day} 일봉 없음 → 시간봉 값 사용")
    for day, c in daily.items():
        h = hourly.get(day)
        if market == "FUT" and h and complete(day) and abs(c - h) / h > 0.007:
            merged[day] = h
            item["notes"].append(f"{day} 일봉 {c:.2f} ≠ 시간봉 마감 {h:.2f} → 시간봉 사용")
        else:
            merged[day] = c

    done = sorted(d for d in merged if complete(d))
    if not done:
        item["status"] = "unavailable"
        return item
    item.update(status="ok", as_of=done[-1], close=round(merged[done[-1]], 6),
                prev_close=round(merged[done[-2]], 6) if len(done) > 1 else None,
                prev_as_of=done[-2] if len(done) > 1 else None)
    if item["prev_close"]:
        item["chg_pct"] = round((item["close"] / item["prev_close"] - 1) * 100, 2)
        if group == "rates":
            item["chg_bp"] = round((item["close"] - item["prev_close"]) * 100, 1)
    if done[-1] not in daily and done[-1] not in hourly:
        item["notes"].append(f"{done[-1]} 값은 누적 종가에서 가져옴 (이번 조회에 봉 없음)")
    item["notes"] = [n for n in item["notes"] if n[:10] in done[-2:]]
    item["days_old"] = (now.astimezone(KST).date() - dt.date.fromisoformat(done[-1])).days
    if item["days_old"] > 4:
        item["notes"].append(f"기준일이 {item['days_old']}일 전")

    open_days = sorted(d for d in merged if not complete(d) and d > done[-1])
    if open_days:  # 열려 있는 세션
        live = last_bar[1] if last_bar and trade_date(last_bar[0], market) >= open_days[0] else merged[open_days[-1]]
        at = last_bar[0].astimezone(KST).strftime("%m-%d %H:%M") if last_bar and trade_date(last_bar[0], market) >= open_days[0] else None
        item.update(live=round(live, 6), live_at_kst=at, live_chg_pct=round((live / item["close"] - 1) * 100, 2))
    item["_confirmed"] = {d: round(merged[d], 6) for d in done[-60:]}
    return item


def fred_rows():
    rows = []
    try:
        series = {x["id"]: x for x in json.loads(FRED.read_text(encoding="utf-8"))["series"]}
        for sid, label in (("DGS2", "US 2Y Yield"), ("BAMLH0A0HYM2", "HY 스프레드")):
            x = series.get(sid)
            if x and x.get("value") is not None:
                rows.append({"label": label, "close": x["value"], "as_of": x.get("date"), "prev_1w": x.get("prev_1w"), "source": f"FRED {sid}"})
    except Exception:
        pass
    return rows


def fmt(v, nd):
    return f"{v:,.{nd}f}"


def render_md(snap):
    now = snap["generated_at"]
    ok = [i for i in snap["items"] if i["status"] == "ok"]
    out = ["---", f"updated: {now[:10]}",
           f"valid_until: {(dt.date.fromisoformat(now[:10]) + dt.timedelta(days=1)).isoformat()}",
           "category: market", f"collection_status: {'SUCCESS' if len(ok) == len(snap['items']) else 'PARTIAL'}",
           "confidence: high", f"last_synced_from_db: {now[:10]}", "source: scripts/market_snapshot.py", "---", "",
           "# Daily Market Snapshot", "",
           f"## CURRENT ({now[:16].replace('T', ' ')} KST 자동 수집)", "",
           "> `scripts/market_snapshot.py` 가 만든다. 손으로 고치지 않는다 — 해설은 브리핑 lead 에 쓴다.",
           "> 종가 = 마감이 끝난 마지막 세션. 열려 있는 세션은 '장중·실시간' 칸. 기계용 원본은 `market_snapshot.json`.", ""]
    btc = next((i for i in ok if i["symbol"] == "BTC-USD"), None)
    for key, title, head in GROUPS:
        rows = [i for i in snap["items"] if i["group"] == key]
        out += [f"### {title}", "", f"| {head} | 종가 | 등락률 | 기준일 | 장중·실시간 |", "| --- | --- | --- | --- | --- |"]
        for i in rows:
            if i["status"] != "ok":
                out.append(f"| {i['label']} | N/A | N/A | N/A | 수집 실패 |")
                continue
            nd = i["decimals"]
            chg = "N/A" if i.get("chg_pct") is None else (f"{i['chg_bp']:+.1f}bp" if "chg_bp" in i else f"{i['chg_pct']:+.2f}%")
            live = "-"
            if "live" in i:
                live = f"{fmt(i['live'], nd)} ({i['live_chg_pct']:+.2f}%" + (f", {i['live_at_kst']}" if i.get("live_at_kst") else "") + ")"
            out.append(f"| {i['label']} | {fmt(i['close'], nd)} | {chg} | {i['as_of']} | {live} |")
        if key == "rates":
            for r in snap["fred"]:
                out.append(f"| {r['label']} | {r['close']:.2f} | 1주 전 {r['prev_1w']} | {r['as_of']} | {r['source']} |")
        if key == "crypto" and btc:
            out += ["", f"> BTC ${fmt(btc.get('live', btc['close']), 0)} (실시간 기준)"]
        out.append("")
    notes = [f"- {i['label']}: {n}" for i in snap["items"] for n in i["notes"]]
    notes += [f"- {i['label']}: 수집 실패" for i in snap["items"] if i["status"] != "ok"]
    out += ["### 수집 메모", "", *(notes or ["- 없음"]), ""]
    return "\n".join(out)


def main():
    write = "--no-write" not in sys.argv
    now = dt.datetime.now(dt.timezone.utc)
    try:
        cache = json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:
        cache = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        frames = list(ex.map(lambda s: fetch(s[2]), SYMBOLS))
    items = [build_item(g, label, sym, market, nd, fr, cache, now)
             for (g, label, sym, market, nd), fr in zip(SYMBOLS, frames)]
    for i in items:
        if "_confirmed" in i:
            cache[i["symbol"]] = i.pop("_confirmed")
    snap = {"generated_at": now.astimezone(KST).strftime("%Y-%m-%dT%H:%M:%S"), "timezone": "Asia/Seoul",
            "items": items, "fred": fred_rows()}
    md = render_md(snap)
    failed = [i["label"] for i in items if i["status"] != "ok"]
    print(md)
    print(f"=== 수집 {len(items) - len(failed)}/{len(items)}" + (f" — 실패: {', '.join(failed)}" if failed else ""))
    if len(failed) > len(items) / 2:
        print("절반 넘게 실패 — 저장하지 않음 (네트워크·yfinance 장애 의심)")
        sys.exit(2)
    if write:
        OUT_JSON.write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
        OUT_MD.write_text(md, encoding="utf-8")
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, sort_keys=True), encoding="utf-8")
        print(f"저장: {OUT_JSON.relative_to(ROOT)}, {OUT_MD.relative_to(ROOT)}, {CACHE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
