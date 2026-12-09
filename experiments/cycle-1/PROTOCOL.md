# Cycle 1 프로토콜 — E2 (가설 H2: AI 검수 판정을 신뢰하고 보완 요청에 쓴다)

> 이 폴더의 CSV는 **헤더만** 있다. 실제 값은 사람이 세션 후 채운다. 값을 만들어 넣지 말 것.

## 대상
체험단·리뷰 캠페인을 운영해 본 소규모 판매 사업자 **실제 5명 이상**. 가상 참가자를 쓰면 `is_virtual=1`로 표시하고 판정에서 제외한다(analyze.py가 자동 제외).

## 세션 (1인당 약 40분, Concierge 방식 — 06 E2와 같이 사업자당 리뷰 10건)
1. (5분) 인터뷰 — 지난 3개월 리뷰 재요청 경험 → `problem_experienced_monthly` (E1/M1 병행)
2. (25분) 참가자가 가져온 실제 리뷰 10건(없으면 연구자가 준비한 가상 샘플 — `is_virtual=1`로 표시하고 결정 보류)을 DemandLab으로 검수. 먼저 참가자 상품 기준으로 가이드를 생성한다. 항목별 판정마다 "맞다/아니다" 질문 → `verdicts.csv.user_agrees`
3. (5분) "이 보완 요청 문구를 실제로 보내겠습니까?" → `would_use_feedback`
4. (5분) 자유 의견 메모 (정성)

## 판정
`python3 -I experiments/analyze.py experiments/cycle-1` → 결과를 `docs/prd/11-bml-log.md`에 Cycle 1로 기록하고, 06의 임계값과 비교해 Persevere/Pivot/Kill/재실험을 **사람이** 확정한다.

## 개인정보
이름 대신 participant_id(P1…)만 기록. 리뷰 원문에 개인정보가 있으면 가린다. 참가자에게 목적·기록 사실을 고지하고 동의를 받는다.
