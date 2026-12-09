#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""재분석 정본 스크립트 — 회차마다 복사하던 collect_data_YYYYMMDD*.py / render_reports_YYYYMMDD*.py 대체.

사용 (/재분석실행 이 호출):
    python3 scripts/reanalysis_run.py plan 7 10        # 검출 → analysis/_reanalysis_runs/{RUN}_plan.json
    python3 scripts/reanalysis_run.py collect {RUN}    # data.json(+recent) + kb_context.md
    python3 scripts/reanalysis_run.py spec {RUN}       # _BLIND_SPEC_{RUN}.md (템플릿 + 매크로 수치)
    python3 scripts/reanalysis_run.py render {RUN}     # reports/*.html + 산출물 점검
collect / render 는 뒤에 티커를 붙이면 그 종목만 다시 처리한다.

회차별로 달라지는 것은 plan.json 뿐이다. 이 파일을 날짜 붙여 복사하지 말 것.
"""
import datetime
import glob
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_ROOT = Path(os.environ.get("REANALYSIS_OUT_ROOT", ROOT))  # 검증용 출력 경로 교체
HISTORY = ROOT / "analysis/_history"
RUNS = OUT_ROOT / "analysis/_reanalysis_runs"
SPEC_TEMPLATE = ROOT / "reference/reanalysis_blind_spec.md"
KB_RESEARCH = ROOT / "knowledge-base/research"
KB_INDUSTRY = ROOT / "knowledge-base/industry"
ANALYST_ITEMS = ROOT / "reports/analyst/items"

EXCLUDE = {"ANTHROPIC"}  # 비상장 — 자동 재분석 대상 아님
SYMBOL_OVERRIDE = {"BRKB": "BRK-B"}
KB_FRESH_DAYS = 45  # 산업 KB 는 이 기간 안에 갱신된 것만 사용
GRADES = ("강력매수", "매수", "중립", "매도", "강력매도")


def grade_for(score):
    """점수 → 등급 구간표 (reference/reanalysis_blind_spec.md 와 같은 기준)."""
    return "강력매수" if score >= 80 else "매수" if score >= 65 else "중립" if score >= 50 else "매도" if score >= 35 else "강력매도"


# ───────────────────────────── 공통 ─────────────────────────────

def load_plan(run):
    p = RUNS / f"{run}_plan.json"
    if not p.exists():
        sys.exit(f"plan 없음: {p} — 먼저 `reanalysis_run.py plan` 실행")
    return json.loads(p.read_text(encoding="utf-8"))


def pick_items(plan, only):
    items = plan["items"]
    if only:
        want = set(only)
        items = [it for it in items if it["ticker"] in want]
        missing = want - {it["ticker"] for it in items}
        if missing:
            sys.exit(f"plan 에 없는 티커: {', '.join(sorted(missing))}")
    return items


def _f(x, nd=4):
    try:
        x = float(x)
    except Exception:
        return None
    return None if x != x else round(x, nd)


# ───────────────────────────── plan ─────────────────────────────

def cmd_plan(args):
    dry = "--dry-run" in args
    args = [a for a in args if not a.startswith("--")]
    threshold = max(int(args[0]) if args else 14, 7)
    top = min(int(args[1]) if len(args) > 1 else 5, 10)
    today = datetime.date.today()

    cands, desync = [], []
    for p in sorted(HISTORY.glob("*_timeline.json")):
        j = json.loads(p.read_text(encoding="utf-8"))
        hist = j.get("history") or []
        if not hist or j.get("ticker") in EXCLUDE:
            continue
        last = max(hist, key=lambda h: h.get("v", 0))
        ticker = j["ticker"]
        base = re.sub(r"_v\d+$", "", last["folder"])  # {티커}_{이름}
        disk_v = [int(m.group(1)) for d in glob.glob(str(ROOT / f"analysis/{base}_v*"))
                  for m in [re.search(r"_v(\d+)$", d)] if m]
        if disk_v and max(disk_v) > last["v"]:
            desync.append(f"{ticker} (디스크 v{max(disk_v)} > timeline v{last['v']})")
            continue
        days = (today - datetime.date.fromisoformat(last["date"][:10])).days
        if days < threshold:
            continue
        name_ko = None
        prev_data = ROOT / f"analysis/{last['folder']}/data.json"
        if prev_data.exists():
            try:
                pj = json.loads(prev_data.read_text(encoding="utf-8"))
                name_ko = (pj.get("meta") or {}).get("name_ko") or pj.get("name_ko")
            except Exception:
                pass
        nv = last["v"] + 1
        cands.append({
            "ticker": ticker, "base": base, "folder": f"{base}_v{nv}",
            "next_v": nv, "prev_v": last["v"], "prev_date": last["date"][:10],
            "days": days, "name_ko": name_ko,
        })

    if desync:
        print("⚠️ timeline 미반영 종목 — 이번 검출에서 제외. 교정 후 재실행:")
        for d in desync:
            print(f"   {d}")
        print("   node web/scripts/cleanup_reanalysis.mjs --apply --tickers <티커들> && node web/scripts/build_bootstrap.mjs --apply")

    cands.sort(key=lambda c: (-c["days"], c["ticker"]))
    total = len(cands)
    cands = cands[:top]
    if not cands:
        print(f"🟢 임계 {threshold}일+ 경과 종목 없음 — 재분석 불요")
        return

    ymd = today.strftime("%Y%m%d")
    suffix = next(s for s in ["", *"bcdefgh"] if not (RUNS / f"{ymd}{s}_run.md").exists())
    run = f"{ymd}{suffix}_{threshold}day"
    for c in cands:
        c["report"] = f"reports/{c['base']}_{ymd}.html"
    plan = {
        "run": run, "date": today.isoformat(), "ymd": ymd, "threshold": threshold, "top": top,
        "run_md": f"analysis/_reanalysis_runs/{ymd}{suffix}_run.md",
        "spec": f"analysis/_reanalysis_runs/_BLIND_SPEC_{run}.md",
        "candidates_total": total, "items": cands,
    }
    print(f"## 재분석 대상 — 임계 {threshold}일 / 상한 {top}종 (해당 {total}종 중 {len(cands)}종)")
    for i, c in enumerate(cands, 1):
        print(f"{i}. {c['ticker']} {c['name_ko'] or ''} — {c['days']}일 경과 (이전 v{c['prev_v']} {c['prev_date']}) → {c['folder']}")
    if dry:
        print(f"(dry-run — plan 미저장) RUN={run}")
        return
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / f"{run}_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"RUN_MD={plan['run_md']}")
    print(f"RUN={run}")


# ───────────────────────────── collect: yfinance ─────────────────────────────

def g(info, *keys):
    for k in keys:
        v = info.get(k)
        if v is not None:
            return v
    return None


def bn(x):
    return round(x / 1e9, 3) if x is not None else None


def calc_atr(hist, period=14):
    if hist is None or len(hist) < 2:
        return None
    trs, prev_close = [], None
    for _, row in hist.tail(period + 1).iterrows():
        hi, lo, cl = row["High"], row["Low"], row["Close"]
        if hi != hi or lo != lo or cl != cl:
            continue
        trs.append(hi - lo if prev_close is None else max(hi - lo, abs(hi - prev_close), abs(lo - prev_close)))
        prev_close = cl
    if not trs:
        return None
    return round(sum(trs[-period:]) / min(period, len(trs)), 4)


def resolve(ticker):
    """yfinance 심볼 결정. 한국 6자리는 .KS → 가격 없으면 .KQ (KOSDAQ)."""
    import yfinance as yf
    if ticker in SYMBOL_OVERRIDE:
        cands = [SYMBOL_OVERRIDE[ticker]]
    elif ticker.isdigit() and len(ticker) == 6:
        cands = [f"{ticker}.KS", f"{ticker}.KQ"]
    else:
        cands = [ticker]
    first = None
    for s in cands:
        t = yf.Ticker(s)
        try:
            info = t.info or {}
        except Exception:
            info = {}
        if first is None:
            first = (s, t, info)
        if g(info, "currentPrice", "regularMarketPrice") is not None:
            return s, t, info
    return first


def collect_quote(t, info, today):
    hist = t.history(period="1mo")
    raw_last_date = None
    if hist is not None and len(hist):
        raw_last_date = str(hist.index[-1])[:10]
        hist = hist.dropna(subset=["High", "Low", "Close"])  # 한국 종목 마지막 행 NaN 제거
    price = g(info, "currentPrice", "regularMarketPrice")
    if price is None and hist is not None and len(hist):
        price = round(float(hist["Close"].iloc[-1]), 2)
    notes = []
    price_date = str(hist.index[-1])[:10] if (hist is not None and len(hist)) else today
    # 한국 종목: 당일 일봉이 NaN 이라 지워지면 날짜는 전일로 남지만 info 가격은 당일 종가다 → 날짜를 당일로 맞춘다
    if (raw_last_date and raw_last_date > price_date and price is not None
            and abs(price - float(hist["Close"].iloc[-1])) > 1e-6):
        notes.append(f"price_as_of: 일봉 {raw_last_date} 행이 비어 있어 info 가격({price})을 {raw_last_date} 종가로 표기"
                     f" (직전 유효 일봉 {price_date} 종가 {float(hist['Close'].iloc[-1])}; ATR 은 {price_date} 까지)")
        price_date = raw_last_date
    lo52, hi52 = g(info, "fiftyTwoWeekLow"), g(info, "fiftyTwoWeekHigh")
    year = {}

    def year_extreme(col, fn):
        """1년 일봉 실측 고가·저가 (필요할 때 한 번만 조회)."""
        if "h" not in year:
            try:
                year["h"] = t.history(period="1y")
            except Exception:
                year["h"] = None
        h = year["h"]
        if h is None or not len(h):
            return None
        v = _f(fn(h[col].dropna()), 2)
        return v if v and v > 0 else None

    if lo52 is not None and lo52 <= 0:  # 한국 종목에서 0.0 으로 오는 경우
        real_lo = year_extreme("Low", min)
        notes.append(f"fiftyTwoWeekLow={lo52} 아티팩트 → " + (f"1y 실측 {real_lo} 채택" if real_lo else "null"))
        lo52 = real_lo
    if hi52 is not None and price and hi52 > price * 2.5:
        # 급락주 오탐 방지: 1년 실측 고가로 교차검증한 뒤에만 교체
        real_hi = year_extreme("High", max)
        if real_hi is None:
            notes.append(f"fiftyTwoWeekHigh={hi52} 의심(현재가 2.5배 초과·1y 확인불가) → null")
            hi52 = None
        elif real_hi > price * 2.5:
            notes.append(f"fiftyTwoWeekHigh={hi52} 유지(1y 실측 {real_hi:.2f} 확인·실제 급락)")
        else:
            notes.append(f"fiftyTwoWeekHigh={hi52} 의심 → 1y 실측 {real_hi:.2f} 채택")
            hi52 = round(real_hi, 2)

    atr = calc_atr(hist)
    nd = 0 if g(info, "currency") == "KRW" else 2  # 원화 가격은 정수
    lo52, hi52 = (round(lo52, nd) if lo52 else lo52), (round(hi52, nd) if hi52 else hi52)
    mcap, ebitda = g(info, "marketCap", "totalAssets"), g(info, "ebitda")
    total_cash, total_debt = g(info, "totalCash"), g(info, "totalDebt")
    ev_ebitda = None
    if mcap and ebitda:
        ev_ebitda = round((mcap + (total_debt or 0) - (total_cash or 0)) / ebitda, 2)
    range_pos = None
    if lo52 and hi52 and hi52 != lo52 and price:
        range_pos = round((price - lo52) / (hi52 - lo52) * 100)

    qi = {}
    try:
        qis = t.quarterly_income_stmt
        if qis is not None and not qis.empty:
            def cell(row, col, nd=None):
                try:
                    v = float(qis.loc[row, col])
                except Exception:
                    return None
                if v != v:
                    return None
                return round(v, nd) if nd is not None else bn(v)
            for c in list(qis.columns)[:5]:
                qi[str(c)[:10]] = {
                    "Total Revenue": cell("Total Revenue", c),
                    "Operating Income": cell("Operating Income", c),
                    "Net Income": cell("Net Income", c),
                    "Diluted EPS": cell("Diluted EPS", c, 2),
                }
    except Exception as e:
        qi = {"error": str(e)}

    # 배당수익률: yfinance dividendYield 는 % 단위(2.49 = 2.49%), yield 는 소수(0.0485 = 4.85%)
    dy, y = info.get("dividendYield"), info.get("yield")
    div_rate = g(info, "dividendRate", "trailingAnnualDividendRate")
    dy_from_rate = round(div_rate / price * 100, 2) if (div_rate and price) else None
    dy_pct = round(dy, 2) if dy is not None else (round(y * 100, 2) if y is not None else dy_from_rate)
    if dy_pct and dy_from_rate and not (0.33 <= dy_pct / dy_from_rate <= 3):
        # 두 값이 어긋나면 실제 지급 내역(분할 조정된 최근 1년 배당 합)으로 판정한다.
        # dividendRate 는 최근 분할 후에도 분할 전 금액으로 남을 수 있다 (SOXX 2026-11 3:1 분할 사례).
        ttm_pct = None
        try:
            dv = t.dividends
            if dv is not None and len(dv):
                cutoff = dv.index[-1] - __import__("pandas").Timedelta(days=365)
                ttm = float(dv[dv.index > cutoff].sum())
                if ttm > 0 and price:
                    ttm_pct = round(ttm / price * 100, 2)
        except Exception:
            ttm_pct = None
        if ttm_pct:
            pick = min((dy_pct, dy_from_rate), key=lambda v: abs(v / ttm_pct - 1))
            if pick != dy_pct:
                notes.append(f"dividendYield_pct {dy_pct}→{pick} 교정 (최근 1년 실지급 {ttm_pct}% 기준)")
            else:
                notes.append(f"dividendRate/price {dy_from_rate}% 무시 — 최근 1년 실지급 {ttm_pct}% 가 dividendYield {dy_pct}% 와 일치 (분할 미조정 의심)")
            dy_pct = pick
        else:
            notes.append(f"dividendYield_pct {dy_pct}→{dy_from_rate} 교정 (yfinance 단위 괴리 — dividendRate/price 채택)")
            dy_pct = dy_from_rate

    quote_type = g(info, "quoteType", "typeDisp")

    # 비용률: netExpenseRatio 는 이미 % 단위(0.03 = 0.03%), annualReportExpenseRatio 는 소수
    net, ann = info.get("netExpenseRatio"), info.get("annualReportExpenseRatio")
    exp_pct = round(net, 4) if net is not None else (round(ann * 100, 4) if ann is not None else None)
    if quote_type == "ETF" and exp_pct is not None and exp_pct > 2.0:
        notes.append(f"expense_ratio_pct={exp_pct} 의심(>2%) — 운용사 공시로 확인 필요")

    return {
        "quote": {
            "current_price": price,
            "prev_close": g(info, "regularMarketPreviousClose", "previousClose"),
            "fiftyTwoWeekLow": lo52,
            "fiftyTwoWeekHigh": hi52,
            "range_position_pct": range_pos,
            "marketCap": mcap,
            "sharesOutstanding": g(info, "sharesOutstanding"),
            "volume": g(info, "volume", "regularMarketVolume"),
            "atr_14": atr,
            "atr_pct": round(atr / price * 100, 2) if (atr and price) else None,
            "stop_loss_2atr": round(price - 2 * atr, nd) if (price and atr) else None,
            "beta": g(info, "beta", "beta3Year"),
        },
        "valuation": {
            "trailingPE": g(info, "trailingPE"),
            "forwardPE": g(info, "forwardPE"),
            "trailingEps": g(info, "trailingEps"),
            "forwardEps": g(info, "forwardEps"),
            "pegRatio": g(info, "trailingPegRatio", "pegRatio"),
            "priceToBook": g(info, "priceToBook"),
            "priceToSalesTrailing12Months": g(info, "priceToSalesTrailing12Months"),
            "ebitda": ebitda,
            "ev_ebitda_approx": ev_ebitda,
            "enterpriseToRevenue": g(info, "enterpriseToRevenue"),
            "dividendYield_pct": dy_pct,
            "dividendRate": div_rate,
            "dividendYield_from_rate_pct": dy_from_rate,
        },
        "profitability": {
            "grossMargins": g(info, "grossMargins"),
            "operatingMargins": g(info, "operatingMargins"),
            "profitMargins": g(info, "profitMargins"),
            "returnOnEquity": g(info, "returnOnEquity"),
        },
        "growth": {
            "totalRevenue_ttm": g(info, "totalRevenue"),
            "revenueGrowth_yoy": g(info, "revenueGrowth"),
            "earningsGrowth_yoy": g(info, "earningsGrowth"),
        },
        "balance_sheet": {
            "totalCash": total_cash,
            "totalDebt": total_debt,
            "netDebt_approx": (total_debt - total_cash) if (total_debt is not None and total_cash is not None) else None,
            "debtToEquity": g(info, "debtToEquity"),
            "freeCashflow_ttm": g(info, "freeCashflow"),
            "operating_cashflow": g(info, "operatingCashflow"),
        },
        "consensus": {
            "targetMeanPrice": g(info, "targetMeanPrice"),
            "targetHighPrice": g(info, "targetHighPrice"),
            "targetLowPrice": g(info, "targetLowPrice"),
            "targetMedianPrice": g(info, "targetMedianPrice"),
            "recommendationMean": g(info, "recommendationMean"),
            "recommendationKey": g(info, "recommendationKey"),
            "numberOfAnalystOpinions": g(info, "numberOfAnalystOpinions"),
        },
        "holders": {
            "heldPercentInsiders": g(info, "heldPercentInsiders"),
            "heldPercentInstitutions": g(info, "heldPercentInstitutions"),
            "shortPercentOfFloat": g(info, "shortPercentOfFloat"),
            "shortRatio": g(info, "shortRatio"),
        },
        "moving_avg": {
            "fiftyDayAverage": g(info, "fiftyDayAverage"),
            "twoHundredDayAverage": g(info, "twoHundredDayAverage"),
        },
        "etf": {
            "quoteType": quote_type,
            "expense_ratio_pct": exp_pct,
            "expense_ratio_raw": net if net is not None else ann,
            "totalAssets": g(info, "totalAssets"),
            "navPrice": g(info, "navPrice"),
            "ytdReturn": g(info, "ytdReturn"),
            "threeYearAvgReturn": g(info, "threeYearAverageReturn"),
            "category": g(info, "category"),
            "yield": g(info, "yield"),
        },
        "quarterly_income_bn": qi,
        "sector": g(info, "sector"),
        "industry": g(info, "industry"),
        "quote_type": quote_type,
        "artifact_notes": notes,
        "_price_date": price_date,
    }


# ───────────────────────────── collect: 회차 사이 변화(recent) ─────────────────────────────

def collect_recent(t, sym, is_etf, today):
    """직전 회차 이후 달라졌을 수 있는 정보. 항목별로 실패해도 나머지는 수집한다."""
    import pandas as pd
    import yfinance as yf
    rec = {"as_of": today, "unavailable": []}

    def part(name, fn):
        try:
            v = fn()
        except Exception as e:
            rec["unavailable"].append(f"{name}({type(e).__name__})")
            return
        if v:
            rec[name] = v
        else:
            rec["unavailable"].append(name)

    def calendar():
        cal = t.calendar or {}
        out = {}
        ed = cal.get("Earnings Date")
        if ed:
            ds = sorted(str(d)[:10] for d in (ed if isinstance(ed, (list, tuple)) else [ed]))
            fut = [d for d in ds if d >= today]
            out["next_earnings_date" if fut else "last_earnings_date"] = fut[0] if fut else ds[-1]
        if cal.get("Ex-Dividend Date"):
            out["ex_dividend_date"] = str(cal["Ex-Dividend Date"])[:10]
        for k, src in (("eps_estimate_avg", "Earnings Average"), ("eps_estimate_low", "Earnings Low"),
                       ("eps_estimate_high", "Earnings High"), ("revenue_estimate_avg", "Revenue Average")):
            if _f(cal.get(src)) is not None:
                out[k] = _f(cal.get(src))
        return out

    def eps_trend():
        df = t.eps_trend
        out = {}
        for period, row in df.iterrows():
            cur, d30, d90 = _f(row.get("current")), _f(row.get("30daysAgo")), _f(row.get("90daysAgo"))
            if cur is None:
                continue
            out[str(period)] = {
                "current": cur, "ago_7d": _f(row.get("7daysAgo")), "ago_30d": d30,
                "ago_60d": _f(row.get("60daysAgo")), "ago_90d": d90,
                "chg_30d_pct": round((cur - d30) / abs(d30) * 100, 1) if d30 else None,
                "chg_90d_pct": round((cur - d90) / abs(d90) * 100, 1) if d90 else None,
            }
        return out

    def eps_revisions():
        df = t.eps_revisions
        out = {}
        for period, row in df.iterrows():
            vals = {"up_7d": _f(row.get("upLast7days"), 0), "up_30d": _f(row.get("upLast30days"), 0),
                    "down_7d": _f(row.get("downLast7Days"), 0), "down_30d": _f(row.get("downLast30days"), 0)}
            if any(v is not None for v in vals.values()):
                out[str(period)] = {k: (int(v) if v is not None else None) for k, v in vals.items()}
        return out

    def earnings_history():
        df = t.earnings_history
        out = []
        for q, row in df.iterrows():
            sp = _f(row.get("surprisePercent"))
            out.append({"quarter": str(q)[:10], "eps_actual": _f(row.get("epsActual")),
                        "eps_estimate": _f(row.get("epsEstimate")),
                        "surprise_pct": round(sp * 100, 1) if sp is not None else None})
        return out

    def revenue_estimate():
        df = t.revenue_estimate
        out = {}
        for period, row in df.iterrows():
            avg, gr = _f(row.get("avg"), 0), _f(row.get("growth"))
            if avg is None:
                continue
            out[str(period)] = {"avg": avg, "growth_pct": round(gr * 100, 1) if gr is not None else None,
                                "analysts": int(_f(row.get("numberOfAnalysts"), 0) or 0)}
        return out

    def rating_changes():
        df = t.upgrades_downgrades
        if df is None or not len(df):
            return []
        idx = pd.to_datetime(df.index)
        if getattr(idx, "tz", None) is not None:
            idx = idx.tz_localize(None)
        df = df.copy()
        df.index = idx
        df = df[df.index >= pd.Timestamp(today) - pd.Timedelta(days=90)].sort_index(ascending=False).head(12)
        return [{"date": str(d)[:10], "firm": r.get("Firm"), "to": r.get("ToGrade"), "from": r.get("FromGrade"),
                 "action": r.get("Action"), "price_target": _f(r.get("currentPriceTarget"), 2),
                 "price_target_prior": _f(r.get("priorPriceTarget"), 2)} for d, r in df.iterrows()]

    def headlines():
        cutoff = datetime.datetime.fromisoformat(today) - datetime.timedelta(days=21)
        out = []
        for it in (yf.Search(sym, news_count=10).news or []):
            ts = it.get("providerPublishTime")
            if not ts or not it.get("title"):
                continue
            dt = datetime.datetime.fromtimestamp(ts)
            if dt >= cutoff:
                out.append({"date": dt.date().isoformat(), "title": it["title"], "publisher": it.get("publisher")})
        return sorted(out, key=lambda h: h["date"], reverse=True)[:8]

    if not is_etf:
        part("calendar", calendar)
        part("eps_trend", eps_trend)
        part("eps_revisions", eps_revisions)
        part("earnings_history", earnings_history)
        part("revenue_estimate", revenue_estimate)
        part("rating_changes", rating_changes)
    part("headlines", headlines)
    return rec


# ───────────────────────────── collect: KB 컨텍스트 ─────────────────────────────

RESEARCH_BY_SECTOR = {
    "Technology": "tech_platform", "Communication Services": "tech_platform",
    "Consumer Cyclical": "consumer", "Consumer Defensive": "consumer",
    "Energy": "energy", "Utilities": "energy", "Financial Services": "fintech",
    "Healthcare": "biotech", "Industrials": "industrials", "Basic Materials": "industrials",
    "Real Estate": "macro",
}
RESEARCH_BY_INDUSTRY = {
    "Semiconductors": "semiconductor", "Semiconductor Equipment & Materials": "semiconductor",
    "Electronic Components": "semiconductor", "Computer Hardware": "semiconductor",
    "Auto Manufacturers": "auto", "Aerospace & Defense": "defense",
    "Banks - Diversified": "macro", "Asset Management": "macro", "Insurance - Diversified": "macro",
}
RESEARCH_BY_TICKER = {
    "005930": "semiconductor", "ANET": "tech_platform", "IONQ": "tech_platform", "466100": "industrials",
    "MSTR": "fintech", "SOXX": "semiconductor", "SOXL": "semiconductor", "SOXS": "semiconductor",
}
INDUSTRY_KB_BY_INDUSTRY = {
    "Semiconductors": "semiconductor", "Semiconductor Equipment & Materials": "semiconductor",
    "Electronic Components": "semiconductor",
    "Software - Application": "ai", "Software - Infrastructure": "ai", "Computer Hardware": "ai",
    "Information Technology Services": "ai", "Internet Content & Information": "ai",
    "Auto Manufacturers": "auto",
    "Banks - Diversified": "banking_capital", "Capital Markets": "banking_capital",
    "Credit Services": "banking_capital", "Asset Management": "banking_capital",
    "Financial Data & Stock Exchanges": "banking_capital", "Insurance - Diversified": "insurance",
    "Drug Manufacturers - General": "bio_pharma", "Biotechnology": "bio_pharma",
    "Diagnostics & Research": "bio_pharma", "Medical Instruments & Supplies": "bio_pharma",
    "Healthcare Plans": "healthcare_service",
    "Aerospace & Defense": "defense_industry",
    "Oil & Gas Integrated": "energy", "Oil & Gas Midstream": "energy", "Uranium": "energy",
    "Utilities - Independent Power Producers": "energy", "Utilities - Regulated Electric": "energy",
    "Electrical Equipment & Parts": "capex", "Engineering & Construction": "capex",
    "Specialty Industrial Machinery": "capex",
    "Building Materials": "infrastructure", "Farm & Heavy Construction Machinery": "infrastructure",
    "Railroads": "logistics", "Telecom Services": "telecom_next", "Communication Equipment": "telecom_next",
    "Discount Stores": "consumer_retail", "Home Improvement Retail": "consumer_retail",
    "Internet Retail": "consumer_retail", "Footwear & Accessories": "consumer_retail",
    "Luxury Goods": "luxury", "REIT - Retail": "real_estate",
}
INDUSTRY_KB_BY_TICKER = {
    "IONQ": "quantum", "RKLB": "space", "LUNR": "space", "ASTS": "space",
    "SMR": "smr", "OKLO": "smr", "BWXT": "smr", "CCJ": "smr", "CEG": "smr", "034020": "smr",
    "466100": "robotics", "COIN": "crypto_bitcoin", "MSTR": "crypto_bitcoin",
    "SOXX": "semiconductor", "SOXL": "semiconductor", "SOXS": "semiconductor", "VNQ": "real_estate",
}
# 이 시스템이 과거에 낸 결론(점수·등급)이 섞인 줄은 BLIND 원칙상 넘기지 않는다
BLIND_LEAK = re.compile(r"강력매수|강력매도|스코어|종합 ?점수|재분석|\d+(?:\.\d+)?점(?![가-힣])")


def kb_targets(ticker, quote_type, sector, industry):
    research = RESEARCH_BY_TICKER.get(ticker) or RESEARCH_BY_INDUSTRY.get(industry) \
        or RESEARCH_BY_SECTOR.get(sector) or ("macro" if quote_type == "ETF" else None)
    return research, INDUSTRY_KB_BY_TICKER.get(ticker) or INDUSTRY_KB_BY_INDUSTRY.get(industry)


def _front(text):
    """(frontmatter dict, 본문). 값은 첫 줄만."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        k = re.match(r"^([A-Za-z_]+):\s*(.+)$", line)
        if k:
            fm[k.group(1)] = k.group(2).strip().strip('"')
    return fm, text[m.end():]


def _cut(text, limit):
    return text if len(text) <= limit else text[:limit] + "…(잘림)"


def _clean(text, limit):
    lines = [ln for ln in text.splitlines() if not BLIND_LEAK.search(ln)]
    out = "\n".join(lines).strip()
    if len(out) > limit:
        out = out[:limit].rsplit("\n", 1)[0] + "\n…(이하 생략)"
    return out


def analyst_lines(ticker, today_d, days=60, limit=8):
    """이 종목을 다룬 최근 애널리스트 리포트(수집 아카이브). 외부 의견만 — 이 시스템의 평가(ai_assessment·outcome)는 넣지 않는다."""
    rows = []
    for p in ANALYST_ITEMS.glob("*/meta.json"):
        try:
            m = json.loads(p.read_text(encoding="utf-8"))
            d = datetime.date.fromisoformat(str(m.get("date"))[:10])
        except Exception:
            continue
        if str(m.get("target") or "").upper() != ticker.upper() or not (0 <= (today_d - d).days <= days):
            continue
        tp, prior = m.get("target_price"), m.get("prior_target_price")
        price = f" · 제시가 {prior}→{tp}" if tp and prior and str(prior) != str(tp) else f" · 제시가 {tp}" if tp else ""
        bullets = m.get("summary_bullets") or []
        gist = _cut(str(bullets[0]) if isinstance(bullets, list) and bullets else str(m.get("title") or ""), 220)
        rows.append((d.isoformat(), f"- ({d.isoformat()}) {m.get('source_full') or m.get('source') or '?'} · 의견 {m.get('rating') or 'N/A'}{price} — {gist}"))
    rows.sort(reverse=True)
    return [r for _, r in rows[:limit]]


def build_kb_context(item, data, today):
    """analysis/{folder}/kb_context.md 작성. 반환: 사용한 출처 요약."""
    ticker, name_ko = item["ticker"], item.get("name_ko") or ""
    research, industry_kb = kb_targets(ticker, data.get("quote_type"), data.get("sector"), data.get("industry"))
    today_d = datetime.date.fromisoformat(today)
    parts, used = [], []

    if research and (KB_RESEARCH / research).is_dir():
        sdir = KB_RESEARCH / research
        meta = sdir / "_meta.md"
        if meta.exists():
            fm, body = _front(meta.read_text(encoding="utf-8"))
            secs = [x for x in re.split(r"(?m)^(?=## )", body)
                    if re.match(r"## .*(thesis|Uncertaint|카탈리스트)", x, re.I)]
            parts.append(f"## 리서치 KB — {research} 섹터 요약 (갱신 {fm.get('last_updated', '?')})\n\n"
                         + _clean("".join(secs).replace("\n## ", "\n### ").replace("## ", "### ", 1) if secs else body, 6000))
            used.append(f"research/{research}/_meta.md")
        notes, mentions = [], []
        keys = [k for k in (ticker if (len(ticker) >= 3 or ticker.isdigit()) else None, name_ko if len(name_ko) >= 2 else None) if k]
        for p in sorted(sdir.glob("*.md")):
            if p.name.startswith("_"):
                continue
            fm, body = _front(p.read_text(encoding="utf-8"))
            when = fm.get("last_updated") or fm.get("date_collected") or ""
            try:
                age = (today_d - datetime.date.fromisoformat(when[:10])).days
            except Exception:
                age = 9999
            if age <= 120 and fm.get("key_finding") and not BLIND_LEAK.search(fm["key_finding"]):
                notes.append((when[:10], f"- **{fm.get('title', p.stem)[:120]}** (자료 {fm.get('date_published', '?')}, 수집 {when[:10]})\n  {_cut(fm['key_finding'], 600)}"))
            for ln in body.splitlines():
                if keys and any(re.search(rf"(?<![A-Za-z0-9가-힣]){re.escape(k)}(?![A-Za-z0-9])", ln) for k in keys) \
                        and not BLIND_LEAK.search(ln) and len(ln.strip()) > 20:
                    mentions.append(f"- ({when[:10]}) {_cut(ln.strip(), 300)}")
        if notes:
            notes.sort(reverse=True)
            parts.append("## 최근 4개월 1차 자료 요약 (최신순)\n\n" + "\n".join(n for _, n in notes[:6]))
            used.append(f"research/{research} 요약 {min(len(notes), 6)}건")
        if mentions:
            parts.append(f"## 이 종목이 직접 언급된 줄\n\n" + "\n".join(mentions[:10]))
            used.append(f"직접 언급 {min(len(mentions), 10)}줄")

    if industry_kb:
        p = KB_INDUSTRY / f"{industry_kb}.md"
        if p.exists():
            fm, body = _front(p.read_text(encoding="utf-8"))
            upd = (fm.get("updated") or fm.get("last_updated") or "")[:10]
            try:
                age = (today_d - datetime.date.fromisoformat(upd)).days
            except Exception:
                age = 9999
            if age <= KB_FRESH_DAYS:
                m = re.search(r"^## .*CURRENT.*$", body, re.M)
                parts.append(f"## 산업 KB — {industry_kb}.md 최신 블록 (갱신 {upd})\n\n{_clean(body[m.start():] if m else body, 6000)}")
                used.append(f"industry/{industry_kb}.md")
            else:
                parts.append(f"## 산업 KB — {industry_kb}.md 제외\n\n마지막 갱신 {upd or '불명'} ({age}일 전) — {KB_FRESH_DAYS}일 초과로 최신 자료가 아니어서 넣지 않음.")

    reports = analyst_lines(ticker, today_d)
    if reports:
        parts.insert(0, "## 최근 60일 애널리스트 리포트 (수집 아카이브, 최신순)\n\n" + "\n".join(reports))
        used.append(f"애널리스트 리포트 {len(reports)}건")

    head = (f"# KB 컨텍스트 — {ticker} {name_ko} ({today})\n\n"
            "> 재분석용 발췌. 이 시스템이 모은 1차 자료 요약이며 이 종목의 과거 분석 결론은 포함하지 않는다.\n"
            "> 각 항목의 자료 시점을 확인하고, 본문에 인용할 때는 시점을 함께 적는다.\n")
    if not parts:
        parts.append("해당 섹터의 KB 자료 없음 — 스펙의 매크로 레짐 블록과 data.json 만 사용.")
    out = OUT_ROOT / f"analysis/{item['folder']}/kb_context.md"
    out.write_text(head + "\n" + "\n\n".join(parts) + "\n", encoding="utf-8")
    return used


def cmd_collect(args):
    plan = load_plan(args[0])
    today = plan["date"]
    now = datetime.datetime.now().isoformat(timespec="seconds")
    ok, fail = [], []
    for it in pick_items(plan, args[1:]):
        ticker = it["ticker"]
        out_dir = OUT_ROOT / f"analysis/{it['folder']}"
        out_dir.mkdir(parents=True, exist_ok=True)
        try:
            sym, t, info = resolve(ticker)
            c = collect_quote(t, info, today)
            if c["quote"]["current_price"] is None:
                print(f"  X {ticker}: 가격 없음 ({sym})")
                fail.append(ticker)
                continue
            is_etf = c["quote_type"] == "ETF"
            c["recent"] = collect_recent(t, sym, is_etf, today)
            kb_used = build_kb_context(it, c, today)
            out = {
                "meta": {
                    "name": g(info, "longName", "shortName") or it.get("name_ko"),
                    "ticker": ticker,
                    "name_ko": it.get("name_ko"),
                    "exchange": g(info, "exchange", "fullExchangeName"),
                    "currency": g(info, "currency") or "USD",
                    "quote_type": c["quote_type"],
                    "reanalysis_version": f"v{it['next_v']} (BLIND — 이전 미참조)",
                    "collected_at": now,
                    "price_as_of": c.pop("_price_date"),
                    "prev_version": f"v{it['prev_v']}",
                    "prev_version_date": it["prev_date"],
                    "threshold_days": plan["threshold"],
                    "session_run": plan["run"],
                    "data_source": "yfinance 단일계열",
                    "yf_symbol": sym,
                    "kb_context": kb_used,
                },
                **c,
            }
            (out_dir / "data.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
            q, v, r = out["quote"], out["valuation"], out["recent"]
            got = [k for k in ("calendar", "eps_trend", "eps_revisions", "earnings_history", "revenue_estimate",
                               "rating_changes", "headlines") if k in r]
            an = out["artifact_notes"]
            print(f"[{ticker}] OK v{it['next_v']} {out['meta']['currency']}{q['current_price']} ({out['meta']['price_as_of']}) "
                  f"type={c['quote_type']} fwdPE={v['forwardPE']} divY={v['dividendYield_pct']} exp={out['etf']['expense_ratio_pct']} "
                  f"| recent: {', '.join(got) or '없음'} | KB: {'; '.join(kb_used) or '없음'}"
                  + (f" | ARTIFACT: {'; '.join(an)}" if an else ""))
            ok.append(ticker)
        except Exception as e:
            print(f"  X {ticker}: EXC {type(e).__name__}: {e}")
            fail.append(ticker)
    print(f"\n=== 수집 완료 — 성공 {len(ok)} / 실패 {len(fail)} ===")
    if fail:
        print("실패:", ", ".join(fail), "→ `collect {RUN} 티커…` 로 재시도")


# ───────────────────────────── spec ─────────────────────────────

def macro_block():
    lines = []
    try:
        fg = json.loads((ROOT / "knowledge-base/market/fear_greed.json").read_text(encoding="utf-8"))
        c, k = fg.get("cnn") or {}, fg.get("crypto") or {}
        lines.append(f"- CNN 공포탐욕 {c.get('score')} ({c.get('rating')}) — 전일 {c.get('prev_close')}, 1주 전 {c.get('prev_1w')}, "
                     f"1개월 전 {c.get('prev_1m')}. 크립토 공포탐욕 {k.get('score')} ({k.get('rating')}). [갱신 {fg.get('updated_at', '?')[:16]}]")
    except Exception as e:
        lines.append(f"- 공포탐욕: 읽기 실패 ({e})")
    try:
        fred = json.loads((ROOT / "knowledge-base/macro/fred_snapshot.json").read_text(encoding="utf-8"))
        s = {x["id"]: x for x in fred["series"]}
        for sid, label in (("DGS10", "미 10년물"), ("DGS2", "미 2년물"), ("T10Y2Y", "10Y-2Y"), ("DFF", "연방기금금리"),
                           ("BAMLH0A0HYM2", "하이일드 스프레드"), ("VIXCLS", "VIX"), ("T10YIE", "10년 기대인플레")):
            x = s.get(sid)
            if x and x.get("value") is not None:
                lines.append(f"- {label} {x['value']}{x.get('unit') or ''} (관측 {x.get('date')}, 1주 전 {x.get('prev_1w')}, 1개월 전 {x.get('prev_1m')})")
    except Exception as e:
        lines.append(f"- FRED: 읽기 실패 ({e})")
    try:
        rg = json.loads((ROOT / "knowledge-base/market/regime.json").read_text(encoding="utf-8"))
        lines.append(f"- 레짐 판정({rg.get('date')}): {rg.get('summary_ko')}")
    except Exception as e:
        lines.append(f"- 레짐: 읽기 실패 ({e})")
    return "\n".join(lines)


def cmd_spec(args):
    plan = load_plan(args[0])
    rows, notes = [], []
    for it in plan["items"]:
        d = OUT_ROOT / f"analysis/{it['folder']}/data.json"
        if not d.exists():
            rows.append(f"| {it['ticker']} | {it['folder']} | (수집 실패 — 제외) | - | - |")
            continue
        j = json.loads(d.read_text(encoding="utf-8"))
        r = j.get("recent") or {}
        got = [k for k in ("calendar", "eps_trend", "eps_revisions", "earnings_history", "rating_changes", "headlines") if k in r]
        rows.append(f"| {it['ticker']} | {it['folder']} | {j.get('quote_type')} · {j.get('industry') or (j.get('etf') or {}).get('category') or '-'} "
                    f"| {j['meta']['price_as_of']} | {', '.join(got) or '없음'} |")
        for n in j.get("artifact_notes") or []:
            notes.append(f"- {it['ticker']}: {n}")
    text = SPEC_TEMPLATE.read_text(encoding="utf-8")
    text = (text.replace("{{RUN}}", plan["run"]).replace("{{DATE}}", plan["date"])
            .replace("{{THRESHOLD}}", str(plan["threshold"]))
            .replace("{{TARGET_TABLE}}", "\n".join(rows))
            .replace("{{MACRO_BLOCK}}", macro_block())
            .replace("{{ARTIFACT_NOTES}}", "\n".join(notes) or "- 없음"))
    out = OUT_ROOT / plan["spec"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"스펙 작성: {plan['spec']} ({len(plan['items'])}종)")


# ───────────────────────────── render ─────────────────────────────

CANON = ["경제적 해자", "성장성", "수익성", "재무 건전성", "밸류에이션",
         "모멘텀·기술", "리스크(하방)", "산업·경쟁 지위", "경영·자본배분", "매크로 적합성"]


def _fix_score(s):
    try:
        s = float(s)
    except Exception:
        return 0.0
    if s > 10:  # 0~100 으로 잘못 쓴 값
        s = round(s / 10, 1)
    return min(max(s, 0.0), 10.0)


def _parse_cap(v):
    """시가총액 문자열("$1.79T", "₩74.6조") → 숫자."""
    if v is None or isinstance(v, (int, float)):
        return v
    m = re.search(r"([0-9][0-9,\.]*)\s*([TBM조억]?)", str(v))
    if not m:
        return v
    try:
        num = float(m.group(1).replace(",", ""))
    except Exception:
        return v
    return num * {"T": 1e12, "B": 1e9, "M": 1e6, "조": 1e12, "억": 1e8, "": 1.0}[m.group(2)]


def _num(v):
    """가격 문자열("$130.005", "1,034") → float."""
    if v is None or isinstance(v, (int, float)):
        return v
    m = re.search(r"-?[0-9][0-9,]*\.?[0-9]*", str(v))
    try:
        return float(m.group(0).replace(",", "")) if m else None
    except Exception:
        return None


def normalize(data, date):
    """분석가가 쓴 _report_data.json 의 형식 편차를 report_template 이 기대하는 형태로 맞춘다(멱등)."""
    if "market_cap" in data:
        data["market_cap"] = _parse_cap(data.get("market_cap"))
    for k in ("current_price", "low52", "high52", "atr", "stop_loss", "target_price"):
        if k in data:
            data[k] = _num(data.get(k))
    items, fixed = data.get("scorecard_items") or [], []
    if isinstance(items, dict):
        fixed = [[str(n), _fix_score(s)] for n, s in items.items()]
    else:
        for idx, it in enumerate(items):
            canon = CANON[idx] if idx < len(CANON) else f"항목{idx + 1}"
            if isinstance(it, dict):
                fixed.append([str(it.get("name") or it.get("label") or canon), _fix_score(it.get("score"))])
            elif isinstance(it, (list, tuple)) and len(it) >= 2:
                fixed.append([str(it[0]), _fix_score(it[1])])
            elif isinstance(it, (int, float, str)):
                fixed.append([canon, _fix_score(it)])
    if fixed:
        data["scorecard_items"] = fixed
    try:
        data["score"] = int(round(float(data.get("score"))))
    except Exception:
        pass
    for sec in data.get("custom_sections", []) or []:
        if isinstance(sec, dict) and not sec.get("content") and sec.get("body"):
            sec["content"] = sec["body"]
    data["date"] = date
    ek = data.get("extra_kpis") or []
    if ek:
        if isinstance(ek, dict):
            data["extra_kpis"] = [[str(k), str(v)] for k, v in ek.items()]
        else:
            data["extra_kpis"] = [
                [str(it.get("label") or it.get("name") or ""), str(it.get("value") or it.get("val") or "")]
                if isinstance(it, dict) else [str(it[0]), str(it[1])]
                for it in ek if isinstance(it, dict) or (isinstance(it, (list, tuple)) and len(it) >= 2)]
    for r in data.get("risks", []) or []:
        if isinstance(r, dict):
            for k, dv in (("level", "중간"), ("impact", "—"), ("desc", ""), ("name", "")):
                r.setdefault(k, dv)
    th = data.get("thesis")
    if th is not None and not isinstance(th, dict):
        data["thesis"] = {"claim": str(th)}
    return data


def parse_scorecards(paths):
    """timeline 을 만드는 실제 파서(web/scripts/lib/scorecard_parser.mjs)로 scorecard.md 를 읽는다."""
    import subprocess
    uri = (ROOT / "web/scripts/lib/scorecard_parser.mjs").as_uri()
    js = (f'import {{ parseScorecard }} from "{uri}"; import {{ readFileSync }} from "fs"; const o = {{}};'
          'for (const p of process.argv.slice(1)) { try { o[p] = parseScorecard(readFileSync(p, "utf8")); } catch (e) { o[p] = null; } }'
          'console.log(JSON.stringify(o));')
    try:
        r = subprocess.run(["node", "--input-type=module", "-e", js, "--", *paths],
                           capture_output=True, text=True, timeout=60)
        return json.loads(r.stdout)
    except Exception as e:
        print(f"  (scorecard 파서 점검 생략: {e})")
        return {}


def check_outputs(it, data, html_path, parsed, date):
    """timeline·화면에서 조용히 깨지는 형식 문제를 미리 잡는다. 반환: 경고 목록."""
    warns = []
    sc = OUT_ROOT / f"analysis/{it['folder']}/scorecard.md"
    if not sc.exists():
        warns.append("scorecard.md 없음 → timeline 에 이 회차가 빈 값으로 들어감")
    elif parsed.get(str(sc)):
        ps = parsed[str(sc)]
        if ps.get("score") is None:
            warns.append("파서가 종합 점수를 못 읽음 — `**종합 점수: N / 100**` 형식 필요")
        elif ps["score"] != data.get("score"):
            warns.append(f"점수 불일치: scorecard {ps['score']} vs _report_data {data.get('score')}")
        if ps.get("grade") not in GRADES:
            warns.append(f"파서가 읽은 등급 '{ps.get('grade')}' 이 5단계 밖 — `**투자등급: …**` 줄 확인")
        elif ps["grade"] != data.get("grade"):
            warns.append(f"등급 불일치: scorecard {ps['grade']} vs _report_data {data.get('grade')}")
        tp, want = ps.get("target_price"), data.get("target_price")
        if tp is None:
            warns.append("파서가 목표주가를 못 읽음 — `- **목표주가: $N**` (통화기호 필수) 형식 필요")
        elif want and abs(tp - want) / want > 0.005:
            warns.append(f"목표주가 불일치: 파서 {tp} vs _report_data {want} (다른 숫자를 먼저 읽었을 수 있음)")
        if ps.get("stop_loss") is None:
            warns.append("파서가 손절가를 못 읽음 — `- 손절가: $N` 형식 필요")
        if ps.get("analysis_date") != date:
            warns.append(f"분석일 {ps.get('analysis_date')} ≠ 회차 날짜 {date} — 맨 위에 `분석일: {date}` 줄 필요 (timeline 날짜가 어긋남)")
    if data.get("grade") not in GRADES:
        warns.append(f"_report_data grade '{data.get('grade')}' 이 5단계 밖")
    elif isinstance(data.get("score"), int) and data["grade"] != grade_for(data["score"]):
        warns.append(f"등급 '{data['grade']}' 이 구간표와 다름 — {data['score']}점은 '{grade_for(data['score'])}' (두 파일의 등급을 고칠 것)")
    for sec in data.get("custom_sections", []) or []:
        if isinstance(sec, dict) and re.search(r"^\s*\|.*\|\s*$", str(sec.get("content") or ""), re.M):
            warns.append(f"custom_sections '{sec.get('title')}' 에 마크다운 표 → 화면에 | 문자 그대로 노출")
    if re.search(r"[\$₩]\s?nan\b", Path(html_path).read_text(encoding="utf-8")):
        warns.append("HTML 에 nan 가격 표기")
    return warns


def cmd_render(args):
    sys.path.insert(0, str(ROOT))
    from report_template import generate_report
    plan = load_plan(args[0])
    (OUT_ROOT / "reports").mkdir(parents=True, exist_ok=True)
    ok, fail, warned = [], [], 0
    items = pick_items(plan, args[1:])
    parsed = parse_scorecards([str(OUT_ROOT / f"analysis/{it['folder']}/scorecard.md") for it in items
                               if (OUT_ROOT / f"analysis/{it['folder']}/scorecard.md").exists()])
    for it in items:
        tk = it["ticker"]
        rd = OUT_ROOT / f"analysis/{it['folder']}/_report_data.json"
        if not rd.exists():
            print(f"  X {tk}: _report_data.json 없음 ({rd})")
            fail.append(tk)
            continue
        try:
            data = normalize(json.loads(rd.read_text(encoding="utf-8")), plan["date"])
            out = OUT_ROOT / it["report"]
            generate_report(data, str(out))
            print(f"[{tk}] OK -> {it['report']} ({out.stat().st_size:,} bytes) "
                  f"score={data.get('score')} grade={data.get('grade')} tp={data.get('target_price')}")
            for w in check_outputs(it, data, out, parsed, plan["date"]):
                print(f"     ⚠️ {tk}: {w}")
                warned += 1
            ok.append(tk)
        except Exception as e:
            import traceback
            print(f"  X {tk}: EXC {e}")
            traceback.print_exc()
            fail.append(tk)
    print(f"\n=== 리포트 생성 — 성공 {len(ok)} / 실패 {len(fail)} / 경고 {warned}건 ===")
    if fail:
        print("실패:", ", ".join(fail))
        sys.exit(1)


if __name__ == "__main__":
    cmds = {"plan": cmd_plan, "collect": cmd_collect, "spec": cmd_spec, "render": cmd_render}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds or (sys.argv[1] != "plan" and len(sys.argv) < 3):
        sys.exit(__doc__)
    cmds[sys.argv[1]](sys.argv[2:])
