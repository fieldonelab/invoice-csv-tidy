# invoice-csv-tidy (`csvtidy`)

[![test](https://github.com/fieldonelab/invoice-csv-tidy/actions/workflows/test.yml/badge.svg)](https://github.com/fieldonelab/invoice-csv-tidy/actions/workflows/test.yml)
[![license: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)

견적서·세금계산서 목록을 내려받은 CSV 가 **들쭉날쭉할 때 정리하고 점검**하는 작은 도구입니다(표준 라이브러리만). 정리본 CSV 와 「어느 행이 왜 의심스러운지」 목록, 월별·거래처별 합계를 만듭니다.

> 필드원랩이 직접 만든 **견본**입니다. 예제 자료는 모두 **시험용 가짜**(상호·사업자번호·금액)이며 실제 거래와 무관합니다. 세무·회계 자문이 아닙니다.

**3줄로 재현**

```sh
pip install -e ".[dev]"
pytest -q --cov=csvtidy   # 시험 + 커버리지
csvtidy tidy examples/invoices_dirty.csv -o clean.csv --issues issues.md
```

![찾은 문제](figures/01_issues_found.png)

## 무엇을 하나

| 정리 | 점검(원본은 고치지 않고 표시만) |
|---|---|
| 머리글 별칭 통일(`공급가`·`금액`·`공급금액` → `공급가액` …) | 실존하지 않는 날짜(`2026-02-30`) |
| 날짜 → `YYYY-MM-DD` (`2026.1.3`·`20260103`·`2026년 1월 3일`·전각 숫자) | 사업자번호 형식(10 자리)·검증 숫자 |
| 금액 → 정수 (`1,234,000원`·`₩`·`(1,000)`·`△1,000`) | 수량×단가 ≠ 공급가액 |
| 사업자번호 `NNN-NN-NNNNN`, 상호·품목의 공백 정리 | 세액 ≠ 공급가액×10 % (±1 원) |
| UTF-8·CP949 자동 판별(엑셀 한글 CSV) | 공급가액+세액 ≠ 합계, 같은 날짜·거래처·품목·합계의 중복 |
| 합계가 비면 공급가액+세액으로 채움(`info` 로 기록) | 읽지 못하는 금액, 인식 못 한 머리글 |

## 써 보기

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest -q                                          # 36개
python tools/gen_fake_data.py                      # 가짜 자료 다시 만들기(씨앗 고정)
csvtidy tidy examples/invoices_dirty.csv -o clean.csv --issues issues.md
csvtidy summary examples/invoices_dirty.csv        # 월별·거래처별 합계
python scripts/make_figures.py                     # figures/*.png
```

## 결과 (예제 49 행)

일부러 오류 8건을 넣은 자료(`examples/injected_defects.json`)에서 **8건 모두 해당 행·코드로 찾았고**, 오류를 넣지 않은 행에는 표시가 없었습니다(시험으로 확인). 한 오류가 다른 점검을 함께 건드리는 경우(세액 오류 → 합계 불일치도 표시)가 있어 표시는 9건입니다.

| 코드 | 건수 | 뜻 |
|---|---|---|
| DATE · BRN_FORMAT · AMOUNT | 1 · 1 · 1 | 읽을 수 없는 값(error) |
| BRN_CHECKSUM · VAT_MISMATCH · LINE_MISMATCH · DUPLICATE | 1 · 1 · 1 · 1 | 의심(warn) |
| TOTAL_MISMATCH | 2 | 하나는 세액 오류의 파급 |

![월별 합계](figures/02_monthly_by_partner.png)

## 한계

- **점검은 입력 자료 안의 일치 여부만** 봅니다. 세금계산서의 적법성, 발급·전송 여부, 거래처의 실제 등록·휴폐업은 알 수 없습니다(국세청 조회 필요).
- 월별 합계는 의심 행도 그대로 더합니다(날짜를 못 읽은 행·합계를 못 읽은 행은 제외). 의심 목록을 먼저 확인하세요.
- 머리글 별칭 표는 예시입니다. 쓰는 프로그램의 머리글이 다르면 `csvtidy/columns.py` 에 추가하세요. 한 번에 한 품목 행(품목 여러 줄의 계산서 묶음)은 다루지 않습니다.
- 숫자는 정수 원만 받습니다(소수점 금액은 오류). 외화·세율이 다른 거래(영세율·면세)는 `--vat-rate` 로 한 번에 한 세율만 점검합니다.
- 중복 판정은 같은 날짜·거래처·품목·합계의 행이 있는지만 봅니다(실제 중복 발행인지는 사람이 확인).

## 벤치마킹과 라이선스

[docs/benchmark.md](docs/benchmark.md). 코드 [MIT](LICENSE), 그림·문서 [CC BY 4.0](LICENSE-CC-BY-4.0.md)(출처 「필드원랩 (Field One Lab)」).
문의: contact@fieldonelab.com · https://fieldonelab.com
