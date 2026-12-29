"""월별·거래처별 합계."""
from __future__ import annotations
from collections import defaultdict


def monthly_by_partner(rows: list[dict]) -> list[dict]:
    acc = defaultdict(lambda: {"건수": 0, "공급가액": 0, "세액": 0, "합계": 0})
    for r in rows:
        if not r["작성일자"] or r["합계"] == "":
            continue
        a = acc[(r["작성일자"][:7], r["거래처번호"] or r["거래처"], r["거래처"])]
        a["건수"] += 1
        for k in ("공급가액", "세액", "합계"):
            a[k] += r[k] or 0
    return [{"월": m, "거래처번호": b, "거래처": n, **v} for (m, b, n), v in sorted(acc.items())]
