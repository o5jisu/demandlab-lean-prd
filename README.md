# DemandLab — BML 기반 Lean PRD (과제 5)

AI 리뷰단 운영 서비스 **DemandLab**의 PRD 12개를 `lean-prd` Agent Skill로 만들고, 가장 위험한 가설(H2) 검증 사이클을 준비한 저장소입니다.

| 경로 | 내용 | 과제 |
|---|---|---|
| `.claude/skills/lean-prd/` | Skill (SKILL.md 약 180줄, references 보강 2개, 사용자 검증 규칙 7개) | A |
| `docs/prd/00~11-*.md` | DemandLab PRD 12개 + `VALIDATION.txt` | B |
| `docs/skill-session.md` | Skill 실행 경위 | B |
| `experiments/cycle-1/`, `experiments/analyze.py` | Cycle 1(E2) 프로토콜·빈 CSV·분석기 | C |
| `RETROSPECTIVE.md` | 회고 | D |
| `docs/REVIEW-CHECKLIST.md` | 제출 전 사람 검토 체크리스트 | B |

## 현재 상태 (정직하게)
- 검증기: `python3 -I .claude/skills/lean-prd/scripts/validate_prd.py docs/prd` → FAIL 0
- 사용자 반응 데이터: **아직 없음.** Cycle 1은 계획 단계이며 CSV는 헤더만 있다.
- 시간·역할·FTE·일정은 가정(`(가정)`), 가격은 공식 페이지 기준 2026-12-09 조회.
