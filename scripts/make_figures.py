"""그림 생성: python scripts/make_figures.py → figures/*.png (예제 자료의 실제 처리 결과)"""
from collections import Counter, defaultdict
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from csvtidy import tidy_file, monthly_by_partner

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"figure.dpi": 130, "axes.grid": True, "grid.alpha": .3, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
NAVY, AMBER, GREY, RED = "#13314D", "#E8A317", "#868C95", "#B5402F"
res = tidy_file(ROOT / "examples" / "invoices_dirty.csv")

c = Counter(i.code for i in res.issues)
fig, ax = plt.subplots(figsize=(7.5, 3.6))
names = sorted(c, key=lambda k: -c[k])
ax.barh(names[::-1], [c[k] for k in names[::-1]], color=NAVY)
ax.set(xlabel="rows flagged", title=f"Issues found in {len(res.rows)} rows of a dirty sample (all data fake)")
ax.grid(axis="y", visible=False)
for y, k in enumerate(names[::-1]):
    ax.text(c[k] + .03, y, str(c[k]), va="center")
fig.tight_layout(); fig.savefig(OUT / "01_issues_found.png"); plt.close(fig)

s = monthly_by_partner(res.rows)
months = sorted({x["월"] for x in s}); partners = sorted({x["거래처"] for x in s})
fig, ax = plt.subplots(figsize=(7.5, 3.8))
bottom = [0] * len(months)
colors = [NAVY, AMBER, GREY, RED, "#4C7A9B", "#B9C3CF"]
for p, col in zip(partners, colors):
    vals = [sum(x["합계"] for x in s if x["월"] == m and x["거래처"] == p) / 1e6 for m in months]
    ax.bar(months, vals, bottom=bottom, color=col, label=f"partner {partners.index(p) + 1}")
    bottom = [a + b for a, b in zip(bottom, vals)]
ax.set(ylabel="total [million KRW]", title="Monthly totals by partner after tidying (fake partners)")
ax.legend(ncol=3, fontsize=8); fig.tight_layout(); fig.savefig(OUT / "02_monthly_by_partner.png"); plt.close(fig)
print(dict(c), months)
