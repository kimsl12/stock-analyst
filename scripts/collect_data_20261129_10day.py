#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""재분석 데이터 수집 — 2026-11-29 (10일 임계, staock_update 슬롯, 재분석실행 10 10).
검출: timeline.json(단일 진실 소스) 10일+ 경과. 147종 중 10일+ = ANTHROPIC(비상장 standing 제외) + 11-19 코호트 10종(정확히 10일 경과). cap10 적용 → 10종 전부 처리.
구성: 미국 개별주 9 (SPGI 신용평가·SNDK 메모리·MA 결제·LLY 제약·JPM 은행·GEV 전력설비·BRKB 복합·BAC 은행·BABA 중국이커머스) + ETF 1 (JEPI 커버드콜인컴). 전부 미국 상장 → .KS/.KQ 불요.
→ 배당/52주 스케일 가드 + ETF 비용률 bps 아티팩트 가드(JEPI 적용) + KR 마지막행 NaN dropna + 52주 아티팩트 가드 내장.
★11-26(목) 추수감사절 미 정규장 휴장·11-27(금) 조기폐장 세션 종료 후 주말(일 11-29 실행) → 최신 미 종가는 11-27(금) 조기폐장 세션 반영 예상. price_as_of 는 yfinance history 마지막 바로 자동 결정.
레짐: 🔴 극단적 공포(CNN 24.9)·리스크오프·AI 디레버리징·11-27 과매도 되돌림 반등 — 상세 수치는 fred_snapshot.json·fear_greed.json 실측 참조."""
import json, os, sys, datetime
import yfinance as yf

TODAY = "2026-11-29"
RUN = "20261129_10day"
THRESHOLD = 10

# ticker -> (folder(name만), name_kr, next_v, prev_v, prev_date)
PLAN = {
    "SPGI": ("SPGlobal",                     "S&P글로벌",              16, 15, "2026-11-19"),
    "SNDK": ("Sandisk",                      "샌디스크",               25, 24, "2026-11-19"),
    "MA":   ("Mastercard",                   "마스터카드",             23, 22, "2026-11-19"),
    "LLY":  ("EliLilly",                     "일라이릴리",             24, 23, "2026-11-19"),
    "JPM":  ("JPMorgan",                     "JPM모건",                22, 21, "2026-11-19"),
    "JEPI": ("JPMorganEquityPremiumIncome",  "JPM 에퀴티 프리미엄 인컴", 17, 16, "2026-11-19"),
    "GEV":  ("GEVernova",                    "GE버노바",               22, 21, "2026-11-19"),
    "BRKB": ("BerkshireHathaway",            "버크셔해서웨이",         24, 23, "2026-11-19"),
    "BAC":  ("BankOfAmerica",                "뱅크오브아메리카",       24, 23, "2026-11-19"),
    "BABA": ("Alibaba",                      "알리바바",               24, 23, "2026-11-19"),
}

# KOSDAQ 종목 .KQ 매핑 (collect_data YF_MAP 은 6자리를 .KS 고정 → KOSDAQ 는 빈 응답)
# 이번 회차 전부 미국 상장 → .KQ 매핑 불요 (방어적 빈 dict 유지)
# BRKB yfinance 심볼은 BRK-B
YF_MAP = {"BRKB": "BRK-B"}


def yf_symbol(ticker):
    if ticker in YF_MAP:
        return YF_MAP[ticker]
    if ticker.isdigit() and len(ticker) == 6:
        return f"{ticker}.KS"
    return ticker


def calc_atr(hist, period=14):
    if hist is None or len(hist) < 2:
        return None
    h = hist.tail(period + 1)
    trs = []
    prev_close = None
    for _, row in h.iterrows():
        hi, lo, cl = row["High"], row["Low"], row["Close"]
        if hi != hi or lo != lo or cl != cl:
            continue
        if prev_close is None:
            trs.append(hi - lo)
        else:
            trs.append(max(hi - lo, abs(hi - prev_close), abs(lo - prev_close)))
        prev_close = cl
    if not trs:
        return None
    return round(sum(trs[-period:]) / min(period, len(trs)), 4)


def g(info, *keys):
    for k in keys:
        v = info.get(k)
        if v is not None:
            return v
    return None


def bn(x):
    return round(x / 1e9, 3) if x is not None else None


def _safe(df, row, col):
    try:
        v = df.loc[row, col]
        return v if v == v else None
    except Exception:
        return None


def collect(ticker):
    t = yf.Ticker(yf_symbol(ticker))
    info = t.info or {}
    hist = t.history(period="1mo")
    if hist is not None and len(hist):
        hist = hist.dropna(subset=["High", "Low", "Close"])  # KR 마지막행 NaN 제거
    price = g(info, "currentPrice", "regularMarketPrice")
    if price is None and hist is not None and len(hist):
        price = round(float(hist["Close"].iloc[-1]), 2)
    prev_close = g(info, "regularMarketPreviousClose", "previousClose")
    lo52 = g(info, "fiftyTwoWeekLow")
    hi52 = g(info, "fiftyTwoWeekHigh")
    artifact_notes = []
    if lo52 is not None and lo52 <= 0:
        artifact_notes.append(f"fiftyTwoWeekLow={lo52} 아티팩트 → null")
        lo52 = None
    if hi52 is not None and price and hi52 > price * 2.5:
        # 심층 폭락주 false-positive 가드: 1년 history min/max 교차검증 후에만 null
        try:
            h1y = t.history(period="1y")
            if h1y is not None and len(h1y):
                real_hi = float(h1y["High"].max())
                if real_hi == real_hi and real_hi > price * 2.5:
                    artifact_notes.append(f"fiftyTwoWeekHigh={hi52} 유지(1y history 실측 {real_hi:.2f} 확인·진짜 폭락)")
                else:
                    artifact_notes.append(f"fiftyTwoWeekHigh={hi52} 의심 → 1y 실측 {real_hi:.2f} 채택")
                    hi52 = round(real_hi, 2)
            else:
                artifact_notes.append(f"fiftyTwoWeekHigh={hi52} 의심(현재가 2.5배 초과·1y 확인불가) → null")
                hi52 = None
        except Exception:
            artifact_notes.append(f"fiftyTwoWeekHigh={hi52} 의심(현재가 2.5배 초과) → null")
            hi52 = None
    atr = calc_atr(hist)
    mcap = g(info, "marketCap", "totalAssets")
    ebitda = g(info, "ebitda")
    total_cash = g(info, "totalCash")
    total_debt = g(info, "totalDebt")
    ev_ebitda = None
    if mcap and ebitda and ebitda != 0:
        ev = mcap + (total_debt or 0) - (total_cash or 0)
        ev_ebitda = round(ev / ebitda, 2)
    range_pos = None
    if lo52 and hi52 and hi52 != lo52 and price:
        range_pos = round((price - lo52) / (hi52 - lo52) * 100)
    stop2 = round(price - 2 * atr, 2) if (price and atr) else None
    netdebt = None
    if total_debt is not None and total_cash is not None:
        netdebt = total_debt - total_cash

    qi = {}
    try:
        qis = t.quarterly_income_stmt
        if qis is not None and not qis.empty:
            cols = list(qis.columns)[:5]
            for c in cols:
                key = str(c)[:10]
                def pick(row):
                    try:
                        val = qis.loc[row, c]
                        return bn(float(val)) if val == val else None
                    except Exception:
                        return None
                qi[key] = {
                    "Total Revenue": pick("Total Revenue"),
                    "Operating Income": pick("Operating Income"),
                    "Net Income": pick("Net Income"),
                    "Diluted EPS": (lambda v: round(float(v), 2) if v is not None and v == v else None)(
                        _safe(qis, "Diluted EPS", c)),
                }
    except Exception as e:
        qi = {"error": str(e)}

    dy = g(info, "dividendYield", "yield")
    div_rate = g(info, "dividendRate", "trailingAnnualDividendRate")
    dy_from_rate = round(div_rate / price * 100, 2) if (div_rate and price) else None
    if dy is not None:
        dy_pct = round(dy, 2) if dy > 1 else round(dy * 100, 2)
    else:
        dy_pct = dy_from_rate
    if dy_pct is not None and dy_from_rate is not None and dy_from_rate > 0:
        ratio = dy_pct / dy_from_rate
        if ratio > 3 or ratio < 0.33:
            artifact_notes.append(
                f"dividendYield_pct {dy_pct}→{dy_from_rate} 교정 (yfinance 스케일 괴리; dividendRate/price 실측 채택)")
            dy_pct = dy_from_rate

    quote_type = g(info, "quoteType", "typeDisp")

    # ETF 비용률: bps 아티팩트 가드 (이번 회차 ETF 없음, 방어적 유지)
    exp = g(info, "annualReportExpenseRatio", "netExpenseRatio")
    exp_pct = (round(exp * 100, 3) if (exp is not None and exp < 1) else exp)
    if exp_pct is not None and exp_pct > 1.0 and quote_type == "ETF":
        artifact_notes.append(f"expense_ratio_pct={exp_pct} 의심(>1%, bps 아티팩트 가능) → 실측 교차확인 필요")
    etf = {
        "quoteType": quote_type,
        "expense_ratio_pct": exp_pct,
        "expense_ratio_raw": exp,
        "totalAssets": g(info, "totalAssets"),
        "navPrice": g(info, "navPrice"),
        "ytdReturn": g(info, "ytdReturn"),
        "threeYearAvgReturn": g(info, "threeYearAverageReturn"),
        "category": g(info, "category"),
        "yield": g(info, "yield"),
    }

    return {
        "quote": {
            "current_price": price,
            "prev_close": prev_close,
            "fiftyTwoWeekLow": lo52,
            "fiftyTwoWeekHigh": hi52,
            "range_position_pct": range_pos,
            "marketCap": mcap,
            "sharesOutstanding": g(info, "sharesOutstanding"),
            "volume": g(info, "volume", "regularMarketVolume"),
            "atr_14": atr,
            "atr_pct": round(atr / price * 100, 2) if (atr and price) else None,
            "stop_loss_2atr": stop2,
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
            "netDebt_approx": netdebt,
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
        "etf": etf,
        "quarterly_income_bn": qi,
        "sector": g(info, "sector"),
        "industry": g(info, "industry"),
        "longName": g(info, "longName", "shortName"),
        "exchange": g(info, "exchange", "fullExchangeName"),
        "currency": g(info, "currency"),
        "quote_type": quote_type,
        "artifact_notes": artifact_notes,
        "price_date": str(hist.index[-1])[:10] if (hist is not None and len(hist)) else TODAY,
    }


def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else list(PLAN.keys())
    ok, fail = [], []
    now = datetime.datetime.now().isoformat(timespec="seconds")
    for ticker in only:
        folder, kr, nv, pv, pdate = PLAN[ticker]
        out_dir = f"analysis/{ticker}_{folder}_v{nv}"
        os.makedirs(out_dir, exist_ok=True)
        try:
            c = collect(ticker)
            if c["quote"]["current_price"] is None:
                print(f"  X {ticker}: no price")
                fail.append(ticker); continue
            out = {
                "meta": {
                    "name": c.pop("longName") or kr,
                    "ticker": ticker,
                    "name_ko": kr,
                    "exchange": c.pop("exchange"),
                    "currency": c.pop("currency") or "USD",
                    "quote_type": c.get("quote_type"),
                    "reanalysis_version": f"v{nv} (BLIND — 이전 미참조)",
                    "collected_at": now,
                    "price_as_of": c.pop("price_date"),
                    "prev_version": f"v{pv}",
                    "prev_version_date": pdate,
                    "threshold_days": THRESHOLD,
                    "session_run": RUN,
                    "data_source": "yfinance 단일계열",
                },
                **c,
            }
            with open(f"{out_dir}/data.json", "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False, indent=2)
            q = out["quote"]
            v = out["valuation"]
            an = out.get("artifact_notes") or []
            an_s = (" ARTIFACT:" + "; ".join(an)) if an else ""
            print(f"[{ticker}] OK v{nv} {out['meta']['currency']}{q['current_price']} ({out['meta']['price_as_of']}) "
                  f"type={out['meta']['quote_type']} PE={v['trailingPE']} fwdPE={v['forwardPE']} "
                  f"mcap={q['marketCap']} atr={q['atr_14']} 52L={q['fiftyTwoWeekLow']} 52H={q['fiftyTwoWeekHigh']} "
                  f"tgtMean={out['consensus']['targetMeanPrice']} divY={v['dividendYield_pct']}(rate={v['dividendYield_from_rate_pct']}) "
                  f"exp={out['etf']['expense_ratio_pct']}{an_s} -> {out_dir}/data.json")
            ok.append(ticker)
        except Exception as e:
            print(f"  X {ticker}: EXC {e}")
            fail.append(ticker)
    print(f"\n=== 수집 완료 — 성공 {len(ok)} / 실패 {len(fail)} ===")
    if fail:
        print("실패:", ", ".join(fail))


if __name__ == "__main__":
    main()
