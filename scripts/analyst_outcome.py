#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""애널리스트 리포트 사후평가 — 가격 판정은 스크립트가, 논리 판정은 에이전트가 맡는다.

    python3 scripts/analyst_outcome.py price [--dry-run]       # 평가 시점이 된 항목을 가격으로 일괄 판정
    python3 scripts/analyst_outcome.py batch --n 8 --size 25   # 논리 판정용 묶음 파일 생성
    python3 scripts/analyst_outcome.py apply                   # 에이전트가 쓴 결과 파일 반영

평가 시점 (analyst-scraper.md 와 같은 기준):
    12M → 발행 182일 뒤, 6M → 91일 뒤, EOY → 남은 기간의 절반(3개월 이하면 30일), 기간 없음 → 30일 뒤
    만료: 12M 365일, 6M 182일, EOY 연말. 기간 표기가 없어도 목표가가 있으면 12개월로 본다(증권사 관행), 없으면 90일.

가격 판정 규칙 (hit):
    목표가 있음   도달 = 목표가 방향으로 간 거리의 80% 이상(발행 후 고가·저가 기준). 목표가가 주가 ±2% 안이면 현재가가 목표가 ±5%.
                  도달 → True (확정) / 만료까지 미도달 → False (확정)
                  만료 전 반대 방향으로 10% 이상 → False (잠정 — 매주 다시 계산) / 그 밖 → None (진행 중)
    목표가 없음   의견 방향으로 +10% 이상 → True, 반대로 10% 이상 → False, 그 밖 → None (만료 전까지 잠정)
    error_pct = |현재가 − 목표가| / 목표가 × 100
목표가가 발행 시점 주가의 0.3~3배를 벗어나면 단위·액면분할 불일치로 보고 판정하지 않는다.

에이전트가 이미 평가한 항목은 건드리지 않는다. 스크립트 판정분 중 확정되지 않은 것은 7일 뒤 다시 계산한다.
"""
import datetime as dt
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyst_lib import ITEMS_DIR, render_summary_html, write_meta  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EVAL_DIR = ROOT / "analysis/_analyst_eval"  # 묶음·결과 파일 (로컬 전용)
DEFERRED = EVAL_DIR / "deferred.json"  # 판정을 미룬 항목 {id: 날짜 | "na"} — 날짜는 30일 뒤 다시 뽑고, "na" 는 다시 뽑지 않는다
# 리포트에 확인할 논거 자체가 없는 경우(의견·목표가 변경만 인용한 기사 등) — 논리 판정 대상이 아니다
NO_THESIS = re.compile(r"^논거 없음|원문에[^.]{0,40}(논거|근거)[^.]{0,20}(없|명시되지|제시되지|밝히지)")
THESIS = ("logic_chain_correct", "logic_chain_partial", "logic_chain_incorrect")
BULL = {"buy", "strong buy", "outperform", "overweight", "add", "accumulate", "positive", "매수", "강력매수", "비중확대"}
BEAR = {"sell", "strong sell", "underperform", "underweight", "reduce", "negative", "매도", "비중축소"}
NEUTRAL = {"hold", "neutral", "equal weight", "equal-weight", "market perform", "sector perform", "sector weight",
           "in-line", "중립", "보유"}
ALIAS = {"SP500": "^GSPC", "S&P500": "^GSPC", "S&P 500": "^GSPC", "SPX": "^GSPC", "NDX": "^NDX", "NASDAQ100": "^NDX",
         "NASDAQ": "^IXIC", "DJIA": "^DJI", "DOW": "^DJI", "RUSSELL2000": "^RUT", "KOSPI": "^KS11", "KOSDAQ": "^KQ11",
         "NIKKEI": "^N225", "BTC": "BTC-USD", "ETH": "ETH-USD", "SOL": "SOL-USD", "GOLD": "GC=F", "WTI": "CL=F"}


def load_items():
    for p in sorted(ITEMS_DIR.glob("*/meta.json")):
        try:
            yield p.parent, json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue


def timing(meta, today):
    """(경과일, 평가 가능 여부, 기간 만료 여부)"""
    try:
        d = dt.date.fromisoformat(str(meta.get("date"))[:10])
    except Exception:
        return None, False, False
    age = (today - d).days
    period = str(meta.get("period") or "").strip()
    if period in ("12M", "12개월"):
        need, full = 182, 365
    elif period == "6M":
        need, full = 91, 182
    elif period == "EOY":
        full = max((dt.date(d.year, 12, 31) - d).days, 30)
        need = 30 if full <= 92 else full // 2
    else:
        need, full = 30, (365 if num(meta.get("target_price")) is not None else 90)
    return age, age >= need, age >= full


def candidates(meta):
    t = str(meta.get("target") or "").strip().upper()
    kind = meta.get("target_kind")
    if kind not in ("stock", "etf") and t in ALIAS:  # DOW(다우 주식회사) 같은 종목 티커와 지수 이름 구분
        return [ALIAS[t]]
    if kind in ("macro", "sector", "theme", "index"):
        return []
    if re.fullmatch(r"\d{6}", t):
        return [f"{t}.KS", f"{t}.KQ"]
    if re.fullmatch(r"[A-Z]{1,5}([.\-][A-Z])?", t):
        return [t.replace(".", "-")]
    return []


def num(v):
    if isinstance(v, (int, float)):
        return float(v)
    m = re.search(r"-?[0-9][0-9,]*\.?[0-9]*", str(v or ""))
    try:
        return float(m.group(0).replace(",", "")) if m else None
    except Exception:
        return None


def stance_of(meta, base, target):
    r = str(meta.get("rating") or "").strip().lower()
    if r in BULL:
        return "강세"
    if r in BEAR:
        return "약세"
    if r in NEUTRAL:
        return "중립"
    if target and base:
        return "강세" if target >= base * 1.05 else "약세" if target <= base * 0.95 else "중립"
    return None


def fetch_history(symbols, start):
    import yfinance as yf

    def one(sym):
        try:
            df = yf.Ticker(sym).history(start=start.isoformat(), auto_adjust=False)
            return sym, (df.dropna(subset=["Close"]) if df is not None and len(df) else None)
        except Exception:
            return sym, None
    with ThreadPoolExecutor(max_workers=6) as ex:
        return dict(ex.map(one, sorted(symbols)))


def price_outcome(meta, df, today, age, expired):
    """가격만으로 만든 outcome dict. 판정 불가면 None."""
    pub = dt.date.fromisoformat(str(meta["date"])[:10])
    days = [ts.date() for ts in df.index]
    before = [i for i, d in enumerate(days) if d <= pub]
    after = [i for i, d in enumerate(days) if d > pub]
    if not after:
        return None
    bi = before[-1] if before else after[0]
    base, actual = float(df["Close"].iloc[bi]), float(df["Close"].iloc[-1])
    hi, lo = float(df["High"].iloc[after].max()), float(df["Low"].iloc[after].min())
    ret = (actual / base - 1) * 100
    nd = 0 if actual >= 1000 else 2
    f = lambda x: f"{x:,.{nd}f}"  # noqa: E731

    target = num(meta.get("target_price"))
    if target is not None and not (0.3 <= target / base <= 3.0):
        return {"evaluated_at": today.isoformat(), "actual_price": round(actual, nd), "hit": None, "error_pct": None,
                "thesis_validity": None, "method": "price_auto",
                "notes": f"[자동 가격 판정] 목표가 {f(target)} 가 발행 시점 주가 {f(base)} 의 0.3~3배를 벗어남 — "
                         "통화 단위 또는 액면분할 불일치로 보고 적중 판정을 하지 않음.",
                "price": {"base_price": round(base, nd), "base_date": days[bi].isoformat(), "target_price": target}}
    stance = stance_of(meta, base, target)
    if stance is None:
        return None

    hit, why, reached, progress = None, "", False, None
    if target is not None:
        up, down = target > base * 1.02, target < base * 0.98
        if up or down:
            best = (hi if up else lo)
            reached = (best - base) / (target - base) >= 0.8
            progress = round((actual - base) / (target - base) * 100)
        else:
            reached = abs(actual - target) / target <= 0.05
        if reached:
            hit, why = True, "목표가 도달(목표까지 거리의 80% 이상)" if (up or down) else "목표가 ±5% 유지"
        elif expired:
            hit, why = False, "기간 만료까지 목표가 미도달"
        elif (up and ret <= -10) or (down and ret >= 10):
            hit, why = False, "목표가 반대 방향으로 10% 이상 (만료 전 — 잠정)"
        else:
            why = "진행 중"
    else:
        signed = ret if stance == "강세" else -ret if stance == "약세" else None
        if signed is None:
            why = "중립 의견·목표가 없음 — 가격으로 판정하지 않음"
        elif signed >= 10:
            hit, why = True, "의견 방향으로 10% 이상" + ("" if expired else " (만료 전 — 잠정)")
        elif signed <= -10:
            hit, why = False, "의견 반대 방향으로 10% 이상" + ("" if expired else " (만료 전 — 잠정)")
        else:
            why = "진행 중"
    note = (f"[자동 가격 판정] 발행 {age}일 경과(기간 {meta.get('period') or '없음'}, {stance} 의견). "
            f"발행 시점 {f(base)} → {days[-1].isoformat()} {f(actual)} ({ret:+.1f}%). ")
    if target is not None:
        note += f"목표가 {f(target)}" + (f" 대비 진행률 {progress}%" if progress is not None else "") + ", "
    note += f"발행 후 고가 {f(hi)}·저가 {f(lo)}. 판정: {why}."
    return {"evaluated_at": today.isoformat(), "actual_price": round(actual, nd), "hit": hit,
            "error_pct": round(abs(actual - target) / target * 100, 1) if target else None,
            "thesis_validity": None, "notes": note, "method": "price_auto",
            "price": {"base_price": round(base, nd), "base_date": days[bi].isoformat(), "actual_date": days[-1].isoformat(),
                      "return_pct": round(ret, 1), "target_price": target, "progress_pct": progress,
                      "high": round(hi, nd), "low": round(lo, nd), "reached": reached, "stance": stance,
                      "final": bool(reached or expired)}}


def save(item_dir, meta):
    write_meta(item_dir, meta)
    render_summary_html(item_dir, meta)


def rebuild_index():
    subprocess.run([sys.executable, str(ROOT / "scripts/build_analyst_index.py")], check=False)


def cmd_price(args):
    dry = "--dry-run" in args  # 저장 없이 판정 결과만 출력
    today = dt.date.today()
    todo, earliest = [], today
    for item_dir, meta in load_items():
        oc = meta.get("outcome")
        if isinstance(oc, dict) and oc:
            auto = str(oc.get("method") or "").startswith("price_auto")
            fresh = (today - dt.date.fromisoformat(str(oc.get("evaluated_at") or "1970-01-01")[:10])).days < 7
            if not auto or (oc.get("price") or {}).get("final") or fresh:
                continue  # 에이전트 평가분·확정분·최근 계산분은 그대로 둔다
        age, due, expired = timing(meta, today)
        cands = candidates(meta)
        if not due or not cands:
            continue
        todo.append((item_dir, meta, cands, age, expired))
        earliest = min(earliest, dt.date.fromisoformat(str(meta["date"])[:10]))
    if not todo:
        print("가격 판정 대상 없음")
        return
    hist = fetch_history({s for _, _, c, _, _ in todo for s in c}, earliest - dt.timedelta(days=10))
    done, skipped, tally = 0, 0, {"적중": 0, "미적중": 0, "진행 중": 0}
    for item_dir, meta, cands, age, expired in todo:
        df = next((hist[s] for s in cands if hist.get(s) is not None), None)
        oc = price_outcome(meta, df, today, age, expired) if df is not None else None
        if oc is None:
            skipped += 1
            continue
        prev = meta.get("outcome") if isinstance(meta.get("outcome"), dict) else {}
        if prev.get("thesis_validity"):  # 에이전트가 덧붙인 논리 판정은 유지
            oc.update(thesis_validity=prev["thesis_validity"], thesis_notes=prev.get("thesis_notes"), method="price_auto+thesis")
            if prev.get("thesis_notes"):
                oc["notes"] += "\n" + prev["thesis_notes"]
        if dry:
            print(f"  {item_dir.name[:46]:46} hit={str(oc['hit']):5} err={oc['error_pct']} | {oc['notes'][:150]}")
        else:
            meta["outcome"] = oc
            save(item_dir, meta)
        done += 1
        tally["적중" if oc["hit"] is True else "미적중" if oc["hit"] is False else "진행 중"] += 1
    if not dry:
        rebuild_index()
    print(f"가격 판정 {done}건 (적중 {tally['적중']} / 미적중 {tally['미적중']} / 진행 중 {tally['진행 중']}) · 가격 없음·판정 불가 {skipped}건")


def load_deferred():
    try:
        return json.loads(DEFERRED.read_text(encoding="utf-8"))
    except Exception:
        return {}


def cmd_batch(args):
    n = int(args[args.index("--n") + 1]) if "--n" in args else 8
    size = int(args[args.index("--size") + 1]) if "--size" in args else 25
    today = dt.date.today()
    deferred = {k for k, v in load_deferred().items() if v == "na" or (today - dt.date.fromisoformat(v)).days < 30}
    universe = {json.loads(p.read_text(encoding="utf-8")).get("ticker") for p in (ROOT / "analysis/_history").glob("*_timeline.json")}
    pool = []
    for item_dir, meta in load_items():
        oc = meta.get("outcome") if isinstance(meta.get("outcome"), dict) else None
        if oc and (oc.get("thesis_validity") or not str(oc.get("method") or "").startswith("price_auto")):
            continue
        age, due, _ = timing(meta, today)
        if not due or item_dir.name in deferred:
            continue
        pool.append(((0 if str(meta.get("target")) in universe else 1, str(meta.get("date"))), {
            "id": item_dir.name, "date": meta.get("date"), "age_days": age, "source": meta.get("source_full") or meta.get("source"),
            "analyst": meta.get("analyst"), "target": meta.get("target"), "target_name": meta.get("target_name"),
            "target_kind": meta.get("target_kind"), "title": meta.get("title"), "rating": meta.get("rating"),
            "target_price": meta.get("target_price"), "period": meta.get("period"),
            "summary_bullets": meta.get("summary_bullets"),
            "price_result": ({"hit": oc.get("hit"), "notes": oc.get("notes")} if oc else None)}))
    pool.sort(key=lambda x: x[0])
    picked = [it for _, it in pool[: n * size]]
    # 가격 판정이 있는 항목과 없는 항목을 따로 묶는다 (없는 쪽은 hit 도 에이전트가 판정).
    # 웹검색은 양쪽 모두 항목당 1회꼴로 허용 — 검색 없이 판정하면 논리 판정이 주가 결과를 따라간다 [2026-12-01 사용자 결정]
    groups = [[it for it in picked if it["price_result"]], [it for it in picked if not it["price_result"]]]
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    stamp = today.strftime("%Y%m%d")
    for old in EVAL_DIR.glob(f"batch_{stamp}_*.json"):
        old.unlink()
    files, k = [], 0
    for gi, group in enumerate(groups):
        for i in range(0, len(group), size):
            k += 1
            p = EVAL_DIR / f"batch_{stamp}_{k}.json"
            p.write_text(json.dumps({"result_file": f"analysis/_analyst_eval/result_{stamp}_{k}.json",
                                     "web_search_budget": 25,
                                     "items": group[i:i + size]}, ensure_ascii=False, indent=1), encoding="utf-8")
            files.append(p)
    print(f"논리 판정 대기 {len(pool)}건 중 {len(picked)}건을 {len(files)}개 묶음으로 만듦")
    for p in files:
        print(f"  {p.relative_to(ROOT)}")


def cmd_apply(args):
    today = dt.date.today()
    files = [Path(a) for a in args] or sorted(p for p in EVAL_DIR.glob("result_*.json") if ".applied" not in p.name)
    done, bad, held = 0, [], load_deferred()
    held_before = len(held)
    for fp in files:
        try:
            results = json.loads(fp.read_text(encoding="utf-8"))
        except Exception as e:
            bad.append(f"{fp.name}: JSON 읽기 실패 ({e})")
            continue
        for item_id, r in results.items():
            item_dir = ITEMS_DIR / item_id
            if not (item_dir / "meta.json").exists() or not isinstance(r, dict):
                bad.append(f"{item_id}: 항목 없음")
                continue
            tv, notes = r.get("thesis_validity"), str(r.get("notes") or "").strip()
            if tv is None or "근거 부족" in notes or NO_THESIS.search(notes):  # 점수에 넣지 않는다
                held[item_id] = "na" if NO_THESIS.search(notes) else today.isoformat()
                continue
            if tv not in THESIS or not notes:
                bad.append(f"{item_id}: thesis_validity '{tv}' 또는 notes 누락")
                continue
            meta = json.loads((item_dir / "meta.json").read_text(encoding="utf-8"))
            oc = meta.get("outcome") if isinstance(meta.get("outcome"), dict) else None
            if oc and str(oc.get("method") or "").startswith("price_auto"):
                base_note = str(oc.get("notes") or "").split("\n")[0]
                oc.update(thesis_validity=tv, thesis_notes=notes, notes=base_note + "\n" + notes, method="price_auto+thesis")
            elif oc:
                continue  # 이미 에이전트가 평가한 항목
            else:
                hit = r.get("hit") if r.get("hit") in (True, False, None, "partial") else None
                oc = {"evaluated_at": today.isoformat(), "actual_price": None, "hit": hit, "error_pct": None,
                      "thesis_validity": tv, "notes": notes, "method": "agent"}
            meta["outcome"] = oc
            save(item_dir, meta)
            done += 1
        fp.rename(fp.with_suffix(".applied.json"))
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    DEFERRED.write_text(json.dumps(held, ensure_ascii=False, indent=1), encoding="utf-8")
    rebuild_index()
    na = sum(1 for v in held.values() if v == "na")
    print(f"논리 판정 반영 {done}건 · 보류 누계 {len(held)}건(이번 {len(held) - held_before}건, 그중 논거 없음 누계 {na}건)"
          + (f" · 반영 못 한 것 {len(bad)}건" if bad else ""))
    for b in bad[:20]:
        print(f"  - {b}")


if __name__ == "__main__":
    cmds = {"price": cmd_price, "batch": cmd_batch, "apply": cmd_apply}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    cmds[sys.argv[1]](sys.argv[2:])
