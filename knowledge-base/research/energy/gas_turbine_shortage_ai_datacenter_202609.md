---
title: "가스터빈 공급난 — AI DC 전력의 근시일 최대 병목: 대형 터빈 리드타임 5~7년·신규 가스발전 원가 3배($800→$2,600~2,800/kW)·2030~31년 터빈 +75%·GE Vernova 수주 46→83GW"
sector: energy
topic: gas_turbine_shortage_ai_datacenter
date_published: 2026-03
date_collected: 2026-09-05
last_updated: 2027-01-02
source_type: Journal
source: "Engineering (CAE, Vol.58 Iss.3, Mitch Leslie) + OilPrice(Tsvetana Paraskova) 종합"
url: https://www.engineering.org.cn/engi/EN/10.1016/j.eng.2026.02.014
citation: "📄 [Journal] Engineering Vol.58(3) / Leslie (2026-03) — 'Gas Turbine Shortage Could Derail Data Center Expansion'"
verify_note: "[verify 2027-01-02] 10/03 UNREACHABLE 해소 — engineering.org.cn 페이지 ALIVE, 메타데이터 전부 일치(Mitch Leslie, Engineering 2026 Vol.58(3) pp.3–5, 온라인 2026-03-31, DOI 10.1016/j.eng.2026.02.014). 전문은 로그인 필요(PAYWALL). 주의: 페이지 Change History 에 'This article has been retracted' 및 Correction 문구가 노출되나 철회일·정정일·Retraction Notice DOI 가 모두 공란 — 출판사 템플릿 잔존 문구 가능성. 철회 여부 미확정 → 인용 시 OilPrice(2026-02-04) 병기 권장, 다음 회차 출판사 공지로 재확인."
key_finding: "AI DC 전력의 근시일(2026~2031) 최대 병목은 SMR/원전이 아니라 가스터빈 공급난. 대형 가스터빈(M501JAC 등) 대기 시간이 최대 7년·평균 ~5년(과거 1~3년)으로 급증. 신규 가스발전 원가가 $800/kW(2021)→$2,600~2,800/kW(현재)로 3배 이상, 2030~31년 가동분 터빈 가격은 +75%. Combined-cycle 리드타임 3.5년(2023)→5년(2025), 원가 +49%(2023 대비). 수주는 폭증 — GE Vernova 계약잔고 46GW→83GW(1년), Siemens Energy 판매 100→194기(2024→2025). Wood Mackenzie 세계 제조 캐파 60~70GW/년 vs 수주 ~110GW. DC 전력은 미 전력의 6.7~12.0%(2028E, 2018년 1.8%). 병목 대응으로 석탄 유지·재생 전환 지연 가능(정책 함의)."
---

# 가스터빈 공급난 — AI 데이터센터 전력의 근시일 최대 병목 (Engineering·OilPrice, 2026)

> 성숙 energy 섹터 L2 보강분(2026-09). 기존 L2(`dc_power_iea_electricity`·`nrc_part53_smr`·`doe_loan_5_10`·`triso_x`·`oklo`·`smr_commercialization`)는 원자력/SMR 이라는 **중장기(2028~) 전력 공급** 관점 — 본 요약은 **근시일(2026~2031) 가스 브리지 전력의 공급망 병목**을 추가한다. AI DC 가동을 실제로 제약하는 것은 원전 인허가가 아니라 가스터빈 리드타임·원가라는 상반된 병목 서사.

## 핵심 발견 (5건)

- **대형 터빈 리드타임 5~7년으로 급증**: 대형 가스터빈(예: M501JAC) 대기 시간이 최대 7년, 평균 ~~5년으로 확대 — 과거 1~~3년 대비 급증. 원문 인용 _"wait times for large turbines like the M501JAC have ballooned to as many as seven years, with the average now around five years."_ (📄 [Journal] Engineering Vol.58(3), 2026-03). Combined-cycle 플랜트 기준으로도 리드타임 3.5년(2023)→5년(2025)(📄 [Think Tank] OilPrice, 2026-02).
- **신규 가스발전 원가 3배 + 터빈 가격 +75%**: 신규 가스발전 원가가 $800/kW(2021)→$2,600~~2,800/kW(현재)로 3배 이상 상승. 2030~~31년 가동 플랜트용 가스터빈 가격은 +75%(📄 [Journal] Engineering Vol.58(3), 2026-03). 터빈 원가만 2023 대비 +49%(📄 [Think Tank] OilPrice, 2026-02). LCOE 급등 → 가스 브리지의 경제성 자체가 흔들리는 국면.
- **수주 폭증 = OEM 프라이싱 파워**: GE Vernova 계약잔고가 46GW→83GW(1년 내), 다수 물량 2027년 이후 인도. Siemens Energy 가스터빈 판매 100기(2024)→194기(2025), 미 제조 확대에 $1B 투자. 미국 건설중 29GW(1년 2배)·사전건설 159GW+(1년 4배)(📄 [Think Tank] OilPrice, 2026-02).
- **제조 캐파 구조적 부족**: Wood Mackenzie — 세계 가스터빈 제조 캐파 60~70GW/년 vs 수주 ~110GW 로 공급이 수요에 구조적 미달. 14개 주요 미 유틸의 약정 캐파에도 크게 못 미침. 대응으로 GE Vernova 생산 +35%, Mitsubishi Power 2배 증설 계획(📄 [Think Tank] OilPrice + 📄 [Journal] Engineering Vol.58(3), 2026).
- **DC 전력 비중 급팽창 + 정책 함의**: DC 전력 소비가 미 전력의 6.7~~12.0%(2028E)로, 2018년 1.8%에서 급증(2018~~2023 2배 이상). 가스터빈 병목이 심할수록 석탄 발전 유지·재생에너지 전환 지연을 강제할 수 있고, 역으로 풍력·태양광의 상대 경제성을 높일 수 있음(📄 [Journal] Engineering Vol.58(3), 2026-03).

## 데이터·근거

| 항목                    | 데이터                            | 출처                                                |
| ----------------------- | --------------------------------- | --------------------------------------------------- |
| 대형 터빈 리드타임      | 최대 7년·평균 ~~5년 (과거 1~~3년) | 📄 [Journal] Engineering Vol.58(3) (2026-03)        |
| Combined-cycle 리드타임 | 3.5년(2023) → 5년(2025)           | 📄 [Think Tank] OilPrice (2026-02)                  |
| 신규 가스발전 원가      | $800/kW(2021) → $2,600~2,800/kW   | 📄 [Journal] Engineering Vol.58(3) (2026-03)        |
| 2030~31 터빈 가격       | +75%                              | 📄 [Journal] Engineering Vol.58(3) (2026-03)        |
| 터빈 원가 상승          | +49% (2023 대비)                  | 📄 [Think Tank] OilPrice (2026-02)                  |
| GE Vernova 수주잔고     | 46GW → 83GW (1년)                 | 📄 [Filing] GE Vernova 실적(OilPrice 인용, 2026-02) |
| Siemens Energy 판매     | 100기(2024) → 194기(2025)         | 📄 [Think Tank] OilPrice (2026-02)                  |
| 세계 제조 캐파 vs 수주  | 60~70GW/년 vs ~110GW              | 📄 [Think Tank] OilPrice(Wood Mackenzie) (2026-02)  |
| 제조 증설               | GE Vernova +35% / Mitsubishi 2배  | 📄 [Journal] Engineering Vol.58(3) (2026-03)        |
| DC 전력 비중(미국)      | 6.7~12.0%(2028E), 1.8%(2018)      | 📄 [Journal] Engineering Vol.58(3) (2026-03)        |

## 분석가 활용 가이드 — Bull / Bear / Contrarian

- **Bull case (가스 OEM 프라이싱 파워 + 원전 상대매력↑)**: 리드타임 5~7년·제조 캐파 부족은 GE Vernova·Siemens Energy·Mitsubishi Power 등 터빈 OEM 에 다년 수주잔고와 프라이싱 파워를 부여 — 가스발전 밸류체인·24/7 무중단 전력 프리미엄 수혜. 신규 가스발전 원가 3배·리드타임 7년은 역설적으로 원자력/SMR(CEG·VST·SMR·OKLO·BWXT)과 재생+저장의 상대 경제성을 높여 기존 원전 L2 thesis 를 보강.
- **Bear case (전력 병목이 AI capex 실현을 지연)**: 터빈 병목이 DC 가동 스케줄을 지연시키면 하이퍼스케일러 capex 의 실제 전력화가 밀려 반도체·HBM·DC 인프라 수요 실현이 지연 — capex 슈퍼사이클 하방 리스크. 가스발전 LCOE 3배는 AI 전력비 구조를 악화시켜 DC 입지·수익성 압박.
- **Contrarian (가스 브리지 서사의 취약성)**: '가스가 AI 전력의 브리지'라는 컨센서스는 7년 리드타임·원가 3배 앞에서 흔들림 — 브리지가 놓이기 전에 SMR/원전·재생+저장이 경제성을 역전할 수 있음. 반대로 GE Vernova +35%·Mitsubishi 2배 증설이 2028~30 병목을 예상보다 빠르게 완화하면 수주잔고 프리미엄과 원전 상대매력 서사가 동시에 약화되는 양면 리스크.

## 한계

- Engineering(중국공정원 CAE 학술지, Vol.58 Iss.3, 2026-03-31, Mitch Leslie)은 peer-reviewed 매체이나 본 기사는 산업 동향 종합(뉴스형) 성격 — 수치는 원 인용(GE Vernova 실적콜·Wood Mackenzie)과 교차 확인 권장. OilPrice(2026-02-04, Tsvetana Paraskova)는 industry 매체.
- GE Vernova 46→83GW·Siemens 100→194기는 기업 실적 발표(1차) 를 OilPrice 가 인용한 것으로, 원 실적콜 딥페치는 미수행.
- IEA 'Key Questions on Energy and AI'(온사이트 가스발전 30~70% 오버빌드 필요)는 기존 L2 `iea_key_questions_energy_ai_202605` 에서 별도 정리 — 본 세션 재페치 미수행이므로 정량 인용 시 해당 L2/원문 참조.
- 무력화 조건: 제조 캐파 증설(GE +35%, MHI 2배)이 2028~30 병목을 완화하면 리드타임·프라이싱 파워 서사 약화. AI DC 수요 둔화 시 사전건설 159GW+ 파이프라인 수주 취소 리스크.

## 인용 (Citation)

📄 [Journal] Engineering (CAE) Vol.58 Iss.3 / Mitch Leslie (2026-03) — "Gas Turbine Shortage Could Derail Data Center Expansion" (DOI 10.1016/j.eng.2026.02.014) → 대형 터빈 대기 최대 7년·평균 5년, 신규 가스발전 원가 $800→$2,600~~2,800/kW(3배), 2030~~31 터빈 +75%, DC 전력 미 전력의 6.7~12.0%(2028E)

📄 [Think Tank] OilPrice / Tsvetana Paraskova (2026-02) — "U.S. Power Boom Triggers Global Gas Turbine Shortage" → Combined-cycle 리드타임 3.5→5년·원가 +49%, GE Vernova 수주 46→83GW, Siemens 100→194기, Wood Mackenzie 세계 캐파 60~70GW vs 수주 110GW, 미국 건설중 29GW·사전건설 159GW+

URL(본 세션 fetch):

- https://www.engineering.org.cn/engi/EN/10.1016/j.eng.2026.02.014 (Engineering, Vol.58 Iss.3, 2026-03-31)
- https://oilprice.com/Energy/Energy-General/US-Power-Boom-Triggers-Global-Gas-Turbine-Shortage.html (OilPrice, 2026-02-04)

관련: `knowledge-base/research/energy/_meta.md`, `dc_power_iea_electricity_202604.md`, `iea_key_questions_energy_ai_202605.md`, `smr_commercialization_datacenter_ppa_202608.md`, `knowledge-base/industry/capex.md`
