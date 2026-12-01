#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""브리핑의 '채점 가능한 판단'을 추천 로그에 기록한다.

    python3 scripts/log_calls.py analysis/briefing/lead_morning_20261202.md

lead 파일 끝에 아래 블록이 있어야 한다. 한 줄 = 판단 하나 (1~3개).

    <!-- calls:begin -->
    | 대상 | 방향 | 시간축 | 확신 | 근거 |
    | --- | --- | --- | --- | --- |
    | SMH | Bear | 단기 | 중간 | 반등은 과매도 되돌림 — 200일선 회복 전 추격 금지 |
    <!-- calls:end -->

- 대상: 가격이 조회되는 티커 하나 (미국 티커·ETF, 한국 6자리, BTC/ETH/SOL/XRP). 금리·환율·시나리오 판단은
  대신 움직일 상품으로 적는다 (금리 상승 → TLT Bear, 원화 약세 → EWY Bear 등).
- 방향: Bull / Bear.  시간축: 단기(30일) / 중기(90일) / 장기(180일).  확신: 높음 / 중간 / 낮음.
- 판단이 없는 날은 블록 대신 `<!-- calls:none 사유 -->` 한 줄을 둔다.

knowledge-db/performance/2026_recommendations.md 에 append 한다(같은 날짜·모듈·티커는 건너뜀).
scripts/score_recommendations.py 가 이 행들을 제안일 종가 대비로 채점한다.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "knowledge-db/performance/2026_recommendations.md"
TOKENS = {"BTC": "BTC-USD", "ETH": "ETH-USD", "SOL": "SOL-USD", "XRP": "XRP-USD"}
HORIZONS = ("단기", "중기", "장기")
CONFIDENCE = ("높음", "중간", "낮음")


def lookup(ticker):
    """(카테고리, 표시명) 또는 None(가격 조회 불가)."""
    import yfinance as yf
    if ticker in TOKENS:
        syms = [TOKENS[ticker]]
    elif ticker.isdigit():
        syms = [f"{ticker}.KS", f"{ticker}.KQ"]
    else:
        syms = [ticker]
    for s in syms:
        try:
            t = yf.Ticker(s)
            if not len(t.history(period="5d").dropna(subset=["Close"])):
                continue
            info = t.info or {}
        except Exception:
            continue
        qt = info.get("quoteType")
        cat = "토큰" if ticker in TOKENS else "ETF" if qt == "ETF" else "종목"
        return cat, (info.get("shortName") or info.get("longName") or "").strip()
    return None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    lead = Path(sys.argv[1])
    m = re.match(r"lead_([a-z_]+)_(\d{4})(\d{2})(\d{2})\.md$", lead.name)
    if not m or not lead.exists():
        sys.exit(f"lead 파일을 찾을 수 없거나 이름이 lead_{{모듈}}_{{YYYYMMDD}}.md 가 아님: {lead}")
    file_module, date = m.group(1), f"{m.group(2)}-{m.group(3)}-{m.group(4)}"
    module = {"global_intelligence": "global"}.get(file_module, file_module)  # 로그의 기존 모듈 이름에 맞춤
    text = lead.read_text(encoding="utf-8")

    none = re.search(r"<!--\s*calls:none\s*(.*?)-->", text, re.S)
    block = re.search(r"<!--\s*calls:begin\s*-->(.*?)<!--\s*calls:end\s*-->", text, re.S)
    if not block:
        if none:
            print(f"판단 없음으로 표시됨 ({none.group(1).strip() or '사유 미기재'}) — 기록할 행 없음")
            return
        sys.exit("calls 블록이 없다. lead 끝에 <!-- calls:begin --> 표를 넣거나, 판단이 없으면 <!-- calls:none 사유 --> 를 둔다.")

    rows, errors = [], []
    for line in block.group(1).splitlines():
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cols) < 5 or cols[0] in ("대상", "") or set(cols[0]) <= set("-: "):
            continue
        ticker = cols[0].strip("*` ").split()[0].upper()
        direction, horizon, conf, why = cols[1], cols[2], cols[3], " ".join(cols[4:]).replace("|", "/")
        if not re.fullmatch(r"[A-Z]{1,5}|\d{6}", ticker):
            errors.append(f"'{cols[0]}': 대상은 티커 하나여야 한다")
        elif direction not in ("Bull", "Bear"):
            errors.append(f"{ticker}: 방향 '{direction}' — Bull 또는 Bear")
        elif horizon not in HORIZONS:
            errors.append(f"{ticker}: 시간축 '{horizon}' — {'/'.join(HORIZONS)}")
        elif conf not in CONFIDENCE:
            errors.append(f"{ticker}: 확신 '{conf}' — {'/'.join(CONFIDENCE)}")
        elif not why:
            errors.append(f"{ticker}: 근거가 비어 있다")
        else:
            rows.append((ticker, direction, horizon, conf, why))
    if not rows and not errors:
        errors.append("calls 블록에 행이 없다 (판단이 없으면 calls:none 을 쓴다)")

    log_text = LOG.read_text(encoding="utf-8")
    existing = {(c[0], c[1], c[3].split()[0]) for c in
                ([x.strip() for x in ln.strip().strip("|").split("|")] for ln in log_text.splitlines()
                 if re.match(r"^\|\s*\d{4}-\d{2}-\d{2}\s*\|", ln)) if len(c) >= 4 and c[3]}
    out, skipped = [], 0
    for ticker, direction, horizon, conf, why in rows:
        if (date, module, ticker) in existing:
            skipped += 1
            continue
        found = lookup(ticker)
        if not found:
            errors.append(f"{ticker}: 가격이 조회되지 않는다 — 채점할 수 없는 대상")
            continue
        cat, name = found
        target = f"{ticker} ({name})" if name else ticker
        out.append(f"| {date} | {module} | {cat} | {target} | {direction} | {horizon} | {conf} | {why} "
                   f"| reports/briefing/{file_module}_{date.replace('-', '')}.html | 진행중 |")
    if errors:
        print("고칠 것:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    if out:
        LOG.write_text(log_text.rstrip("\n") + "\n" + "\n".join(out) + "\n", encoding="utf-8")
    print(f"추천 로그 기록 {len(out)}행" + (f" (이미 있음 {skipped}행)" if skipped else ""))
    for r in out:
        print("  " + r[:150])


if __name__ == "__main__":
    main()
