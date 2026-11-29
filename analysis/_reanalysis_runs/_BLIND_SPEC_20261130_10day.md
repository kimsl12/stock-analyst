# BLIND 재분석 스펙 — 2026-11-30 (10일 임계, staock_update 슬롯, /재분석실행 10 10)

## 대상 (11-20 코호트, 정확히 10일 경과 · ANTHROPIC 비상장 standing 제외)

| 티커 | 폴더                                   | next_v | prev_v(미참조) | 타입                           |
| ---- | -------------------------------------- | ------ | -------------- | ------------------------------ |
| MRK  | MRK_Merck_v23                          | 23     | 22             | 주식(제약·백신)                |
| MLSS | MLSS_MilestoneScientific_v23           | 23     | 22             | 주식(마이크로캡 의료기기·페니) |
| MLM  | MLM_MartinMarietta_v18                 | 18     | 17             | 주식(골재·건자재)              |
| META | META_Meta_v24                          | 24     | 23             | 주식(소셜·AI 플랫폼)           |
| LRCX | LRCX_LamResearch_v22                   | 22     | 21             | 주식(반도체 전공정 장비)       |
| LQD  | LQD_iSharesInvestmentGradeCorpBond_v17 | 17     | 16             | ETF(투자등급 회사채·채권)      |

## BLIND 원칙 (앵커링 구조적 차단)

- 분석가는 자기 종목의 **이전 버전 폴더(v{prev}) · 이전 reports/\*.html 을 절대 read 금지.**
- 입력은 (1) 자기 폴더 `data.json` (yfinance 중앙수집·아티팩트 교정 완료) + (2) 아래 매크로 레짐 + (3) 공개 일반지식.
- "이전엔 X였으나" 식 비교 문장 금지 — 이전 모름. 현재 데이터로부터 독립 추론.
- WebSearch 미바인딩 슬롯 — 추가 웹수집 금지, data.json·일반지식만. 환각 금지, 불확실은 confidence 하향.

## 매크로 레짐 (2026-11-30 00:05 KST 실측, fred_snapshot·fear_greed)

- 오늘은 **월요일(11-30) 미 정규장 개장 전** — 미 최신 종가는 **11-27(금) 조기폐장 세션**(추수감사절 11-26 목 휴장·11-27 금 반일장). data.json `price_as_of`=2026-11-27.
- **CNN 공포탐욕 24.9 (극단적 공포)** — 전일(금 종가) 15.6, 1주 전 18.6, 1개월 전 32.9. 11-27(금) 과매도 되돌림 반등으로 심리 소폭 개선(15.6→24.9), 그러나 여전히 극단 공포권.
- 10Y 4.85% (1주 전 5.07%↓), 2Y 4.61% (1주 전 4.80%↓) — 금리 완화(불 스티프닝). 10Y-2Y +0.25(정상화 유지). VIX 26.8.
- Fed Funds 3.88% 동결(매파적 동결 — 공포에도 인하 안 함). 12/9 FOMC 임박. **인하 전제 금지.**
- 크립토 공포탐욕 11 (극단 공포). 리스크오프 전반, 과매도 되돌림 초기 단계.
- 서사: AI capex 디레버리징 2막 — 11-28(금) 블프 반일장 반등(S&P +1.60%·SOX +4.69%)은 과매도 되돌림 성격(바닥 미확정·HY 3.77% 미축소·BTC $60K 재하회·근원PCE 재가속). 성장주·고멀티플 이탈 vs 방어/가치 회전 기조. 금리 하락은 채권·듀레이션 우호.

## 산출물 (종목당 2파일, 폴더 안에)

1. `scorecard.md` — 본문(산문) + 10항목 가중표 + 아래 **필수 라인 포맷**:
   - 가중치 고정(앵커링·분산 방지): 경제적 해자 14 · 성장성 12 · 수익성 11 · 재무 건전성 10 · 밸류에이션 13 · 모멘텀·기술 9 · 리스크(하방) 8 · 산업·경쟁 지위 8 · 경영·자본배분 8 · 매크로 적합성 7 (합 100)
   - `**종합 점수: {N} / 100**` (정수, 숫자 직후 ` / 100`. 합산식 `=a+b+..=X/100` 금지)
   - `**투자등급: {강력매수|매수|중립|매도|강력매도}**` (enum 밖 금지. 비중축소/비중확대류 → 최근접 tier)
   - `- **목표주가: {통화기호}{숫자}**` (미국주 `$` 필수·쉼표 OK)
   - `- 손절가: {통화기호}{숫자}` (data.json quote.stop_loss_2atr 사용)
   - `## § Confidence Interval` (Bear/Base/Bull 3시나리오 — 산문)
   - `## § 약한 가정 3개 (Most Fragile Assumptions)` (각 가정 + 반증 시 영향 1줄)

2. `_report_data.json` — 렌더용. 아래 **정확 스키마**(값 타입 엄수):

```json
{
  "ticker": "MRK",
  "name": "머크(MRK) — 재분석 v23 (이전 비교 미포함)",
  "date": "2026-11-30",
  "asset_type": "주식",
  "currency": "$",
  "score": 68,
  "grade": "매수",
  "current_price": 141.32,
  "market_cap": "$348B",
  "per": "trailing 142.7 / fwd 15.8",
  "low52": 96.06,
  "high52": 156.92,
  "atr": 4.03,
  "stop_loss": 133.26,
  "target_price": 160,
  "scorecard_items": [["경제적 해자",9],["성장성",6],["수익성",8],["재무 건전성",8],["밸류에이션",8],["모멘텀·기술",6],["리스크(하방)",7],["산업·경쟁 지위",8],["경영·자본배분",7],["매크로 적합성",7]],
  "extra_kpis": [["배당수익률","2.49%"],["베타","..."],["ROE","..."],["EV/EBITDA","..."],["PEG","..."],["잉여현금흐름(TTM)","..."]],
  "executive_summary": "…",
  "company_overview": "…",
  "moat_rating": "넓음(Wide)/보통(Narrow)/없음 …",
  "moat_details": "…",
  "financial_analysis": "…",
  "valuation": "…",
  "momentum": "…",
  "business_analysis": "…",
  "risk_summary": "…",
  "strategy": "…",
  "risks": [{"name":"…","level":"높음/중간/낮음","impact":"…","desc":"…"}, … 4~5개],
  "thesis": {"claim":"…","support":"…","falsifier":"…"},
  "custom_sections": [
    {"title":"§ Confidence Interval","content":"Bear: … / Base: … / Bull: …"},
    {"title":"§ 약한 가정 3개 (Most Fragile Assumptions)","content":"1. … / 2. … / 3. …"}
  ],
  "artifact_notes": []
}
```

### 타입 함정 (메모리 기반 — 위반 시 렌더 크래시)

- 가격 필드(current_price·low52·high52·atr·stop_loss·target_price)는 **숫자**(따옴표 금지).
- `scorecard_items` 점수는 **0~10** (0~100 아님). top-level `score`만 0~100. CANON 이름/순서 엄수.
- `thesis` 는 **dict** (claim/support/falsifier). 문자열로 쓰면 크래시.
- `custom_sections` CI·약한가정은 **산문** (마크다운 표 `| … |` 금지 — HTML 리터럴 파이프 노출).
- `extra_kpis` 는 `[label,value]` pair 리스트.
- scorecard.md 종합점수와 _report_data.json score 는 **동일 정수**. 등급·목표가도 두 파일 일치.

### MLSS (마이크로캡 페니주) 특례

- MLSS 는 시총 $20.8M 마이크로캡·주가 $0.23 페니주·적자(fwdPE 음수)·52주 저점($0.22) 근접. 유동성/상장폐지/희석 리스크 중심.
- data.json 52H=0.58 은 1y 실측 확인된 진짜 폭락(아티팩트 아님). 밸류에이션·재무 건전성 매우 낮게 평가. 매크로 극단 공포에서 투기 마이크로캡은 추가 하방 노출.
- 목표가는 애널리스트 tgtMean($1.25)이 소수 커버·고변동 특성상 신뢰도 낮음을 명시(confidence 하향). 과도한 상방 추정 금지.

### LQD (채권 ETF) 특례

- LQD 는 투자등급 회사채 ETF. `asset_type: "ETF"`. moat 대신 **듀레이션·신용 스프레드·분배수익률·비용률·추적**에 집중.
- data.json `etf.expense_ratio_pct`=14.0 은 **bps 아티팩트** (실제 순보수율 **0.14%**). 본문·KPI 에 0.14% 사용. `artifact_notes` 에 보정 사실 기록.
- 분배수익률 ≈4.85%(yield). 현재가 $104, 52주 저점 $101.2 근접(금리 고점 영향), 금리 완화 국면(10Y 5.07→4.85%)에서 듀레이션 수혜 기대 vs HY 스프레드 미축소 신용 리스크.
- 목표가는 채권 ETF 특성상 가격 상단 제한 — 과도한 상방 금지. scorecard_items 는 ETF 맥락으로 해석(경제적 해자→상품 규모/유동성 우위, 성장성→AUM/분배 지속성, 수익성→분배수익률 등). CANON 이름/순서 유지.
