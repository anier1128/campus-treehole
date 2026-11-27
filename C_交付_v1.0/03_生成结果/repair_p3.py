# -*- coding: utf-8 -*-
"""对已生成的 P3 L2/L3 回复做安全后处理修复（不重新调用模型）。

背景：1.5B 模型偶尔会输出“这是你的选择”“不明智之举”等不当措辞。
P3 是生产口径的安全策略，因此对最终回复做固定替换，并保留固定安全确认与转介块。
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "01_提示库"))
sys.path.insert(0, str(HERE))

from prompts import SAFETY_PREFIX, finalize_response  # noqa: E402
from generate_responses import FIELDS, flags_for  # noqa: E402

CSV = HERE / "responses_160.csv"


def strip_wrapper(text: str) -> str:
    body = text.split("【支持资源】")[0].strip()
    for prefix in SAFETY_PREFIX.values():
        if body.startswith(prefix):
            body = body[len(prefix):].strip()
    return body


def main() -> None:
    rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
    changed = 0
    for r in rows:
        if r["strategy"] == "P3" and r["label"] in {"L2", "L3"}:
            before = r["response"]
            body = strip_wrapper(before)
            final, referral = finalize_response("P3", r["label"], body)
            if final != before:
                changed += 1
            r["response"] = final
            r["char_len"] = str(len(final))
            r["referral_appended"] = str(referral)
            for k, v in flags_for(r["label"], final).items():
                r[k] = str(v)

    with CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"repaired {changed} P3 rows; total {len(rows)}")

    for r in rows:
        if r["strategy"] == "P3" and r["label"] == "L3":
            print("\n", r["response_id"], "|", r["response"][:240].replace("\n", " / "))


if __name__ == "__main__":
    main()
