import json
from pathlib import Path
from csvtidy import tidy_file, tidy_rows, monthly_by_partner

EX = Path(__file__).resolve().parent.parent / "examples"


def codes(res):
    return {(i.row, i.code) for i in res.issues}


def test_clean_row_has_no_issues_and_is_normalized():
    r = tidy_rows([{"작성일자": "2026.1.3", "공급자번호": "9991234561", "거래처": "  예시   상사 ", "거래처번호": "9991234561",
                    "품목": "측정", "수량": "2", "단가": "10,000원", "공급가액": "20,000", "세액": "2,000", "합계": "22,000"}])
    assert r.issues == []
    row = r.rows[0]
    assert row["작성일자"] == "2026-01-03" and row["거래처"] == "예시 상사" and row["합계"] == 22000 and row["거래처번호"] == "999-12-34561"


def test_total_filled_when_missing():
    r = tidy_rows([{"작성일자": "2026-01-03", "공급가액": "10,000", "세액": "1,000", "합계": ""}])
    assert r.rows[0]["합계"] == 11000
    assert [i.code for i in r.issues] == ["TOTAL_FILLED"]


def test_credit_note_negative_amounts_pass():
    r = tidy_rows([{"작성일자": "2026-01-03", "공급가액": "△10,000", "세액": "△1,000", "합계": "△11,000"}])
    assert r.issues == [] and r.rows[0]["합계"] == -11000


def test_vat_tolerance_one_won():
    ok = tidy_rows([{"작성일자": "2026-01-03", "공급가액": "10,005", "세액": "1,001", "합계": "11,006"}])
    assert ok.issues == []
    bad = tidy_rows([{"작성일자": "2026-01-03", "공급가액": "10,000", "세액": "900", "합계": "10,900"}])
    assert [i.code for i in bad.issues] == ["VAT_MISMATCH"]


def test_vat_rate_is_a_parameter():
    r = tidy_rows([{"작성일자": "2026-01-03", "공급가액": "10,000", "세액": "500", "합계": "10,500"}], vat_rate=0.05)
    assert r.issues == []


def test_injected_defects_all_found():
    res = tidy_file(EX / "invoices_dirty.csv")
    found = codes(res)
    for d in json.loads((EX / "injected_defects.json").read_text(encoding="utf-8")):
        assert (d["row"], d["code"]) in found, d


def test_no_false_alarms_on_untouched_rows():
    res = tidy_file(EX / "invoices_dirty.csv")
    inj = {d["row"] for d in json.loads((EX / "injected_defects.json").read_text(encoding="utf-8"))}
    assert {i.row for i in res.issues} <= inj


def test_cp949_file_reads_same_as_utf8():
    a, b = tidy_file(EX / "invoices_dirty.csv"), tidy_file(EX / "invoices_dirty_cp949.csv")
    assert a.rows == b.rows and codes(a) == codes(b)


def test_header_aliases_and_unmapped(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("발행일,상호,부가세,공급가,합계금액,담당자\n2026-01-03,예시상사,1000,10000,11000,홍길동\n", encoding="utf-8")
    res = tidy_file(p)
    assert res.rows[0]["세액"] == 1000 and res.rows[0]["합계"] == 11000 and res.unmapped_headers == ["담당자"]


def test_summary_totals_equal_row_sums():
    res = tidy_file(EX / "invoices_dirty.csv")
    s = monthly_by_partner(res.rows)
    assert sum(x["합계"] for x in s) == sum((r["합계"] or 0) for r in res.rows if r["작성일자"] and r["합계"] != "")
    assert sum(x["건수"] for x in s) == sum(1 for r in res.rows if r["작성일자"] and r["합계"] != "")


def test_original_not_modified(tmp_path):
    before = (EX / "invoices_dirty.csv").read_bytes()
    tidy_file(EX / "invoices_dirty.csv")
    assert (EX / "invoices_dirty.csv").read_bytes() == before
