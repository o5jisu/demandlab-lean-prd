# DemandLab — BML 기반 Lean PRD (과제 5)

AI 리뷰단 운영 서비스 **DemandLab**의 PRD 12개를 `lean-prd` Agent Skill로 만들고, 가장 위험한 가설(H2) 검증 사이클을 1회 실행한 저장소입니다.

| 경로 | 내용 | 과제 |
|---|---|---|
| `.claude/skills/lean-prd/` | Skill (SKILL.md 약 180줄, references 보강 2개, 사용자 검증 규칙 7개) | A |
| `docs/prd/00~11-*.md` | DemandLab PRD 12개 + `VALIDATION.txt` | B |
| `docs/skill-session.md` | Skill 실행 경위 | B |
| `experiments/cycle-1/`, `experiments/analyze.py` | Cycle 1(E2) 설문·응답 원본·분석기 | C |
| `RETROSPECTIVE.md` | 회고 | D |
| `docs/REVIEW-CHECKLIST.md` | 제출 전 사람 검토 체크리스트 | B |

## 실행 방법
```bash
# 1. Skill 호출 (Claude Code, 저장소 루트에서)
claude
> /lean-prd            # 새 아이디어 → docs/prd/ 12개 생성 (generate 모드)
> /lean-prd cycle      # 실험 결과 → 11 로그 추가 + 관련 섹션 갱신 (cycle 모드)

# 2. PRD 검증 (PR마다 .github/workflows/validate-prd.yml 에서도 자동 실행)
python3 -I .claude/skills/lean-prd/scripts/validate_prd.py docs/prd | tee docs/prd/VALIDATION.txt

# 3. Cycle 1 재현: 구글폼 CSV → sessions/verdicts 변환 → M2·M3 판정
python3 -I experiments/from_form.py experiments/cycle-1/form-responses.csv experiments/cycle-1
python3 -I experiments/analyze.py experiments/cycle-1
```

## 기여 범위
- **DemandLab 제품(코드)**: 2026년 2학기 DevDay 출품작으로 이정경·오지수가 함께 만들었다. 이 저장소에는 제품 코드가 없고, PRD는 그 제품을 역PRD로 정리한 것이다.
  - DevDay 출품 자료: [`docs/devday/DemandLab-DevDay-poster.pdf`](docs/devday/DemandLab-DevDay-poster.pdf) (2026 DevDay 기초트랙, 팀 OEG)
- **과제 5 (이 저장소 전체)**: 오지수 단독. Skill 설계·수정, PRD 생성·검토, Cycle 1 설문 제작·모집·분석·결정, 회고를 혼자 했다.
- `07-team.md`의 역할·FTE 표는 과제가 요구하는 "제품을 MS3까지 끌고 가는 데 필요한 인력 계획"이며, 과제 수행자를 뜻하지 않는다.

## 현재 상태 (2026-12-11)
- 검증기: `python3 -I .claude/skills/lean-prd/scripts/validate_prd.py docs/prd` → FAIL 0 · WARN 0
- Cycle 1 (H2, E2) 완료: 결과 제시형 설문 실제 응답 9명 (운영자 5·판매자 4). 판정 기준(운영자) M2 98% · M3 60% → **조건부 Persevere** (`docs/prd/11-bml-log.md`).
- Skill 지시문 Before/After: `docs/skill-before-after/`
- 시간·역할·FTE·일정은 가정(`(가정)`), 가격은 공식 페이지 기준 2026-12-09 조회.
