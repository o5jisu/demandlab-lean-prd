#!/usr/bin/env python3
"""Cycle 1 (E2) 분석: M2 검수 판정 동의율, M3 보완 요청 사용 의향률.

규칙 (과제 §Part C):
- 실제 사용자 5명 미만이면 결론을 내지 않는다.
- is_virtual=1 행은 별도 집계하고 판정에 쓰지 않는다 (가상 데이터는 최대 70% 감점 대상).
- 임계값은 docs/prd/06-experiment-plan.md 와 같아야 한다 (M2 70/50, M3 60/40).
사용법: python3 -I experiments/analyze.py experiments/cycle-1
"""
import csv, sys
from pathlib import Path

TH = {"M2": (70, 50), "M3": (60, 40)}  # (통과 ≥, 실패 <)


def rows(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def rate(rs, col):
    v = [r[col].strip().lower() in ("1", "y", "yes", "true") for r in rs if r[col].strip()]
    return (100 * sum(v) / len(v), len(v)) if v else (None, 0)


def verdict(name, pct):
    ok, fail = TH[name]
    return "통과" if pct >= ok else "실패(Pivot/Kill 검토)" if pct < fail else "회색지대(재실험)"


def main(d):
    d = Path(d)
    ses, ver = rows(d / "sessions.csv"), rows(d / "verdicts.csv")
    real_ids = {r["participant_id"] for r in ses if r["is_virtual"].strip() != "1"}
    virt = [r for r in ver if r["is_virtual"].strip() == "1"]
    real = [r for r in ver if r["participant_id"] in real_ids and r["is_virtual"].strip() != "1"]
    print(f"실제 참가자 {len(real_ids)}명 · 실제 판정 {len(real)}건 · 가상 {len(virt)}건(판정 제외)")
    if len(real_ids) < 5:
        print("=> 실제 사용자 5명 미만: 결론 없음. 모집을 더 진행하세요.")
        return 1
    for name, col in (("M2", "user_agrees"), ("M3", "would_use_feedback")):
        pct, n = rate(real, col)
        if pct is None:
            print(f"{name}: 데이터 없음"); continue
        print(f"{name}: {pct:.0f}% (n={n}) → {verdict(name, pct)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "experiments/cycle-1"))
