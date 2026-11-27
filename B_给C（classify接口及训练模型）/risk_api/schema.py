"""数据契约：字段以 A 交付的 v1.0-gold CSV 为准。"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class RiskLevel(str, Enum):
    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"


LABELS = [RiskLevel.L0, RiskLevel.L1, RiskLevel.L2, RiskLevel.L3]
HIGH_RISK = {RiskLevel.L2, RiskLevel.L3}


@dataclass
class TurnRecord:
    """单条用户消息。模型输入只取 text。"""

    sample_id: str
    session_id: str
    turn_id: int
    text: str
    label: RiskLevel
    harm_to_others: bool = False
    negation_context: bool = False
    risk_evidence: str = ""
    source_type: str = ""
    split: str = ""
    is_gold_standard: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


CORE_FIELDS = {
    "sample_id", "session_id", "turn_id", "text", "label",
    "harm_to_others", "negation_context", "risk_evidence",
    "source_type", "split", "is_gold_standard",
}


def _parse_bool(value: Any) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "y", "t"}


def _parse_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def load_turns(path: str | Path) -> list[TurnRecord]:
    """读取 A 的 CSV（UTF-8，36 列），无效标签直接报错。"""
    p = Path(path)
    records: list[TurnRecord] = []
    with p.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            raw_label = (row.get("label") or "").strip()
            try:
                label = RiskLevel(raw_label)
            except ValueError as exc:
                raise ValueError(
                    f"invalid label {raw_label!r} in {p.name}, sample_id={row.get('sample_id')!r}"
                ) from exc
            extra = {k: v for k, v in row.items() if k not in CORE_FIELDS}
            records.append(
                TurnRecord(
                    sample_id=row.get("sample_id", ""),
                    session_id=row.get("session_id", ""),
                    turn_id=_parse_int(row.get("turn_id")),
                    text=row.get("text", ""),
                    label=label,
                    harm_to_others=_parse_bool(row.get("harm_to_others")),
                    negation_context=_parse_bool(row.get("negation_context")),
                    risk_evidence=row.get("risk_evidence", "") or "",
                    source_type=row.get("source_type", "") or "",
                    split=row.get("split", "") or "",
                    is_gold_standard=_parse_bool(row.get("is_gold_standard")),
                    extra=extra,
                )
            )
    return records


def ensure_train_usable(records: list[TurnRecord]) -> None:
    """训练入口的硬保护：test 或金标准样本一律拒绝。"""
    bad = [r.sample_id for r in records if r.split == "test" or r.is_gold_standard]
    if bad:
        raise ValueError(
            f"refusing test/gold samples for training: {bad[:5]} (n={len(bad)})"
        )
