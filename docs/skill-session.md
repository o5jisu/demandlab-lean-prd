# Skill 실행 기록

- 실행 환경: Claude 에이전트 세션(Claude Code 터미널이 아님). SKILL.md의 절차를 따라 12개 파일을 순서대로 생성했다. 터미널의 `/lean-prd` 자동 트리거는 **이 세션에서 확인하지 못했다** — 제출 전 본인 환경에서 한 번 실행해 확인할 것.
- 입력: 이미 구현된 DemandLab 저장소(읽기 전용). 사용자 반응 데이터가 없어 문제 진술은 전부 `(가정)`.
- 사용자 미응답 항목(팀·시간·예산·기간·첫 10명)은 SKILL.md 기본 가정표를 적용했다.
- 첫 검증기 실행: 사용자 규칙 `rule_no_fake_measurement`가 01의 범례 문구 `(실측: Cycle N)`를 실제 측정으로 오인해 FAIL 1. **PRD가 아니라 규칙을 고쳤다**(백틱·주석 안 표기는 제외). 이후 FAIL 0 / ok 18.
- 사람이 해야 할 일: 08의 가격 URL 재확인, 07의 역할·FTE 확정, 11의 검토 메모 작성.
- 2026-12-09: 터미널에서 Claude Code 2.1.340으로 /lean-prd 인식 확인함 (슬래시 목록에 표시됨). 실행은 하지 않음.
- 2026-12-11: VS Code의 Claude Code에서 `/lean-prd cycle`을 실행해 Cycle 1을 기록했다. 입력은 설문 응답 원본(`experiments/cycle-1/form-responses.csv`)과 analyze.py 결과. Skill은 06 임계값 대조 결과와 "조건부 Persevere"를 **제안**만 했고, 확정은 본인이 했다 (SKILL.md cycle 모드 3단계). 확정 후 01·05·06·09·11을 갱신하고 검증기를 다시 돌려 FAIL 0.
- 2026-12-11: 1차 6명 집계 뒤 06 E2(운영자만 판정)와 analyze.py(판매 경험자 전체로 판정)의 불일치를 발견 → 분석기를 06에 맞춰 고정(`1c868a4`) → 운영자 3명 추가 모집 → 9명 결과로 Cycle 1 블록을 다시 쓰고 결정을 유지했다.
- 2026-12-11: cycle 모드에 "정성 대조" 규칙을 추가하고(SKILL.md, references/bml-cycle.md §5), 같은 6명 데이터로 수정 전·후 지시문을 맥락 없는 에이전트에 각각 실행해 비교했다. Before = 보류·재실험, After = 조건부 Persevere (`docs/skill-before-after/`).
- 수행: 과제 5는 오지수 단독. DemandLab 제품 코드는 DevDay 공동 제작(이정경·오지수)이며 이 저장소에 포함하지 않았다. Cycle 1 검수 실행에는 DemandLab `main`(fc29a85)을 로컬에서 실행했다.
