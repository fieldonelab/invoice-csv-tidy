"""값 정리 함수. 모두 표준 라이브러리."""
from __future__ import annotations
import re
from datetime import date

_FULL = str.maketrans("０１２３４５６７８９，．－", "0123456789,.-")


def parse_date(s: str) -> date | None:
    """2025-01-03 · 2025.1.3 · 2025/01/03 · 20250103 · 2025년 1월 3일 → date. 실존하지 않는 날짜는 None."""
    s = (s or "").translate(_FULL).strip()
    m = re.fullmatch(r"(\d{4})\s*[-./년]\s*(\d{1,2})\s*[-./월]\s*(\d{1,2})\s*일?", s) or re.fullmatch(r"(\d{4})(\d{2})(\d{2})", s)
    if not m:
        return None
    try:
        return date(*map(int, m.groups()))
    except ValueError:
        return None


def parse_amount(s: str) -> int | None:
    """'1,234,000원' · '(1,000)' · '△1,000' · '-1000' · '₩ 5,000' → 정수. 소수점이 있거나 숫자가 없으면 None."""
    t = (s or "").translate(_FULL).strip()
    if not t:
        return None
    neg = False
    if t[0] in "△▲" or (t.startswith("(") and t.endswith(")")):
        neg = True
    t = t.strip("()△▲ ")
    t = re.sub(r"[원₩\s,]", "", t)
    if t.startswith("-"):
        neg, t = True, t[1:]
    if not t.isdigit():
        return None
    v = int(t)
    return -v if neg else v


def normalize_brn(s: str) -> str | None:
    """숫자 10 자리면 'NNN-NN-NNNNN', 아니면 None."""
    d = re.sub(r"\D", "", (s or "").translate(_FULL))
    return f"{d[:3]}-{d[3:5]}-{d[5:]}" if len(d) == 10 else None


def brn_checksum_ok(brn: str) -> bool:
    """사업자등록번호 검증 숫자(공개 알고리즘). 형식이 맞다는 뜻일 뿐 실제 등록·휴폐업과 무관."""
    d = [int(c) for c in re.sub(r"\D", "", brn)]
    if len(d) != 10:
        return False
    w = (1, 3, 7, 1, 3, 7, 1, 3, 5)
    s = sum(a * b for a, b in zip(d[:9], w)) + (d[8] * 5) // 10
    return (10 - s % 10) % 10 == d[9]


def collapse_space(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()
