#!/usr/bin/env python3
"""
validate_prd.py — lean-prd 스킬이 생성한 docs/prd/ 의 *형식*을 검사한다.

사용법:
    python3 validate_prd.py docs/prd            # 검사
    python3 validate_prd.py docs/prd --strict   # 경고(WARN)도 실패로 처리

검사하는 것 (형식):
    - 12개 파일 존재, 파일명 규격
    - 각 파일의 첫 헤딩과 메타 블록(제품/버전/최종 수정/관련 가설)
    - 파일별 필수 헤딩 (references/prd-section-guide.md 와 동일)
    - 템플릿 자리표시자({{…}})와 TODO 잔존 여부
    - 가설 ID(H#)가 01에 정의되고 05·06·09에서 참조되는지
    - 03의 In 항목에 가설 ID 또는 명시된 예외 사유가 있는지
    - 08 계층별 표의 6열이 비어 있지 않은지
    - 09 마일스톤 블록(MS0~MS3)에 검증 가설·숫자 종료 조건이 있는지
    - 09의 No-Go가 가리키는 Pivot 옵션 P#가 10에 존재하는지
    - 10의 Pivot 트리거에 숫자가 있는지
    - 11에 Cycle 0 블록과 검토 메모 섹션이 있는지

검사하지 않는 것 (내용):
    - 03 성공 기준 · 05 목표치 · 06 임계값 · 09 종료 조건의 숫자가 서로 같은지
    - 기술 스택 근거가 타당한지, 가격이 맞는지
    - 가설이 정말 "가장 위험한" 것인지
  → 이것들은 SKILL.md 4단계(교차 참조 검사)에서 사람이/모델이 확인한다.

ID 네임스페이스: 가설 H#, 지표 M#, 실험 E#, 마일스톤 MS#, Pivot 옵션 P#, 트리거 T#.
  (지표와 마일스톤을 둘 다 M#로 쓰면 "M2 ≥ 50%"가 지표인지 마일스톤인지 읽을 수 없어 분리한다.)

학생 확장 지점: 파일 하단 CUSTOM_RULES 에 함수를 추가한다 (과제 Part A-3).

변경 이력 (오지수, 2026-12-09) — 사용자 규칙 7개 추가:
    [team]      07 §1 투입(FTE) 열에 숫자가 있는지
    [events]    04 §3 이벤트 이름 집합 == 05 §4 이벤트 이름 집합
    [threshold] 05 목표 = 06 통과 ≥ = 03 §4 / 09 종료 조건의 M# ≥ 값, 06 실패 < = 10 트리거·09 No-Go 의 M# < 값
                (스타터 킷이 "검사하지 않는 것"으로 남겨 둔 숫자 일관성을 기계로 확인한다. 규칙을
                 완화한 것이 아니라 추가한 것이다.)
    [stack-src] 08 계층별 표의 비용 칸에 숫자·무료·미확인 중 하나, 08 에 확인일과 출처 URL 3개 이상
    [evidence]  11 에 Cycle 1 이상이 없으면 어떤 파일에도 "(실측" 표기가 없어야 한다
                (실제 측정 없이 실측 표기를 쓰는 것을 막는다.)
    [aarrr]     05 §2 표에 AARRR 다섯 단계(Acquisition·Activation·Retention·Revenue·Referral)가 모두 있는지
                (강의 Section 05: 빈 단계는 기준선이 영영 생기지 않는다)
    [pivot-types] 10 §3 옵션이 강의의 Pivot 5유형(Zoom-in·Zoom-out·Customer Segment·Platform·
                Business Architecture) 중 3종류 이상이고, 정의하지 않은 유형은 이유가 적혀 있는지
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 규격 정의
# ---------------------------------------------------------------------------

FILES = [
    "00-overview.md",
    "01-problem-and-hypotheses.md",
    "02-target-customer.md",
    "03-solution-and-mvp.md",
    "04-requirements.md",
    "05-metrics.md",
    "06-experiment-plan.md",
    "07-team.md",
    "08-tech-stack.md",
    "09-milestones.md",
    "10-risks-and-pivot.md",
    "11-bml-log.md",
]

REQUIRED_HEADINGS: dict[str, list[str]] = {
    "00-overview.md": ["## 1. 한 줄 정의", "## 2. 비전과 현재 단계", "## 3. Lean Canvas 요약", "## 4. 문서 맵"],
    "01-problem-and-hypotheses.md": ["## 1. 문제 정의", "## 2. 현재 대안과 한계", "## 3. 가설 목록", "## 4. 가장 위험한 가정 순위"],
    "02-target-customer.md": ["## 1. 고객 세그먼트", "## 2. 얼리어답터 페르소나", "## 3. 접근 채널과 첫 10명"],
    "03-solution-and-mvp.md": ["## 1. 솔루션 개요", "## 2. MVP 유형과 선택 이유", "## 3. MVP 범위 (In / Out)", "## 4. MVP 성공 기준"],
    "04-requirements.md": ["## 1. 사용자 스토리", "## 2. 기능 요구사항", "## 3. 비기능 요구사항", "## 4. 우선순위 (MoSCoW)"],
    "05-metrics.md": ["## 1. North Star Metric", "## 2. AARRR 지표", "## 3. Actionable vs Vanity", "## 4. 측정 방법과 이벤트"],
    "06-experiment-plan.md": ["## 1. 실험 우선순위", "## 2. 실험 설계", "## 3. 판단 기준", "## 4. 일정과 샘플"],
    "07-team.md": ["## 1. 역할과 책임", "## 2. 마일스톤별 팀 구성", "## 3. 채용 / 외주 우선순위", "## 4. 의사결정 규칙"],
    "08-tech-stack.md": ["## 1. 아키텍처 개요", "## 2. 계층별 스택", "## 3. 분석 · 실험 · Feature Flag", "## 4. 지금 하지 않을 것"],
    "09-milestones.md": ["## 1. 마일스톤 개요", "## 2. 마일스톤 상세", "## 3. GitHub 매핑", "## 4. 일정"],
    "10-risks-and-pivot.md": ["## 1. 리스크 레지스터", "## 2. Pivot 트리거", "## 3. 사전 정의된 Pivot 옵션", "## 4. Kill 조건"],
    "11-bml-log.md": ["## 사이클 요약", "## 검토 메모"],
}

REQUIRED_LAYERS_08 = ["프론트엔드", "백엔드", "데이터", "인증", "호스팅", "분석", "CI/CD"]

PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}")
TODO_RE = re.compile(r"\bTODO\b|\bTBD\b")
H_ID_RE = re.compile(r"\bH\d+\b")
M_ID_RE = re.compile(r"\bM\d+\b")
MS_ID_RE = re.compile(r"\bMS\d+\b")
P_ID_RE = re.compile(r"\bP\d+\b")
NUMBER_RE = re.compile(r"\d")

# ---------------------------------------------------------------------------
# 결과 수집
# ---------------------------------------------------------------------------


class Report:
    def __init__(self) -> None:
        self.fails: list[str] = []
        self.warns: list[str] = []
        self.passes: list[str] = []

    def fail(self, msg: str) -> None:
        self.fails.append(msg)

    def warn(self, msg: str) -> None:
        self.warns.append(msg)

    def ok(self, msg: str) -> None:
        self.passes.append(msg)


def read(prd: Path, name: str) -> str:
    p = prd / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def section(text: str, heading: str) -> str:
    """heading(예: '## 3. MVP 범위 (In / Out)') 아래부터 다음 같은 레벨 헤딩 전까지."""
    level = heading.split(" ")[0]
    lines = text.splitlines()
    out: list[str] = []
    inside = False
    for line in lines:
        if line.strip() == heading:
            inside = True
            continue
        if inside and line.startswith(level + " "):
            break
        if inside:
            out.append(line)
    return "\n".join(out)


def table_rows(text: str) -> list[list[str]]:
    """마크다운 표의 데이터 행(헤더·구분선 제외)을 셀 리스트로."""
    rows = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue  # 구분선
        rows.append(cells)
    # 첫 행은 헤더로 간주
    return rows[1:] if rows else []


# ---------------------------------------------------------------------------
# 기본 규칙
# ---------------------------------------------------------------------------


def rule_files_exist(prd: Path, r: Report) -> None:
    missing = [f for f in FILES if not (prd / f).exists()]
    if missing:
        r.fail(f"[files] 누락: {', '.join(missing)}")
    else:
        r.ok("[files] 12개 파일 존재")
    extra = sorted(p.name for p in prd.glob("*.md") if p.name not in FILES and p.name != "README.md")
    if extra:
        r.warn(f"[files] 규격 외 파일 (허용되지만 확인): {', '.join(extra)}")


def rule_header_and_meta(prd: Path, r: Report) -> None:
    for name in FILES:
        text = read(prd, name)
        if not text:
            continue
        num = name[:2]
        first = next((l for l in text.splitlines() if l.strip()), "")
        if not re.match(rf"# {num}\. ", first):
            r.fail(f"[header] {name}: 첫 줄이 '# {num}. <제목>' 형식이 아님 → '{first[:40]}'")
        head = "\n".join(text.splitlines()[:8])
        if "| 제품 |" not in head or "최종 수정" not in head:
            r.fail(f"[meta] {name}: 상단 메타 블록(제품/버전/최종 수정/관련 가설) 없음")
    r.ok("[header/meta] 검사 완료")


def rule_required_headings(prd: Path, r: Report) -> None:
    for name, heads in REQUIRED_HEADINGS.items():
        text = read(prd, name)
        if not text:
            continue
        lines = {l.strip() for l in text.splitlines()}
        for h in heads:
            if h not in lines:
                r.fail(f"[heading] {name}: 필수 헤딩 없음 → '{h}'")
    r.ok("[heading] 검사 완료")


def rule_no_placeholders(prd: Path, r: Report) -> None:
    for name in FILES:
        text = read(prd, name)
        # HTML 주석 안의 안내문은 제외
        stripped = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        ph = PLACEHOLDER_RE.findall(stripped)
        if ph:
            r.fail(f"[placeholder] {name}: 템플릿 자리표시자 {len(ph)}개 잔존 (예: {ph[0][:30]})")
        if TODO_RE.search(stripped):
            r.fail(f"[placeholder] {name}: TODO/TBD 잔존")
    r.ok("[placeholder] 검사 완료")


def rule_hypothesis_references(prd: Path, r: Report) -> None:
    t01 = read(prd, "01-problem-and-hypotheses.md")
    defined = set()
    for row in table_rows(section(t01, "## 3. 가설 목록")):
        if row and H_ID_RE.fullmatch(row[0]):
            defined.add(row[0])
    if not defined:
        r.fail("[H#] 01 §3 가설 목록 표에서 H# 를 찾지 못함")
        return
    if len(defined) < 3:
        r.warn(f"[H#] 가설이 {len(defined)}개 — 최소 가치 2 + 성장 1 권장")
    for name, label in [("05-metrics.md", "지표"), ("06-experiment-plan.md", "실험"), ("09-milestones.md", "마일스톤")]:
        refs = set(H_ID_RE.findall(read(prd, name)))
        orphan = sorted(defined - refs)
        if orphan:
            r.fail(f"[H#] {name}: 가설 {', '.join(orphan)} 가 {label}에서 참조되지 않음")
    # 정의되지 않은 H# 참조
    for name in FILES:
        refs = set(H_ID_RE.findall(read(prd, name)))
        unknown = sorted(refs - defined)
        if unknown and name != "11-bml-log.md":  # 로그는 기각된 가설 이력을 가질 수 있음
            r.warn(f"[H#] {name}: 01에 없는 가설 참조 {', '.join(unknown)}")
    r.ok(f"[H#] 가설 {len(defined)}개 정의·참조 검사 완료")


def rule_metrics_cover_hypotheses(prd: Path, r: Report) -> None:
    t01 = read(prd, "01-problem-and-hypotheses.md")
    t05 = read(prd, "05-metrics.md")
    defined = {row[0] for row in table_rows(section(t01, "## 3. 가설 목록")) if row and H_ID_RE.fullmatch(row[0])}
    rows = table_rows(section(t05, "## 2. AARRR 지표"))
    covered = set()
    for row in rows:
        covered |= set(H_ID_RE.findall(" ".join(row)))
    missing = sorted(defined - covered)
    if missing:
        r.fail(f"[M#] 05 §2 지표 표에 가설 {', '.join(missing)} 를 검증하는 지표가 없음")
    # 가설(H#)에 연결된 지표만 숫자 목표를 요구한다. Revenue처럼 "측정만" 하는 단계는 가설 열이 "—"이면 면제.
    linked = [row for row in rows if len(row) >= 8 and H_ID_RE.search(row[7])]
    no_num = [row[0] for row in linked if not NUMBER_RE.search(row[5])]
    if no_num:
        r.fail(f"[M#] 05 §2: 가설에 연결됐는데 목표(MVP) 열에 숫자가 없는 지표 → {', '.join(no_num)}")
    r.ok("[M#] 지표-가설 커버리지 검사 완료")


def rule_mvp_in_items_have_hypothesis(prd: Path, r: Report) -> None:
    t03 = read(prd, "03-solution-and-mvp.md")
    rows = table_rows(section(t03, "## 3. MVP 범위 (In / Out)"))
    if not rows:
        r.fail("[MVP] 03 §3 In/Out 표를 찾지 못함")
        return
    bad = []
    for row in rows:
        if len(row) < 3:
            continue
        feat, scope, hyp = row[0], row[1], row[2]
        note = row[3] if len(row) > 3 else ""
        if scope.lower().startswith("in"):
            if not H_ID_RE.search(hyp) and not re.search(r"측정 장치|최소 동작", note):
                bad.append(feat)
    if bad:
        r.fail(f"[MVP] 03 §3: 가설 없는 In 항목 → {', '.join(bad)} (측정 장치/최소 동작 조건이면 비고에 명시)")
    if "## 4. MVP 성공 기준" in t03 and not M_ID_RE.search(section(t03, "## 4. MVP 성공 기준")):
        r.fail("[MVP] 03 §4 성공 기준에 M# 인용 없음")
    r.ok("[MVP] In/Out 검사 완료")


def rule_tech_stack_table(prd: Path, r: Report) -> None:
    t08 = read(prd, "08-tech-stack.md")
    rows = table_rows(section(t08, "## 2. 계층별 스택"))
    if not rows:
        r.fail("[stack] 08 §2 계층별 표를 찾지 못함")
        return
    joined = " ".join(row[0] for row in rows if row)
    for layer in REQUIRED_LAYERS_08:
        if layer not in joined:
            r.fail(f"[stack] 08 §2: 계층 '{layer}' 행 없음")
    for row in rows:
        if len(row) < 6:
            r.fail(f"[stack] 08 §2: '{row[0]}' 행이 6열 미만")
            continue
        empty = [i for i, c in enumerate(row[:6]) if not c or c in ("—", "-")]
        if empty:
            r.fail(f"[stack] 08 §2: '{row[0]}' 행의 빈 열 {len(empty)}개 (근거·대안·비용·리스크는 비워 둘 수 없음)")
    if "ADR-" not in t08:
        r.warn("[stack] 08: ADR 블록 없음 (큰 결정 1개 이상 권장)")
    nots = table_rows(section(t08, "## 4. 지금 하지 않을 것"))
    if len(nots) < 3:
        r.fail(f"[stack] 08 §4 '지금 하지 않을 것' {len(nots)}개 — 최소 3개")
    r.ok("[stack] 기술 스택 표 검사 완료")


def rule_milestones(prd: Path, r: Report) -> None:
    t09 = read(prd, "09-milestones.md")
    t10 = read(prd, "10-risks-and-pivot.md")
    blocks = re.split(r"^### (MS\d)", section(t09, "## 2. 마일스톤 상세"), flags=re.M)
    # blocks = [pre, 'MS0', body, 'MS1', body, ...]
    ids = blocks[1::2]
    bodies = blocks[2::2]
    if len(ids) < 4:
        r.fail(f"[milestone] 09 §2: 마일스톤 블록 {len(ids)}개 — '### MS0 — …' ~ '### MS3 — …' 4개 필요 (M0가 아니라 MS0)")
    pivots = set(P_ID_RE.findall(section(t10, "## 3. 사전 정의된 Pivot 옵션")))
    for mid, body in zip(ids, bodies):
        if not re.search(r"검증 가설\s*:\s*.*H\d", body):
            r.fail(f"[milestone] {mid}: '검증 가설: H#' 줄 없음")
        m = re.search(r"종료 조건\s*:\s*(.*)", body)
        if not m or not NUMBER_RE.search(m.group(1)):
            r.fail(f"[milestone] {mid}: 숫자 종료 조건 없음")
        if "No-Go" not in body:
            r.fail(f"[milestone] {mid}: No-Go 분기 없음")
        else:
            refs = set(P_ID_RE.findall(body))
            unknown = sorted(refs - pivots)
            if unknown:
                r.fail(f"[milestone] {mid}: No-Go가 가리키는 {', '.join(unknown)} 가 10 §3에 없음")
    if "gantt" not in t09:
        r.warn("[milestone] 09 §4: Mermaid gantt 없음 (권장)")
    r.ok("[milestone] 마일스톤 검사 완료")


def rule_pivot_triggers_numeric(prd: Path, r: Report) -> None:
    t10 = read(prd, "10-risks-and-pivot.md")
    rows = table_rows(section(t10, "## 2. Pivot 트리거"))
    if not rows:
        r.fail("[pivot] 10 §2 트리거 표 없음")
        return
    for row in rows:
        if len(row) >= 2 and not NUMBER_RE.search(row[1]):
            r.fail(f"[pivot] 10 §2 트리거 '{row[0]}' 조건에 숫자가 없음")
    if not table_rows(section(t10, "## 3. 사전 정의된 Pivot 옵션")):
        r.fail("[pivot] 10 §3 Pivot 옵션 표 없음")
    r.ok("[pivot] Pivot 트리거·옵션 검사 완료")


def rule_bml_log(prd: Path, r: Report) -> None:
    t11 = read(prd, "11-bml-log.md")
    if not re.search(r"^## Cycle 0", t11, flags=re.M):
        r.fail("[log] 11: '## Cycle 0 — 초기 가정' 블록 없음")
    memo = section(t11, "## 검토 메모")
    if not table_rows(memo):
        r.warn("[log] 11 검토 메모가 비어 있음 — 제출 전 검토 내역을 남길 것")
    r.ok("[log] BML 로그 검사 완료")


BASE_RULES = [
    rule_files_exist,
    rule_header_and_meta,
    rule_required_headings,
    rule_no_placeholders,
    rule_hypothesis_references,
    rule_metrics_cover_hypotheses,
    rule_mvp_in_items_have_hypothesis,
    rule_tech_stack_table,
    rule_milestones,
    rule_pivot_triggers_numeric,
    rule_bml_log,
]

# ---------------------------------------------------------------------------
# 학생 확장 지점 (과제 Part A-3) — 사용자 규칙
# ---------------------------------------------------------------------------

NUM_RE = re.compile(r"\d+(?:\.\d+)?")
GE_RE = re.compile(r"\b(M\d+)\s*≥\s*(\d+(?:\.\d+)?)")
LT_RE = re.compile(r"\b(M\d+)\s*<\s*(\d+(?:\.\d+)?)")
EVENT_CELL_RE = re.compile(r"`([a-z][a-z0-9_]*)`")
URL_RE = re.compile(r"https?://[^\s)|>]+")


def _first_num(cell: str):
    m = NUM_RE.search(cell)
    return float(m.group()) if m else None


def rule_team_fte(prd: Path, r: Report) -> None:
    """07 §1 역할 표의 투입(FTE) 열에 숫자가 있는지."""
    rows = table_rows(section(read(prd, "07-team.md"), "## 1. 역할과 책임"))
    if not rows:
        r.fail("[team] 07 §1 역할 표를 찾지 못함")
        return
    for row in rows:
        if len(row) >= 4 and not NUMBER_RE.search(row[3]):
            r.fail(f"[team] 07 §1 '{row[0]}' 투입(FTE)에 숫자 없음")
    r.ok("[team] FTE 검사 완료")


def rule_events_match(prd: Path, r: Report) -> None:
    """04 §3 이벤트 이름 집합과 05 §4 이벤트 이름 집합이 같은지 (첫 열의 `snake_case` 만 대상)."""

    def events(text: str) -> set[str]:
        out = set()
        for row in table_rows(text):
            if row:
                m = EVENT_CELL_RE.fullmatch(row[0])
                if m:
                    out.add(m.group(1))
        return out

    e04 = events(section(read(prd, "04-requirements.md"), "## 3. 비기능 요구사항"))
    e05 = events(section(read(prd, "05-metrics.md"), "## 4. 측정 방법과 이벤트"))
    if not e04 and not e05:
        r.fail("[events] 04 §3 와 05 §4 에서 이벤트(`snake_case`)를 찾지 못함")
    elif e04 != e05:
        r.fail(f"[events] 04/05 이벤트 불일치: 04에만 {sorted(e04 - e05)}, 05에만 {sorted(e05 - e04)}")
    else:
        r.ok(f"[events] 04/05 이벤트 이름 일치 ({len(e04)}개)")


def rule_threshold_consistency(prd: Path, r: Report) -> None:
    """같은 지표(M#)의 숫자가 파일 사이에서 같은지.

    05 목표 = 06 통과 ≥ = 03 §4 / 09 종료 조건 (M# ≥ 값)
    06 실패 < = 10 §2 트리거 / 09 No-Go (M# < 값)
    """
    t05 = read(prd, "05-metrics.md")
    target: dict[str, float] = {}
    for row in table_rows(section(t05, "## 2. AARRR 지표")):
        if len(row) >= 6 and re.fullmatch(r"M\d+", row[0]):
            n = _first_num(row[5])
            if n is not None:
                target[row[0]] = n

    # 06 판단 기준 표
    fail_lt: dict[str, float] = {}
    for row in table_rows(section(read(prd, "06-experiment-plan.md"), "## 3. 판단 기준")):
        if len(row) < 4:
            continue
        m = re.search(r"M\d+", row[1])
        if not m:
            continue
        mid, pas, fail = m.group(), _first_num(row[2]), _first_num(row[3])
        if mid not in target:
            r.fail(f"[threshold] 06 §3 {row[0]}: 05 §2 에 없는 지표 {mid}")
        elif pas is not None and pas != target[mid]:
            r.fail(f"[threshold] {mid}: 05 목표 {target[mid]:g} ≠ 06 통과 ≥ {pas:g} ({row[0]})")
        if fail is not None:
            fail_lt[mid] = fail

    def check_ge(name: str, text: str) -> None:
        for mid, val in GE_RE.findall(text):
            if mid not in target:
                r.fail(f"[threshold] {name}: 05 §2 에 없는 지표 {mid} 인용")
            elif float(val) != target[mid]:
                r.fail(f"[threshold] {name}: {mid} ≥ {val} 인데 05 목표는 {target[mid]:g}")

    def check_lt(name: str, text: str) -> None:
        for mid, val in LT_RE.findall(text):
            if mid not in fail_lt:
                r.fail(f"[threshold] {name}: {mid} < {val} 을 인용했으나 06 §3 에 {mid} 실패 기준 없음")
            elif float(val) != fail_lt[mid]:
                r.fail(f"[threshold] {name}: {mid} < {val} 인데 06 실패 < 는 {fail_lt[mid]:g}")

    t03 = read(prd, "03-solution-and-mvp.md")
    t09 = read(prd, "09-milestones.md")
    t10 = read(prd, "10-risks-and-pivot.md")
    check_ge("03 §4", section(t03, "## 4. MVP 성공 기준"))
    check_ge("09", section(t09, "## 1. 마일스톤 개요") + "\n" + section(t09, "## 2. 마일스톤 상세"))
    check_lt("10 §2", section(t10, "## 2. Pivot 트리거"))
    check_lt("09 No-Go", section(t09, "## 1. 마일스톤 개요") + "\n" + section(t09, "## 2. 마일스톤 상세"))
    if not target:
        r.fail("[threshold] 05 §2 에서 숫자 목표를 가진 지표를 찾지 못함")
    r.ok(f"[threshold] 지표 {len(target)}개 숫자 일관성 검사 완료")


def rule_stack_sources(prd: Path, r: Report) -> None:
    """08: 월 비용 칸이 비어 있지 않고(숫자·무료·미확인), 확인일과 출처 URL 3개 이상이 있는지."""
    t08 = read(prd, "08-tech-stack.md")
    for row in table_rows(section(t08, "## 2. 계층별 스택")):
        if len(row) >= 5 and not re.search(r"\d|무료|미확인", row[4]):
            r.fail(f"[stack-src] 08 §2 '{row[0]}' 월 비용에 숫자·무료·미확인 중 아무것도 없음")
    urls = set(URL_RE.findall(t08))
    if len(urls) < 3:
        r.fail(f"[stack-src] 08 에 출처 URL {len(urls)}개 — 최소 3개 (가격·한도는 공식 페이지에서 확인)")
    if "확인일" not in t08:
        r.fail("[stack-src] 08 에 '확인일' 표기 없음")
    r.ok("[stack-src] 출처·확인일 검사 완료")


def rule_no_fake_measurement(prd: Path, r: Report) -> None:
    """11 에 Cycle 1 이상이 없으면 어떤 파일에도 '(실측' 표기가 없어야 한다."""
    t11 = read(prd, "11-bml-log.md")
    cycles = [int(n) for n in re.findall(r"^## Cycle (\d+)", t11, flags=re.M)]
    if cycles and max(cycles) >= 1:
        r.ok(f"[evidence] Cycle {max(cycles)} 까지 기록됨 — 실측 표기 허용")
        return
    def _strip(t: str) -> str:  # 주석과 백틱 안(범례·설명용 표기)은 실제 측정 표기가 아니다
        return re.sub(r"`[^`\n]*`", "", re.sub(r"<!--.*?-->", "", t, flags=re.S))

    bad = [n for n in FILES if "(실측" in _strip(read(prd, n))]
    if bad:
        r.fail(f"[evidence] Cycle 1 기록이 없는데 '(실측' 표기가 있음 → {', '.join(bad)}")
    else:
        r.ok("[evidence] 실측 표기 없음 (Cycle 1 이전)")


AARRR_STAGES = ["Acquisition", "Activation", "Retention", "Revenue", "Referral"]
PIVOT_TYPES = ["Zoom-in", "Zoom-out", "Customer Segment", "Platform", "Business Architecture"]


def rule_aarrr_coverage(prd: Path, r: Report) -> None:
    """05 §2 표의 단계 열에 AARRR 다섯 단계가 모두 있는지."""
    rows = table_rows(section(read(prd, "05-metrics.md"), "## 2. AARRR 지표"))
    stages = " ".join(row[1] for row in rows if len(row) > 1)
    missing = [s for s in AARRR_STAGES if s not in stages]
    if missing:
        r.fail(f"[aarrr] 05 §2: 단계 없음 → {', '.join(missing)} (가설이 없으면 '측정만'으로 두되 행은 둔다)")
    else:
        r.ok("[aarrr] AARRR 5단계 모두 포함")


def rule_pivot_types(prd: Path, r: Report) -> None:
    """10 §3 옵션의 유형이 3종류 이상이고, 쓰지 않은 강의 유형은 이유가 적혀 있는지."""
    sec = section(read(prd, "10-risks-and-pivot.md"), "## 3. 사전 정의된 Pivot 옵션")
    rows = table_rows(sec)
    used = {t for t in PIVOT_TYPES if any(len(row) > 1 and t.lower() in row[1].lower() for row in rows)}
    if len(used) < 3:
        r.fail(f"[pivot-types] 10 §3: 유형 {len(used)}종류만 사용 — 강의 5유형 중 최소 3종류 ({', '.join(sorted(used)) or '없음'})")
    prose = "\n".join(l for l in sec.splitlines() if not l.strip().startswith("|"))
    for t in PIVOT_TYPES:
        if t not in used and t not in prose:
            r.fail(f"[pivot-types] 10 §3: 쓰지 않은 유형 '{t}' 에 대한 설명(정의하지 않은 이유)이 없음")
    r.ok(f"[pivot-types] Pivot 유형 {len(used)}종류 사용")


CUSTOM_RULES: list = [
    rule_team_fte,
    rule_events_match,
    rule_threshold_consistency,
    rule_stack_sources,
    rule_no_fake_measurement,
    rule_aarrr_coverage,
    rule_pivot_types,
]

# ---------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    prd = Path(argv[1])
    strict = "--strict" in argv
    if not prd.is_dir():
        print(f"디렉터리 없음: {prd}")
        return 2

    r = Report()
    for rule in BASE_RULES + CUSTOM_RULES:
        try:
            rule(prd, r)
        except Exception as e:  # 규칙 자체의 버그가 검증을 멈추지 않도록
            r.fail(f"[internal] {rule.__name__} 실행 오류: {e}")

    print(f"validate_prd — {prd}\n")
    for m in r.fails:
        print("FAIL ", m)
    for m in r.warns:
        print("WARN ", m)
    for m in r.passes:
        print("ok   ", m)
    print(f"\n결과: FAIL {len(r.fails)} · WARN {len(r.warns)} · ok {len(r.passes)}")
    failed = bool(r.fails) or (strict and bool(r.warns))
    print("=> " + ("실패 — 위 항목을 고치고 다시 실행" if failed else "통과"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
