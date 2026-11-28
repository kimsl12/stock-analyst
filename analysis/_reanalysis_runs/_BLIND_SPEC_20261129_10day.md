# BLIND 재분석 스펙 — 2026-11-29 (10일 임계, staock_update 슬롯, /재분석실행 10 10)

## 대상 (11-19 코호트, 정확히 10일 경과 · ANTHROPIC 비상장 standing 제외)

| 티커 | 폴더                                 | next_v | prev_v(미참조) | 타입                         |
| ---- | ------------------------------------ | ------ | -------------- | ---------------------------- |
| SPGI | SPGI_SPGlobal_v16                    | 16     | 15             | 주식(신용평가·지수)          |
| SNDK | SNDK_Sandisk_v25                     | 25     | 24             | 주식(NAND 메모리)            |
| MA   | MA_Mastercard_v23                    | 23     | 22             | 주식(결제 네트워크)          |
| LLY  | LLY_EliLilly_v24                     | 24     | 23             | 주식(제약·GLP-1)             |
| JPM  | JPM_JPMorgan_v22                     | 22     | 21             | 주식(대형은행)               |
| JEPI | JEPI_JPMorganEquityPremiumIncome_v17 | 17     | 16             | ETF(커버드콜 인컴)           |
| GEV  | GEV_GEVernova_v22                    | 22     | 21             | 주식(전력설비·그리드)        |
| BRKB | BRKB_BerkshireHathaway_v24           | 24     | 23             | 주식(복합지주)               |
| BAC  | BAC_BankOfAmerica_v24                | 24     | 23             | 주식(대형은행)               |
| BABA | BABA_Alibaba_v24                     | 24     | 23             | 주식(중국 이커머스·클라우드) |

## BLIND 원칙 (앵커링 구조적 차단)

- 분석가는 자기 종목의 **이전 버전 폴더(v{prev}) · 이전 reports/\*.html 을 절대 read 금지.**
- 입력은 (1) 자기 폴더 `data.json` (yfinance 중앙수집·아티팩트 교정 완료) + (2) 아래 매크로 레짐 + (3) 공개 일반지식.
- "이전엔 X였으나" 식 비교 문장 금지 — 이전 모름. 현재 데이터로부터 독립 추론.
- WebSearch 미바인딩 슬롯 — 추가 웹수집 금지, data.json·일반지식만. 환각 금지, 불확실은 confidence 하향.

## 매크로 레짐 (2026-11-29 00:05 KST 실측, fred_snapshot·fear_greed)

- **CNN 공포탐욕 24.9 (극단적 공포)** — 전일 종가 15.6, 1주 전 18.6, 1개월 전 32.9. 11-27(금) 과매도 되돌림 반등으로 심리 소폭 개선(15.6→24.9), 그러나 여전히 극단 공포권.
- 10Y 4.85% (1주 전 5.07%↓), 2Y 4.61% (1주 전 4.80%↓) — 금리 완화(불 스티프닝). 10Y-2Y +0.25(정상화 유지).
- Fed Funds 3.88% 동결(매파적 동결 — 공포에도 인하 안 함). 12/9 FOMC 임박. **인하 전제 금지.**
- 크립토 공포탐욕 10 (극단 공포). 리스크오프 전반, 과매도 되돌림 초기 단계.
- 서사: AI capex 디레버리징 지속 → 성장주·고멀티플 이탈·방어/가치 회전. 11-27 반등은 과매도 되돌림 성격(바닥 확정 아님·신용 HY 미확인). 추수감사절 단축주(11-26 목 휴장·11-27 금 조기폐장) 종료. **미 최신 종가는 11-27(금) 조기폐장 세션 기준** (data.json price_as_of 참조).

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
  "ticker": "SPGI",
  "name": "S&P글로벌(SPGI) — 재분석 v16 (이전 비교 미포함)",
  "date": "2026-11-29",
  "asset_type": "주식",
  "currency": "$",
  "score": 73,
  "grade": "매수",
  "current_price": 461.24,
  "market_cap": "$134B",
  "per": "trailing 27.5 / fwd 22.9",
  "low52": 361.03,
  "high52": 522.47,
  "atr": 10.11,
  "stop_loss": 441.03,
  "target_price": 520,
  "scorecard_items": [["경제적 해자",9],["성장성",7],["수익성",9],["재무 건전성",8],["밸류에이션",6],["모멘텀·기술",5],["리스크(하방)",7],["산업·경쟁 지위",9],["경영·자본배분",8],["매크로 적합성",7]],
  "extra_kpis": [["배당수익률","0.84%"],["베타","..."],["ROE","..."],["EV/EBITDA","..."],["PEG","..."],["잉여현금흐름(TTM)","..."]],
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
- `custom_sections` CI 는 **산문** (마크다운 표 `| … |` 금지 — HTML 리터럴 파이프 노출).
- `extra_kpis` 는 `[label,value]` pair 리스트.
- scorecard.md 종합점수와 _report_data.json score 는 **동일 정수**. 등급·목표가도 두 파일 일치.

### JEPI (ETF) 특례

- JEPI 는 ETF(커버드콜 인컴). `asset_type: "ETF"`. moat 대신 **전략 구조·보수율·분배수익률·NAV·추적**에 집중.
- data.json `etf.expense_ratio_pct` = 0.35(실제 순보수율, bps 아티팩트 보정 완료). `etf.yield`/`dividendYield_pct`(≈7.9%) 는 커버드콜 분배수익률.
- scorecard_items 는 ETF 맥락으로 해석(경제적 해자→상품 구조/규모 우위, 성장성→AUM/분배 지속성 등). CANON 이름/순서는 유지.
- 커버드콜 인컴 ETF 는 극단 공포·고변동 국면에서 옵션 프리미엄↑ 수혜, 단 상승장 캡 존재. 매크로 적합성 반영.
