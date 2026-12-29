from datetime import date
import pytest
from csvtidy import parse_date, parse_amount, normalize_brn, brn_checksum_ok


@pytest.mark.parametrize("s,exp", [("2026-01-03", date(2026, 1, 3)), ("2026.1.3", date(2026, 1, 3)), ("2026/01/03", date(2026, 1, 3)),
                                   ("20260103", date(2026, 1, 3)), ("2026년 1월 3일", date(2026, 1, 3)), ("２０２６．０１．０３", date(2026, 1, 3)),
                                   ("2026-02-30", None), ("2026-13-01", None), ("", None), ("내일", None), ("2026-1", None)])
def test_parse_date(s, exp):
    assert parse_date(s) == exp


@pytest.mark.parametrize("s,exp", [("1,234,000원", 1234000), ("₩ 5,000", 5000), ("(1,000)", -1000), ("△1,000", -1000), ("-1000", -1000),
                                   ("１，２３４", 1234), ("0", 0), ("12.5", None), ("1,2OO", None), ("", None), ("원", None)])
def test_parse_amount(s, exp):
    assert parse_amount(s) == exp


def test_normalize_brn():
    assert normalize_brn("9991234561") == "999-12-34561"
    assert normalize_brn("999 12 34561") == "999-12-34561"
    assert normalize_brn("999-12-3456") is None


def test_brn_checksum_known_values():
    assert brn_checksum_ok("999-12-34561")          # 검증식만 맞춘 가짜 번호
    assert not brn_checksum_ok("999-12-34562")
    # 손계산: 9+27+63+1+6+21+4+15+30 = 176, + (6×5 의 십의 자리 3) = 179 → (10 − 9) % 10 = 1
    assert brn_checksum_ok("999-12-34561")
