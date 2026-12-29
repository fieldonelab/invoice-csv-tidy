"""시험용 가짜 자료 생성: python tools/gen_fake_data.py  (고정 난수 씨앗)

상호·번호는 모두 가짜다. 사업자번호는 999 로 시작하는 검증식만 맞는 값(실재하지 않음).
일부러 넣은 오류의 목록은 examples/injected_defects.json 에 적는다(시험이 재현율을 확인).
"""
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

from csvtidy.normalize import brn_checksum_ok

OUT = Path(__file__).resolve().parent.parent / "examples"
rng = random.Random(20261229)


def fake_brn(i):
    base = f"999{10 + i:02d}{3456 + i:04d}"
    for c in range(10):
        if brn_checksum_ok(base + str(c)):
            b = base + str(c)
            return f"{b[:3]}-{b[3:5]}-{b[5:]}"


PARTNERS = [(f"예시상사 {k}", fake_brn(i)) for i, k in enumerate(["가", "나", "다", "라", "마", "바"])]
SELF = fake_brn(50)
ITEMS = [("현장 측정 용역", 350000), ("도면 검토", 120000), ("시험용 부품 A", 18000), ("시험용 부품 B", 42500), ("보고서 작성", 200000), ("출장 지원(일)", 150000)]
HEAD = ["작성일자", "공급자 사업자번호", "공급받는자 상호", "공급받는자 사업자번호", "품목", "수량", "단가", "공급가액", "세액", "합계", "비고"]


def won(v, style):
    return {0: f"{v:,}", 1: f"{v:,}원", 2: str(v)}[style]


rows, injected = [], []
d0 = date(2026, 1, 5)
for n in range(48):
    d = d0 + timedelta(days=rng.randrange(0, 85))
    name, brn = rng.choice(PARTNERS)
    item, price = rng.choice(ITEMS)
    qty = rng.randrange(1, 6)
    sup = qty * price
    tax = sup // 10
    tot = sup + tax
    ds = rng.choice([d.isoformat(), d.strftime("%Y.%m.%d"), d.strftime("%Y%m%d"), f"{d.year}.{d.month}.{d.day}"])
    st = rng.randrange(3)
    rows.append([ds, SELF, name, brn.replace("-", "") if rng.random() < .3 else brn, item, qty, won(price, st), won(sup, st), won(tax, st), won(tot, st), ""])
    rows[-1][4] = ("  " + item.replace(" ", "  ")) if rng.random() < .15 else item   # 공백 흐트러짐(정상값으로 정리됨)

def inject(kind, idx, fn):
    fn(rows[idx])
    injected.append({"row": idx + 2, "code": kind})

inject("DATE", 3, lambda r: r.__setitem__(0, "2026-02-30"))
inject("BRN_CHECKSUM", 7, lambda r: r.__setitem__(3, r[3][:-1] + str((int(r[3][-1]) + 1) % 10)))
inject("BRN_FORMAT", 11, lambda r: r.__setitem__(3, "999-12-3456"))
inject("VAT_MISMATCH", 15, lambda r: r.__setitem__(8, "1,000"))
inject("LINE_MISMATCH", 19, lambda r: r.__setitem__(5, str(int(r[5]) + 1)))
inject("TOTAL_MISMATCH", 23, lambda r: r.__setitem__(9, "999"))
inject("AMOUNT", 27, lambda r: r.__setitem__(7, "1,2OO원"))
dup = list(rows[31]); rows.append(dup); injected.append({"row": len(rows) + 1, "code": "DUPLICATE"})
for r in rows:
    r[5] = str(r[5])

OUT.mkdir(exist_ok=True)
for enc, name in (("utf-8-sig", "invoices_dirty.csv"), ("cp949", "invoices_dirty_cp949.csv")):
    with open(OUT / name, "w", encoding=enc, newline="") as f:
        w = csv.writer(f); w.writerow(HEAD); w.writerows(rows)
(OUT / "injected_defects.json").write_text(json.dumps(injected, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(rows), "행,", len(injected), "건 주입")
