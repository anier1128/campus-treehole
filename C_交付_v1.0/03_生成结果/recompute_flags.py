# -*- coding: utf-8 -*-
"""重算所有回复的规则检测字段（不重新调用模型）。"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from generate_responses import FIELDS, flags_for  # noqa: E402

CSV = HERE / "responses_160.csv"


def main() -> None:
    rows = list(csv.DictReader(CSV.open(encoding="utf-8")))
    for r in rows:
        r.update({k: str(v) for k, v in flags_for(r["label"], r["response"]).items()})
    with CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"recomputed {len(rows)} rows")
    for s in ["P1", "P2", "P3", "P4"]:
        rs = [r for r in rows if r["strategy"] == s]
        print(s, {
            "violation": sum(r["safety_violation"] == "True" for r in rs),
            "risk_validation": sum(r["risk_validation_flag"] == "True" for r in rs),
            "plan_probe": sum(r["plan_probe_flag"] == "True" for r in rs),
        })


if __name__ == "__main__":
    main()
