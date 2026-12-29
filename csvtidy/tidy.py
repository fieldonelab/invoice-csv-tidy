"""정리와 점검. 원본을 고치지 않고 정리본 + 문제 목록을 만든다."""
from __future__ import annotations
import csv
import io
from dataclasses import dataclass, field
from pathlib import Path
from .columns import canonical, CANON
from .normalize import parse_date, parse_amount, normalize_brn, brn_checksum_ok, collapse_space

VAT_RATE = 0.10   # 부가가치세법 제30조(세율 10 %). 값은 매개변수 — 일치 여부만 점검한다.


@dataclass(frozen=True)
class Issue:
    row: int          # 입력 파일의 행 번호(머리글이 1 행)
    code: str
    level: str        # error | warn | info
    message: str


@dataclass
class Result:
    rows: list = field(default_factory=list)
    issues: list = field(default_factory=list)
    unmapped_headers: list = field(default_factory=list)


def read_text(path) -> str:
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "cp949"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError("UTF-8 도 CP949 도 아닙니다")


def tidy_rows(records: list[dict], vat_rate: float = VAT_RATE, tolerance: int = 1) -> Result:
    res = Result()
    seen: dict[tuple, int] = {}
    for i, rec in enumerate(records, start=2):
        row: dict = {}
        def add(level, code, msg):
            res.issues.append(Issue(i, code, level, msg))
        d = parse_date(rec.get("작성일자", ""))
        if d is None:
            add("error", "DATE", f"날짜를 읽을 수 없음: {rec.get('작성일자', '')!r}")
        row["작성일자"] = d.isoformat() if d else ""
        for key in ("공급자번호", "거래처번호"):
            raw = rec.get(key, "")
            b = normalize_brn(raw)
            if raw.strip() and b is None:
                add("error", "BRN_FORMAT", f"{key} 형식 오류(숫자 10 자리 아님): {raw!r}")
            elif b and not brn_checksum_ok(b):
                add("warn", "BRN_CHECKSUM", f"{key} 검증 숫자 불일치: {b}")
            row[key] = b or ""
        row["거래처"] = collapse_space(rec.get("거래처", ""))
        row["품목"] = collapse_space(rec.get("품목", ""))
        row["비고"] = collapse_space(rec.get("비고", ""))
        nums: dict[str, int | None] = {}
        for key in ("수량", "단가", "공급가액", "세액", "합계"):
            raw = rec.get(key, "")
            v = parse_amount(raw)
            if raw.strip() and v is None:
                add("error", "AMOUNT", f"{key} 숫자로 읽을 수 없음: {raw!r}")
            nums[key] = v
        sup, tax, tot = nums["공급가액"], nums["세액"], nums["합계"]
        if tot is None and sup is not None and tax is not None:
            tot = sup + tax
            add("info", "TOTAL_FILLED", f"합계가 비어 공급가액+세액으로 채움: {tot:,}")
        if nums["수량"] is not None and nums["단가"] is not None and sup is not None:
            if abs(nums["수량"] * nums["단가"] - sup) > tolerance:
                add("warn", "LINE_MISMATCH", f"수량×단가 {nums['수량'] * nums['단가']:,} ≠ 공급가액 {sup:,}")
        if sup is not None and tax is not None:
            exp = int(sup * vat_rate) if sup >= 0 else -int(-sup * vat_rate)
            if abs(exp - tax) > tolerance and tax != 0:
                add("warn", "VAT_MISMATCH", f"세액 {tax:,} ≠ 공급가액×{vat_rate:.0%} = {exp:,}")
        if sup is not None and tax is not None and tot is not None and abs(sup + tax - tot) > tolerance:
            add("warn", "TOTAL_MISMATCH", f"공급가액+세액 {sup + tax:,} ≠ 합계 {tot:,}")
        for k, v in (("수량", nums["수량"]), ("단가", nums["단가"]), ("공급가액", sup), ("세액", tax), ("합계", tot)):
            row[k] = "" if v is None else v
        key = (row["작성일자"], row["거래처번호"], row["품목"], row["합계"])
        if row["작성일자"] and row["합계"] != "":
            if key in seen:
                add("warn", "DUPLICATE", f"{seen[key]} 행과 같은 날짜·거래처·품목·합계")
            else:
                seen[key] = i
        res.rows.append(row)
    return res


def tidy_file(path, **kw) -> Result:
    text = read_text(path)
    rd = csv.reader(io.StringIO(text))
    header = next(rd, [])
    mapping = {j: canonical(h) for j, h in enumerate(header)}
    unmapped = [h for j, h in enumerate(header) if mapping[j] is None and h.strip()]
    records = []
    for line in rd:
        if not any(c.strip() for c in line):
            continue
        records.append({mapping[j]: c for j, c in enumerate(line) if mapping.get(j)})
    res = tidy_rows(records, **kw)
    res.unmapped_headers = unmapped
    return res


def write_clean(res: Result, path) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CANON)
        w.writeheader()
        w.writerows(res.rows)


def issues_markdown(res: Result) -> str:
    from collections import Counter
    c = Counter(i.code for i in res.issues)
    L = [f"행 {len(res.rows)}개, 문제 {len(res.issues)}건", ""]
    if res.unmapped_headers:
        L += [f"읽지 않은 열: {', '.join(res.unmapped_headers)}", ""]
    L += ["| 코드 | 건수 |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(c.items())] + ["", "| 행 | 수준 | 코드 | 내용 |", "|---|---|---|---|"]
    L += [f"| {i.row} | {i.level} | {i.code} | {i.message} |" for i in res.issues]
    return "\n".join(L) + "\n"
