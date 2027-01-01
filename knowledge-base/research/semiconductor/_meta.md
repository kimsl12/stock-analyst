---
sector: semiconductor
created: 2026-05-12
last_updated: 2027-01-02
status: active
related_industry_kb:
  - knowledge-base/industry/semiconductor.md
  - knowledge-base/industry/capex.md
l1_index_count: 46
l2_summary_count: 15
l3_deep_dive_count: 2
deep_dive_priority: 1
---

# Research Meta — Semiconductor (반도체)

> capex 19종 분석 시 가장 영향 큰 섹터. SK하이닉스 94.5 강력매수 (최고) + HBM 풀체인 + DC 인프라 + CHIPS 건설 모두 연결.

## 현재 thesis (research-curator weekly/monthly 갱신)

- **HBM4 양산 가시성 ↑ + 경쟁 격화**: ISSCC 2026에서 Samsung 36GB HBM4 12-Hi 3.3 TB/s·핀당 13Gb/s 양산급 시연 + SK hynix 16-Hi 48GB HBM4 11.7Gbps·2TB/s CES 첫 공개. NVIDIA Vera Rubin 타깃. SK하이닉스 단독 우위 시나리오에 Samsung이 직접 도전 — 단가 압력 vs 시장 확대 양면 변수. (L2: hbm4_samsung_isscc / hbm4_skhynix_isscc_ces)
- **시장 규모 thesis 보강**: McKinsey 4/2 — 2030년 $1.6T (CAGR 13%), 컴퓨팅·스토리지가 성장의 55%($460B). 메모리·로직 3강 (SK하이닉스·Samsung·Micron + NVIDIA·AMD·AVGO) 직접 베타. (L2: mckinsey_chip_boom_1_6t)
- **지정학 리스크 격상 (입법 단계 진입)**: 미 MATCH Act 입법 + 중국 산업망·공급망 안전 통합 법령(4월 시행) + EU 데이터센터 3배 확장 플랜(5월). 행정 명령에서 양국 법체계 격돌로 격상 — 정권 교체 후퇴 가능성 ↓. (L2: match_act_china_industrial_chain)
- **차세대 메모리 아키텍처 학술 신호**: arXiv:2511.12286 Sangam — Chiplet-DRAM-PIM + CXL이 LLM 추론에서 H100 대비 디코딩 10.3×·쿼리지연 4.22×. GPU 단일 의존 thesis에 학술 도전 (2028~2030 양산 가능성). (L2: sangam_chiplet_pim_cxl)
- **파운드리·장비 측 capex 실측 확인(2026-10 Q3 실적) — L2 승격**: TSMC Q3 2026 매출 US$46.72B(+41.2% YoY)·GM 66.4%·웨이퍼 첨단 7nm이하 79%(2nm 8%)·Q4 가이던스 US$52.3~54.3B(분기 첫 $50B+) + ASML Q3 2026 매출 €11.7B·GM 57.5%·CEO "2027·2028 공급으로 수요 미충족, 일부 고객 2029~2030 발주 희망, 2028 +30% 캐파 이상 증설 검토". AI capex 슈퍼사이클이 전공정(TSMC 가동률)·장비(ASML EUV 리드타임)까지 2030년 가시성으로 확장. (L2: foundry_equipment_q3_2026_capex)
- **메모리 슈퍼사이클 Q3 2026 실적 확정 — SK하이닉스·삼성 사상 최대(규모 이례적, 예비·비감사)**: SK하이닉스 분기 매출 첫 100조원 돌파(규모 이례적) + HBM4 가 4Q26 HBM3E 추월 + '캐파 2029까지 약정·2027~2028 50%+ 장기계약·공급부족 2030까지' + ~100조원 주주환원. 삼성 영업이익 +782.5% YoY 사상 최대(DS가 전사 OP의 ~99%) + HBM4 매출 기여 개시·HBM 출하 +50% QoQ·Vera Rubin 수요, 그러나 파운드리 적자 지속·DX 적자 확대 + **사상 최대 실적에도 주가 -2.42%(가격·마진 지속성 의구심)**. 메모리 3강 lock-in 가시성 3년+ 로 확장되나, '사상 최대 실적 vs 주가 하락' 디버전스가 피크 경고 신호. 단, 예비·비감사 + 규모가 역사적 상식 상회 → 공식 IR 대조 필수. (L2: skhynix_q3_2026_memory_supercycle / samsung_q3_2026_memory_foundry)

- **수요 정점 vs 가격 변곡 디버전스(2026-11~12) — L2 승격**: NVIDIA Q3 FY27 매출 $115.8B(+103%)·데이터센터 $107.6B·Vera Rubin NVL72 '사상 최빠른 램프'·Q4 $130.0B±3%(추가 1주) — 단 Q4 총이익률 가이던스 71~72%(Q3 74.8%)로 하향 + 임시 CEO 체제. 같은 달 TrendForce(11-27)는 통상 DRAM 상승폭 2027 축소→2H27 보합→1Q28 전 품목 하락을 기본 시나리오로 공식화(약세 4Q27), 중국 CSP 2027 발주 축소로 2027 DRAM 매출 $1.15T 하향. Marvell(12-01) 데이터센터 84%·FY28 재상향·Lumentum 전량 주식 인수로 이익 풀이 메모리→광 인터커넥트로 이동하는 신호. (L2: nvidia_q3_fy27_vera_rubin_ramp / memory_contract_price_peak_2027 / marvell_q3_fy27_lumentum_optics)
- **수출통제 축 확장 — 칩 선적 → 클라우드 원격접근·파운드리**: BIS IFR(91 Fed. Reg. 74970, 2026-11-19 시행) — 중국계 대상 1,200만 TPP 초과 데이터센터 전 세계 라이선스·파운드리/OSAT 데이터센터칩 추정(승인 IC 설계사 마감 12-31)·동남아 4국+브라질 추가·AI Diffusion Rule 폐지. 2027-01-10 미·중 휴전 만료·02-17 전환기 종료가 다음 분기점. (L2: bis_remote_access_rule)

## Key Uncertainties (지속 추적)

본 섹션은 **분석 에이전트가 카드 만들 때 우선 참조** 하는 목록.

- HBM4 양산 시점 (2027 Q1 vs 2028 H1)
- 마이크론 HBM3E/HBM4 진입 시 마진 침식 폭 (NBER 메모리 사이클 연구 기준)
- CHIPS Act 보조금 진행률 + 정부 변동 시 후퇴 확률
- TSMC 미국 팹 양산 일정 (2026 vs 2027) + 한국·일본 보조금 경쟁
- AI 추론 ASIC (Trainium/MTIA/TPU) 점유율 vs NVIDIA GPU 점유율 변화
- China memory (CXMT, YMTC) 양산 캐파 진전

## 카탈리스트 캘린더 (분기 단위)

| 분기    | 이벤트                               | 출처 유형  |
| ------- | ------------------------------------ | ---------- |
| 2026 Q2 | ISSCC paper digest 후속 양산 일정    | Conference |
| 2026 Q3 | Hot Chips 신규 ASIC 발표             | Conference |
| 2026 Q4 | IEDM device manufacturing 진전       | Conference |
| 2026 H2 | 미국 정부 CHIPS Act 2차 disbursement | Policy     |
| 2027 Q1 | HBM4 양산 시작 (가정)                | Filing     |

## L1 인덱스 카운트 (현재)

- 학술: 6
- 씽크탱크: 2
- 컨퍼런스/백서·산업: 17
- 규제: 3

## L2 월간 요약 목록 (최신 → 과거)

- 2026-12 `nvidia_q3_fy27_vera_rubin_ramp_202612.md` — NVIDIA Q3 FY27: 매출 $115.8B(+103%)·데이터센터 $107.6B(+110%)·Vera Rubin NVL72 출하·Q4 $130.0B±3%(추가 1주)·총이익률 71~72%로 하향·임시 CEO Kress (IR 1차)
- 2026-12 `memory_contract_price_peak_2027_202612.md` — TrendForce(11-25/27): 통상 DRAM 상승폭 2027 축소→2H27 보합→1Q28 전 품목 하락(약세 4Q27), 2027 DRAM 매출 $1.15T(+69%)·NAND $419.3B 하향, 중국 CSP 2027 발주 축소
- 2026-12 `marvell_q3_fy27_lumentum_optics_202612.md` — Marvell Q3 FY27: 매출 $3.155B(+52%)·데이터센터 $2.650B(+75%·84%)·Q4 $3.900B±5%·FY28 재상향·Lumentum 전량 주식 인수 S-4(2027년 말 종결 목표) (IR 1차)
- 2026-12 `bis_remote_access_rule_202612.md` — BIS IFR 'Addressing Remote Access to Advanced Semiconductors'(2026-11-19 시행): 1,200만 TPP 데이터센터 라이선스·파운드리/OSAT 추정·5개국 추가·AI Diffusion Rule 폐지 (Mayer Brown 해설)
- 2026-11 `foundry_equipment_q3_2026_capex_202611.md` — 파운드리·장비 Q3 2026: TSMC 매출 US$46.72B(+41.2% YoY)·GM 66.4%·Q4 첫 $52B+·선단 ≤7nm 79%(2nm 8%) + ASML 분기 €11.7B·GM 57.5%·"2027·2028 공급으로 수요 미충족, 일부 고객 2029~2030 발주 희망, 2028 +30% 이상 증설 검토" (SEC 6-K 1차 공시)
- 2026-11 `skhynix_q3_2026_memory_supercycle_202611.md` — SK하이닉스 Q3 2026 예비: 분기 매출 첫 100조원 돌파(규모 이례적, 비감사) + HBM4 4Q26 HBM3E 추월 + 캐파 2029까지 약정·2027~2028 50%+ LTA·공급부족 2030까지 + ~100조원 주주환원 (000660)
- 2026-11 `samsung_q3_2026_memory_foundry_202611.md` — 삼성 Q3 2026 예비: 영업이익 +782.5% YoY 사상 최대(DS가 OP ~99%)·HBM4 기여 개시·HBM 출하 +50% QoQ·Vera Rubin, 그러나 파운드리 적자 지속·DX 적자 확대 + 사상 최대 실적에도 주가 -2.42%(지속성 의구심) (005930)
- 2026-09 `hotchips_2026_memory_wall_202609.md` — Hot Chips 2026(HC38) 메모리 월 정량화(컴퓨트 ~3×/2년 vs HBM 대역폭 <2×) + 하이브리드 본딩 필수화·base die 선단 로직 전환 + 커스텀 ASIC 대량 등장(TPUv8·OpenAI Jalapeño 9개월·Rubin+Vera·MAIA200·Meta·Groq·Cerebras) + d-Matrix 3D-DRAM tensor engine 통합
- 2026-08 `hbm4_massproduction_dram_supercycle_202608.md` — HBM4 2026-02 양산 개시(2048비트·2+TB/s·64GB) + 서버 DRAM +60~70%·장기계약 거부 + Stargate 월 90만 웨이퍼·$720억 증분 + SK Hynix 용인 600조원($410B) capex
- 2026-06 `vlsi_symposium_2026_3d_memory_202606.md` — VLSI Symposium 2026 'memory is the bottleneck' + 3D Memory(Flash·HBM) 포커스 세션 + Micron 기조
- 2026-05 `hbm4_samsung_isscc_202605.md` — Samsung 36GB HBM4 12-Hi 3.3 TB/s (ISSCC 2026)
- 2026-05 `hbm4_skhynix_isscc_ces_202605.md` — SK hynix 48GB HBM4 16-Hi + SOCAMM2 + LPDDR6 (CES 2026 + ISSCC 2026)
- 2026-04 `mckinsey_chip_boom_1_6t_202604.md` — McKinsey 2030년 $1.6T (CAGR 13%)
- 2026-04 `match_act_china_industrial_chain_202604.md` — MATCH Act + 중국 산업망 법령
- 2026-04 `sangam_chiplet_pim_cxl_202604.md` — arXiv Sangam Chiplet-PIM-CXL LLM 추론

## L3 분기 Deep Dive 이력

- 2026 Q2 (2026-05-12) — `reports/research/semiconductor_2026Q2.html`
  - 핵심: HBM4 양산 가시화 + 시장 $1.6T + 지정학 다자 통제 + Chiplet-PIM 장기 도전
  - L2 5건 통합 + capex.md + semiconductor.md 교차
  - 인용 17건 (Conference 5 / Policy 6 / Think Tank 1 / Preprint 1 / White Paper 2 / Filing·WP 2)
  - debate-card 4건 / contrarian-card 3건 / 트래킹 지표 10개 / 종목 매트릭스 10종
  - 길이 ~53KB
- (미발행) `reports/research/semiconductor_2026Q3.html` — Q3 판 미발행, Q4 판에 통합 회고
- 2026 Q4 (2027-01-02) — `reports/research/semiconductor_2026Q4.html` — 회고형(Q3·Q4 통합): 메모리 정점 논쟁·Vera Rubin 램프와 마진 변곡·이익 풀 인터커넥트 이동·BIS 원격접근 규칙 / L2 10건 + L1 7건 교차 / 인용 24건 / debate 6·contrarian 3·트래킹 10·매트릭스 10행 / 약 82KB

## 분석 에이전트 활용 가이드

분석 에이전트가 본 섹터 L2 요약 인용 시:

- HBM 관련 종목 (000660 SK하이닉스, 005930 삼성전자, MU 마이크론) → HBM4·마진 사이클 L2 우선
- 장비 종목 (ASML, AMAT, LRCX, KLAC) → CHIPS Act 진행 + 한국·일본 보조금 정책 L2
- ASIC/GPU 종목 (NVDA, AVGO, MRVL, AMD) → Hot Chips + arXiv cs.AR L2
- 메모리 컨트롤러 (KIOXIA, WDC) → arXiv cs.AR + 마진 사이클 L2

## 관련 KB 교차 참조

- `knowledge-base/industry/semiconductor.md` — 산업 thesis 베이스
- `knowledge-base/industry/capex.md` — CapEx 트래커 (하이퍼스케일러 $775~830B)
- `knowledge-base/macro/supply_chain.md` — 공급망 재편 + CHIPS Act
- `knowledge-base/macro/tech_breakthrough.md` — 기술 단계 판정
