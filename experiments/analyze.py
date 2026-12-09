#!/usr/bin/env python3
"""Cycle 1 (E2) 분석: M2 검수 판정 동의율, M3 보완 요청 사용 의향률.

규칙 (과제 §Part C):
- 실제 응답자 5명 미만이면 결론을 내지 않는다.
- is_virtual=1 행은 별도 집계하고 판정에 쓰지 않는다 (가상 데이터는 최대 70% 감점 대상).
- 세그먼트(운영자·판매자·기타)별로 따로 출력한다. 판정은 판매 경험자(운영자+판매자) 기준이고,
  기타(판매 경험 없음)는 참고용으로만 보여 준다.
- 임계값은 docs/prd/06-experiment-plan.md 와 같아야 한다 (M2 70/50, M3 60/40).
사용법: python3 -I experiments/analyze.py experiments/cycle-1
"""
import csv, sys
from pathlib import Path

TH = {"M2": (70, 50), "M3": (60, 40)}  # (통과 ≥, 실패 <)
COLS = (("M2", "user_agrees"), ("M3", "would_use_feedback"))


def rows(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rate(rs, col):
    v = [r[col].strip().lower() in ("1", "y", "yes", "true") for r in rs if r[col].strip()]
    return (100 * sum(v) / len(v), len(v)) if v else (None, 0)


def verdict(name, pct):
    ok, fail = TH[name]
    return "통과" if pct >= ok else "실패(Pivot/Kill 검토)" if pct < fail else "회색지대(재실험)"


def report(label, rs, judge):
    for name, col in COLS:
        pct, n = rate(rs, col)
        if pct is None:
            print(f"  {label} {name}: 데이터 없음")
        else:
            tail = f" → {verdict(name, pct)}" if judge else " (참고용)"
            print(f"  {label} {name}: {pct:.0f}% (판정 n={n}){tail}")


def main(d):
    d = Path(d)
    ses, ver = rows(d / "sessions.csv"), rows(d / "verdicts.csv")
    real = {r["participant_id"]: r["segment"] for r in ses if r["is_virtual"].strip() != "1"}
    virt = [r for r in ver if r["is_virtual"].strip() == "1"]
    rv = [r for r in ver if r["participant_id"] in real and r["is_virtual"].strip() != "1"]
    counts = {s: sum(1 for x in real.values() if x == s) for s in ("운영자", "판매자", "기타")}
    print(f"실제 응답자 {len(real)}명 (운영자 {counts['운영자']} · 판매자 {counts['판매자']} · 기타 {counts['기타']}) · 가상 판정 {len(virt)}건(판정 제외)")
    if len(real) < 5:
        print("=> 실제 응답자 5명 미만: 결론 없음. 모집을 더 진행하세요.")
        return 1
    seller = [r for r in rv if real[r["participant_id"]] in ("운영자", "판매자")]
    n_seller = counts["운영자"] + counts["판매자"]
    print("[판정 기준: 판매 경험자 = 운영자+판매자]")
    report("판매 경험자", seller, judge=n_seller >= 5)
    if n_seller < 5:
        print(f"  ※ 판매 경험자 {n_seller}명 — 5명 미만이라 판정하지 않고 참고용으로만 기록")
    print("[세그먼트별]")
    for s in ("운영자", "판매자", "기타"):
        report(s, [r for r in rv if real[r["participant_id"]] == s], judge=False)
    if counts["운영자"] < 3:
        print("  ※ 목표 세그먼트(체험단 운영자) 표본이 3명 미만 — 11에 한계로 기록할 것")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "experiments/cycle-1"))
