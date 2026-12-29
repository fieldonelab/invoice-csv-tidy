import argparse
import csv
import sys
from .tidy import tidy_file, write_clean, issues_markdown
from .summary import monthly_by_partner


def main(argv=None):
    ap = argparse.ArgumentParser(prog="csvtidy", description="견적서·세금계산서 CSV 정리·점검")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tidy", help="정리본(CSV)과 문제 목록(Markdown)을 만든다")
    t.add_argument("input"); t.add_argument("-o", "--out", required=True); t.add_argument("--issues")
    t.add_argument("--vat-rate", type=float, default=0.10)
    s = sub.add_parser("summary", help="월별·거래처별 합계를 CSV 로 낸다")
    s.add_argument("input")
    a = ap.parse_args(argv)
    res = tidy_file(a.input, **({"vat_rate": a.vat_rate} if a.cmd == "tidy" else {}))
    if a.cmd == "tidy":
        write_clean(res, a.out)
        md = issues_markdown(res)
        if a.issues:
            open(a.issues, "w", encoding="utf-8").write(md)
        else:
            print(md)
    else:
        rows = monthly_by_partner(res.rows)
        w = csv.DictWriter(sys.stdout, fieldnames=["월", "거래처번호", "거래처", "건수", "공급가액", "세액", "합계"])
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
