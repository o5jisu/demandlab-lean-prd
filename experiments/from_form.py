#!/usr/bin/env python3
"""구글폼 응답 CSV → experiments/cycle-1/sessions.csv, verdicts.csv.

열 순서는 experiments/cycle-1/FORM.md 와 같아야 한다:
0 타임스탬프 | 1 운영경험 | 2 재요청 | 3~6,7~10,11~14 샘플별 (판정①②③, 사용의향) | 15~19 자유·측정만
사용법: python3 -I experiments/from_form.py 응답.csv experiments/cycle-1
모든 응답을 실제 응답자(is_virtual=0)로 기록한다. 본인 테스트 응답은 미리 지울 것.
"""
import csv, sys
from pathlib import Path

YES = {"맞다", "예"}


def main(src, out):
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))[1:]
    rows = [r for r in rows if any(c.strip() for c in r)]
    ses, ver = [], []
    for i, r in enumerate(rows, 1):
        if len(r) < 15:
            sys.exit(f"{i}번째 응답: 열이 {len(r)}개뿐입니다 (FORM.md 기준 15개 이상). 질문 순서를 확인하세요.")
        pid = f"P{i}"
        a1 = r[1].strip()
        seg = "운영자" if a1.startswith("체험단") else "판매자" if a1.startswith("온라인") else "기타"
        ses.append([pid, 0, seg, "y" if seg == "운영자" else "n",
                    "y" if r[2].strip() == "예" else "n", r[0][:10]])
        for k in range(3):
            base = 3 + 4 * k
            use = "y" if r[base + 3].strip() == "예" else "n"
            for j in range(3):
                agree = "y" if r[base + j].strip() in YES else "n"
                ver.append([pid, 0, f"S{k+1}", f"item{j+1}", "", agree, use])
    out = Path(out)
    with open(out / "sessions.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "is_virtual", "segment", "has_run_campaign", "problem_experienced_monthly", "date"])
        w.writerows(ses)
    with open(out / "verdicts.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "is_virtual", "review_id", "item", "ai_verdict", "user_agrees", "would_use_feedback"])
        w.writerows(ver)
    print(f"응답 {len(ses)}명 → 판정 {len(ver)}건 기록")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("사용법: from_form.py 응답.csv 출력폴더")
    main(sys.argv[1], sys.argv[2])
