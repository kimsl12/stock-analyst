#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""토스 엔진의 실제 보유를 algo-trading/data/algo_holdings.json 에 반영한다 (역보고).

    python3 scripts/sync_engine_holdings.py            # 반영
    python3 scripts/sync_engine_holdings.py --status   # 엔진 상태 한 줄만 출력 (watchdog 용, 파일 안 씀)

엔진은 이 파일을 쓰지 않는다 (algo_engine_handoff.md §9 미구현). 대신 엔진이 매 점검마다 저장하는
상태 파일을 읽어 같은 스키마(algo-holdings-v1)로 만든다. 엔진 코드는 건드리지 않는다.

- 엔진 상태 파일: ~/QuantTrader/engine/TossKr/state/engine_state.json (환경변수 TOSS_ENGINE_STATE 로 변경)
- engine_status: live(가동) / paused(낙폭 한도로 신규 매수 중단) / not_live(마지막 점검이 3일 넘게 지남)
- 체결(trades)은 상태 파일에 없어 직전 반영분과의 차이로 만든다. 매수는 진입가·시각이 정확하고,
  매도는 사라진 것을 확인한 시각과 직전 평가가만 안다 (체결가·사유는 엔진 기록 기준).
- 내용이 달라졌을 때만 파일을 쓴다 (generated_at = 마지막으로 내용이 바뀐 시각).
  scripts/algo_portfolio_sync.sh 가 파일 변경을 보고 커밋·배포하므로, 매번 쓰면 하루 세 번 빈 배포가 난다.
- 현금·자산 총액은 싣지 않는다 (공개 저장소).
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "algo-trading/data/algo_holdings.json"
SCORES = ROOT / "algo-trading/data/stock_scores.json"
STATE = Path(os.environ.get("TOSS_ENGINE_STATE") or Path.home() / "QuantTrader/engine/TossKr/state/engine_state.json")
KST = timezone(timedelta(hours=9))
NOT_LIVE_AFTER_DAYS = 3
TRADES_CAP = 50


def kst(dt):
    return dt.astimezone(KST).strftime("%Y-%m-%d %H:%M:%S KST")


def parse_utc(s):
    """엔진(.NET)이 쓴 UTC 시각 — 소수 자릿수가 1~7자리로 들쭉날쭉하고 Z 가 붙는다 (파이썬 3.9 는 3·6자리만 읽는다)."""
    s = s.rstrip("Z")
    if "." in s:
        head, frac = s.split(".", 1)
        s = f"{head}.{(frac + '000000')[:6]}"
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def load_state():
    if not STATE.exists():
        return None
    return json.loads(STATE.read_text(encoding="utf-8"))


def engine_status(state, now):
    checks = [parse_utc(v) for v in (state.get("LastCompletedUtc") or {}).values()]
    last = max(checks) if checks else None
    if last is None or (now - last).days >= NOT_LIVE_AFTER_DAYS:
        return "not_live", last
    return ("paused" if state.get("Suspended") else "live"), last


def last_closes(tickers):
    """보유 종목의 최근 종가. 조회 실패한 종목은 빠진다."""
    out = {}
    if not tickers:
        return out
    try:
        import yfinance as yf
    except Exception:
        return out
    for t in tickers:
        try:
            h = yf.Ticker(t).history(period="5d")["Close"].dropna()
            if len(h):
                out[t] = round(float(h.iloc[-1]), 2)
        except Exception:
            pass
    return out


def main():
    now = datetime.now(timezone.utc)
    state = load_state()
    if state is None:
        print(f"엔진 상태 파일 없음 ({STATE}) — 건너뜀")
        return 0
    status, last_check = engine_status(state, now)
    if "--status" in sys.argv:
        print(f"status={status} suspended={int(bool(state.get('Suspended')))} "
              f"last_check={kst(last_check)[:16] if last_check else '-'} positions={len(state.get('Positions') or {})}")
        return 0

    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        prev = {}
    ours = prev.get("source") == "engine_state"          # 직전 파일이 이 스크립트 산출물인가
    prev_pos = {p["ticker"]: p for p in (prev.get("positions") or [])} if ours else {}
    trades = list(prev.get("trades") or []) if ours else []

    names = {}
    try:
        names = {s["ticker"]: s.get("name") or "" for s in json.loads(SCORES.read_text(encoding="utf-8"))["stocks"]}
    except Exception:
        pass

    held = state.get("Positions") or {}
    closes = last_closes(sorted(held))
    positions = []
    for tk, p in sorted(held.items()):
        qty, entry = float(p["Quantity"]), float(p["EntryPrice"])
        price = closes.get(tk)
        if price is None and tk in prev_pos:              # 조회 실패 — 직전 값 유지 (빈 값으로 덮지 않는다)
            price = prev_pos[tk].get("current_price")
        positions.append({
            "ticker": tk,
            "name": names.get(tk, ""),
            "channel": "algo",
            "strategy_type": None,
            "qty": round(qty, 6),
            "entry_price": round(entry, 2),
            "entry_date": kst(parse_utc(p["OpenedAtUtc"]))[:10],
            "current_price": price,
            "current_value": round(qty * price, 2) if price is not None else None,
            "return_pct": round((price / entry - 1) * 100, 2) if price is not None and entry else None,
            "stop_price": round(float(p["Stop"]), 2),
            "target_price": round(float(p["TargetPrice"]), 2),
            "stop_mode": str(p.get("Mode") or "").upper() or None,
            "score_at_entry": None,
            "grace_days": p.get("GraceStartedDaysAgo"),   # 점수 이탈 유예 경과 거래일 (null = 유예 아님)
        })

    # 체결 — 직전 반영분과의 차이
    new_trades = []
    for p in positions:
        before = prev_pos.get(p["ticker"])
        if before is None or p["entry_date"] != before.get("entry_date"):
            new_trades.append({
                "executed_at": kst(parse_utc(held[p["ticker"]]["OpenedAtUtc"])),
                "ticker": p["ticker"], "name": p["name"], "action": "buy",
                "qty": p["qty"], "price": p["entry_price"],
                "reason": "데일리픽 매수", "reason_code": "ENTRY",
            })
        elif p["qty"] < before["qty"] - 1e-9:
            new_trades.append({
                "executed_at": kst(now), "ticker": p["ticker"], "name": p["name"], "action": "sell",
                "qty": round(before["qty"] - p["qty"], 6), "price": before.get("current_price"),
                "reason": "일부 매도 — 시각은 확인 시점, 가격은 직전 평가가 (체결가·사유는 엔진 기록 기준)",
                "reason_code": None,
            })
    for tk, before in prev_pos.items():
        if tk not in held:
            new_trades.append({
                "executed_at": kst(now), "ticker": tk, "name": before.get("name", ""), "action": "sell",
                "qty": before["qty"], "price": before.get("current_price"),
                "reason": "전량 매도 — 시각은 확인 시점, 가격은 직전 평가가 (체결가·사유는 엔진 기록 기준)",
                "reason_code": None,
            })
    seen = {(t["executed_at"], t["ticker"], t["action"]) for t in trades}
    trades = [t for t in new_trades if (t["executed_at"], t["ticker"], t["action"]) not in seen] + trades
    trades.sort(key=lambda t: t["executed_at"], reverse=True)

    out = {
        "schema_version": "algo-holdings-v1",
        "generated_at": kst(now),
        "engine_status": status,
        "source": "engine_state",
        "currency": "USD",
        "cash_krw": None,
        "positions": positions,
        "trades": trades[:TRADES_CAP],
    }
    same = ours and {k: v for k, v in out.items() if k != "generated_at"} == {k: v for k, v in prev.items() if k != "generated_at"}
    if same:
        print(f"변경 없음 (status={status}, 포지션 {len(positions)}건)")
        return 0
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(OUT)
    print(f"반영: status={status}, 포지션 {len(positions)}건, 새 체결 {len(new_trades)}건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
