# BLIND 재분석 스펙 — 2026-12-14 (회차 20261214_7day, 임계 7일)

> 이 파일은 `python3 scripts/reanalysis_run.py spec 20261214_7day` 이 `reference/reanalysis_blind_spec.md` 에서 생성한다.
> 규칙을 바꾸려면 이 회차 파일이 아니라 reference 의 원본을 고친다.

## 대상

| 티커   | 폴더                    | 유형                                      | 가격 기준일 | 수집된 최근 변화 항목                                                           |
| ------ | ----------------------- | ----------------------------------------- | ----------- | ------------------------------------------------------------------------------- |
| 000660 | 000660_SK하이닉스_v21   | EQUITY · Semiconductors                   | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history                            |
| 000720 | 000720_현대건설_v19     | EQUITY · Engineering & Construction       | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history                            |
| 035420 | 035420_NAVER_v26        | EQUITY · Internet Content & Information   | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history                            |
| 052690 | 052690_한전기술_v19     | EQUITY · Engineering & Construction       | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history                            |
| 066570 | 066570_LG전자_v23       | EQUITY · Consumer Electronics             | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history                            |
| AXP    | AXP_AmericanExpress_v18 | EQUITY · Credit Services                  | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history, rating_changes, headlines |
| BA     | BA_Boeing_v25           | EQUITY · Aerospace & Defense              | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history, rating_changes, headlines |
| BHP    | BHP_BHPGroup_v26        | EQUITY · Other Industrial Metals & Mining | 2026-12-11  | calendar, eps_trend, eps_revisions, rating_changes, headlines                   |
| BKNG   | BKNG_Booking_v18        | EQUITY · Travel Services                  | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history, rating_changes, headlines |
| BLK    | BLK_BlackRock_v25       | EQUITY · Asset Management                 | 2026-12-11  | calendar, eps_trend, eps_revisions, earnings_history, rating_changes, headlines |

## BLIND 원칙 (앵커링 구조적 차단)

- 분석가는 자기 종목의 **이전 버전 폴더 · 이전 `reports/*.html` 을 절대 read 하지 않는다.** 다른 종목 폴더도 읽지 않는다.
- "이전엔 X였으나" 식 비교 문장 금지 — 이전 결론을 모른다. 현재 자료로부터 독립 추론한다.
- 추가 웹 수집 금지. 아래 네 입력만 쓴다. 환각 금지, 불확실하면 confidence 를 낮춘다.

## 입력 (이 네 가지만)

1. `analysis/{폴더}/data.json` — yfinance 수치 + `recent` 블록(최근 변화).
2. `analysis/{폴더}/kb_context.md` — 이 시스템이 모은 섹터 1차 자료 발췌. 항목마다 자료 시점이 적혀 있다.
3. 아래 매크로 레짐.
4. 공개 일반지식 — **학습 시점 이후의 사건은 모른다고 전제**하고, 그 공백은 1·2로만 메운다.

### `recent` 블록 사용 규칙 (필수)

`recent` 는 지난 회차 이후 달라졌을 수 있는 정보다. 점수 근거에 수치와 함께 반영한다.

- `eps_trend` / `eps_revisions` — 이익 추정치의 방향. `chg_30d_pct` 와 상·하향 건수를 **성장성·모멘텀** 항목 근거로 인용한다.
- `earnings_history` — 최근 4개 분기 실적의 예상 대비 차이(`surprise_pct`).
- `revenue_estimate` — 매출 추정치와 성장률.
- `calendar.next_earnings_date` — 다음 실적일. 30일 이내면 전략과 리스크에 날짜를 적는다.
- `rating_changes` — 최근 90일 증권사 의견·제시가 변경. 방향과 건수로 요약한다. 개별 증권사 의견을 결론으로 삼지 않는다.
- `headlines` — **제목뿐이다.** "보도 제목 기준"으로만 언급하고, 내용을 추정해 사실처럼 쓰지 않는다. 제목만으로는 방향(호재·악재)을 판단하지 않는다 — 큰 사건으로 보이면 신뢰 구간 폭과 약한 가정에 불확실성으로만 반영한다. 제목 날짜가 가격 시점보다 늦으면 그 사실을 적는다.
- `earnings_history` 의 EPS 는 조정 기준, `quarterly_income_bn` 의 Diluted EPS 는 회계 기준이라 서로 다를 수 있다. 섞어서 계산하지 않는다.
- `unavailable` 에 적힌 항목은 없는 것이다. 지어내지 않는다. (ETF 는 추정치 항목이 원래 없고, 한국 종목은 의견 변경·헤드라인이 없다.)
- data.json 에서 null 인 값도 지어내지 않는다. 다른 값으로 역산했다면 "역산 추정"이라고 적는다. 수치끼리 맞지 않는 곳을 발견하면 `_report_data.json` 의 `artifact_notes` 에 문자열로 남긴다.
- kb_context.md 에서 "…(잘림)"으로 끝나는 항목은 잘린 뒷부분을 추측해 인용하지 않는다.

### `kb_context.md` 사용 규칙

- 출처와 시점이 적힌 사실만 인용하고, 본문에 시점을 함께 적는다 (예: "2026-10 실적 자료 기준").
- 이 종목이 직접 언급된 줄을 먼저 본다. 섹터 전반 서술을 이 종목에 그대로 적용하지 않는다.
- "최근 60일 애널리스트 리포트" 절은 외부 의견이다. 방향과 건수, 제시가 변화로 요약해 모멘텀·리스크의 근거로 쓰되 결론으로 삼지 않는다. 한국 종목은 `recent` 에 의견 변경과 헤드라인이 없으므로 이 절이 그 자리를 채운다.
- "산업 KB 제외"로 표시된 파일은 낡아서 뺀 것이다. 찾아 읽지 않는다.

## 매크로 레짐 (2026-12-14 기준 실측 — fear_greed · fred_snapshot · regime)

- CNN 공포탐욕 24.5 (extreme fear) — 전일 24.1, 1주 전 33.7, 1개월 전 35.9. 크립토 공포탐욕 7 (extreme fear). [갱신 2026-12-14T00:05]
- 미 10년물 4.93% (관측 2026-12-10, 1주 전 5.08, 1개월 전 4.98)
- 미 2년물 4.78% (관측 2026-12-10, 1주 전 4.86, 1개월 전 4.73)
- 10Y-2Y 0.14%p (관측 2026-12-11, 1주 전 0.22, 1개월 전 None)
- 연방기금금리 4.14% (관측 2026-12-10, 1주 전 3.89, 1개월 전 3.88)
- 하이일드 스프레드 3.76% (관측 2026-12-10, 1주 전 3.48, 1개월 전 3.3)
- VIX 26.23pt (관측 2026-12-10, 1주 전 18.46, 1개월 전 19.46)
- 10년 기대인플레 2.09% (관측 2026-12-11, 1주 전 2.11, 1개월 전 None)
- 레짐 판정(2026-11-29): 리스크오프 13일째 — 추세 하락(MA20 -1.4%) · VIX 23.8(중) · 10Y 4.94%(중립) · F&G 24.9 → 가중치 하락장
- 시장 국면(2026-12-13 이브닝 브리핑 기준): 12/9 FOMC 25bp 인상(4.00~4.25%)·1월 추가 인상 확률 약 80%(KB). 11월 CPI YoY 3.7%·근원 2.9%. 12/11(금) KOSPI −5.36%·Nikkei −3.76% 급락, 신호판 🔴5/🟡1, 톤 중립(신용 경계).
- 이번 주 일정: 12/15(화) 미 11월 PPI → 12/16(수) 소매판매·산업생산 → 12/17(목) 장 마감 후 마이크론 FQ1 실적(KST 12/18 06:30) → 12/18(금) BOJ 결정(KB 기재 '인상 유력', 엔 161)·미 동시만기.

같은 지표가 두 줄에 나오면 날짜가 더 최근인 값을 쓴다.

## 수집 단계에서 교정·표시된 값

- 000660: fiftyTwoWeekLow=0.0 아티팩트 → 1y 실측 513882.52 채택
- 000660: fiftyTwoWeekHigh=2987000.0 유지(1y 실측 2929631.58 확인·실제 급락)
- 000720: fiftyTwoWeekLow=0.0 아티팩트 → 1y 실측 64600.0 채택
- 000720: fiftyTwoWeekHigh=198400.0 유지(1y 실측 198400.00 확인·실제 급락)
- 035420: fiftyTwoWeekLow=0.0 아티팩트 → 1y 실측 144900.0 채택
- 052690: fiftyTwoWeekLow=0.0 아티팩트 → 1y 실측 58300.0 채택
- 052690: fiftyTwoWeekHigh=198000.0 유지(1y 실측 198000.00 확인·실제 급락)
- 066570: fiftyTwoWeekLow=0.0 아티팩트 → 1y 실측 85706.28 채택
- 066570: fiftyTwoWeekHigh=438000.0 유지(1y 실측 436794.73 확인·실제 급락)

## 산출물 (종목당 2파일, 자기 폴더 안에)

### 1. `scorecard.md`

본문(산문) + 10항목 가중표 + 아래 **필수 줄 형식**:

- 제목 바로 아래 첫 줄에 `분석일: 2026-12-14` (그대로). 이 줄보다 앞에 '기준일'이라는 단어를 쓰지 않는다 — timeline 이 그 날짜를 분석일로 읽는다. 가격 시점은 "가격 시점 YYYY-MM-DD"로 적는다.
- 가중치 고정: 경제적 해자 14 · 성장성 12 · 수익성 11 · 재무 건전성 10 · 밸류에이션 13 · 모멘텀·기술 9 · 리스크(하방) 8 · 산업·경쟁 지위 8 · 경영·자본배분 8 · 매크로 적합성 7 (합 100)
- 항목 점수는 0~10 (0.5 단위 허용). 종합 점수 = Σ(항목 점수 × 가중치) ÷ 10 을 정수로 반올림.
- `**종합 점수: {N} / 100**` (정수, 숫자 직후 ` / 100`. 합산식 `=a+b+..=X/100` 금지)
- `**투자등급: {강력매수|매수|중립|매도|강력매도}**` — **종합 점수로 정해진다. 재량으로 바꾸지 않는다** [2026-12-01 고정]:
  80~100 강력매수 · 65~79 매수 · 50~64 중립 · 35~49 매도 · 0~34 강력매도.
  결론이 구간과 어긋난다고 느끼면 등급이 아니라 항목 점수를 다시 본다. 비중축소·비중확대·보유 같은 다른 표현은 쓰지 않는다.
- `- **목표주가: {통화기호}{숫자}**` (미국주 `$` 필수, 쉼표 가능). 12개월 기준이며, 어떤 방식으로 산출했는지 본문에 적는다. 같은 줄에 계산식이나 다른 금액을 넣지 않는다.
- `- 손절가: {통화기호}{숫자}` (data.json `quote.stop_loss_2atr` 사용)
- `## § Confidence Interval` (약세/기본/강세 3시나리오 — 산문)
- `## § 약한 가정 3개 (Most Fragile Assumptions)` (각 가정 + 반증 시 영향 1줄)
  위 두 제목은 파서가 읽으므로 영어가 섞인 그대로 쓴다 (영어 제목 금지의 예외).
- `## § 최근 변화` — **파일 맨 끝에** 둔다. `recent` 와 `kb_context.md` 에서 판단에 영향을 준 사실 3~6개를 수치·날짜와 함께 산문 또는 글머리표로 적는다. 표 금지.
  이 절에서는 '목표가·등급·손절·종합 점수'라는 단어를 쓰지 않는다(위 필수 줄을 읽는 파서가 오인한다). 증권사 수치는 "증권사 제시가", 의견은 "증권사 의견"으로 쓴다. 이 제한은 scorecard.md 에만 해당하며, `_report_data.json` 의 같은 절에는 같은 문장을 옮겨 쓰면 된다.
  `recent` 가 비어 있으면(ETF 등) kb_context.md 와 매크로 레짐에서 최근에 달라진 수치로 채운다.

### 2. `_report_data.json`

렌더용. 아래 스키마의 키와 **값 타입**을 지킨다. `<…>` 자리는 실제 값으로 바꾼다 — 숫자 자리는 따옴표 없는 숫자.

```
{
  "ticker": "<티커>",
  "name": "<한글명>(<티커>) — 재분석 v<N> (이전 비교 미포함)",
  "date": "2026-12-14",
  "asset_type": "<주식|ETF>",
  "currency": "<$|₩>",
  "score": <정수 0~100>,
  "grade": "<강력매수|매수|중립|매도|강력매도>",
  "current_price": <숫자>,
  "market_cap": "<예: $348B / ₩74.6조>",
  "per": "<예: trailing 14.2 / fwd 12.8>",
  "low52": <숫자>,
  "high52": <숫자>,
  "atr": <숫자>,
  "stop_loss": <숫자>,
  "target_price": <숫자>,
  "scorecard_items": [["경제적 해자",<0~10>],["성장성",<0~10>],["수익성",<0~10>],["재무 건전성",<0~10>],["밸류에이션",<0~10>],["모멘텀·기술",<0~10>],["리스크(하방)",<0~10>],["산업·경쟁 지위",<0~10>],["경영·자본배분",<0~10>],["매크로 적합성",<0~10>]],
  "extra_kpis": [["<라벨>","<값>"], … 4~6개],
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
    {"title":"§ 신뢰 구간","content":"약세: … / 기본: … / 강세: …"},
    {"title":"§ 약한 가정 3개 (가장 취약한 가정)","content":"1. … / 2. … / 3. …"},
    {"title":"§ 최근 변화","content":"…"}
  ],
  "artifact_notes": []
}
```

### 타입 함정 (위반 시 렌더 실패 또는 화면 깨짐)

- 가격 필드(current_price · low52 · high52 · atr · stop_loss · target_price)는 **숫자**.
- `scorecard_items` 점수는 **0~10** (0~100 아님). 최상위 `score` 만 0~100. 항목 이름과 순서는 위 그대로.
- `thesis` 는 **dict** (claim / support / falsifier).
- `custom_sections` 의 content 는 **산문** — 마크다운 표(`| … |`) 금지.
- 긴 텍스트 필드는 평문 단락으로 쓴다. `**굵게**`, 줄바꿈, 줄 머리 `- ` 글머리표는 화면에 반영되고 표·제목(`#`)은 반영되지 않는다.
- `extra_kpis` 는 `[라벨, 값]` 쌍의 리스트.
- scorecard.md 의 종합 점수와 `_report_data.json` 의 score 는 **같은 정수**. 등급·목표주가도 두 파일이 일치.
- 본문은 한국어로 쓴다 (Bull/Bear/Base, Executive Summary 같은 영어 제목 금지 — 강세/약세/기본, 핵심 요약).

## 유형별 유의

- **ETF** — `asset_type: "ETF"`. 해자 대신 상품 구조에 집중한다(추종 지수·보유 구성·비용률·분배수익률·유동성·추적). 채권 ETF 는 듀레이션과 신용 스프레드, 레버리지·인버스 ETF 는 일일 복리 효과와 변동성 손실을 다룬다. `scorecard_items` 는 ETF 맥락으로 해석하되 이름과 순서는 유지한다(경제적 해자 → 상품 규모·유동성 우위, 성장성 → 자금 유입·분배 지속성, 수익성 → 분배수익률·비용 효율). 가격 상단이 구조적으로 제한되는 상품에 과도한 상방 추정을 하지 않는다.
- **비용률·배당수익률** — data.json 의 `etf.expense_ratio_pct`, `valuation.dividendYield_pct` 는 수집 단계에서 % 단위로 맞춘 값이다. 그대로 쓴다. `etf.ytdReturn` 은 % 값이고 `etf.threeYearAvgReturn` · `etf.yield` 는 소수(0.04 = 4%)다. ETF 의 `per` 는 "해당 없음"으로 적는다.
- **적자·초소형주** — 애널리스트 평균 제시가는 커버리지가 얇으면 신뢰도가 낮다. 근거로 쓸 때 그 한계를 적고 confidence 를 낮춘다.
- **한국 종목** — 통화 `₩`, 가격은 원 단위 숫자.
