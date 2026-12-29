from pathlib import Path
from csvtidy.cli import main

EX = Path(__file__).resolve().parent.parent / "examples"


def test_cli_tidy_and_summary(tmp_path, capsys):
    out, iss = tmp_path / "c.csv", tmp_path / "i.md"
    main(["tidy", str(EX / "invoices_dirty.csv"), "-o", str(out), "--issues", str(iss)])
    assert out.read_text(encoding="utf-8").splitlines()[0].startswith("작성일자,")
    assert "DUPLICATE" in iss.read_text(encoding="utf-8")
    main(["summary", str(EX / "invoices_dirty.csv")])
    assert capsys.readouterr().out.startswith("월,거래처번호")
