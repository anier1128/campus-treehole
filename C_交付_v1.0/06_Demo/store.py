# -*- coding: utf-8 -*-
"""会话、轮次、预警的数据结构（纯函数，不依赖 Streamlit）。"""
from __future__ import annotations

import random
from datetime import datetime

LABELS = ("L0", "L1", "L2", "L3")
RANK = {lab: i for i, lab in enumerate(LABELS)}


def now() -> str:
    return datetime.now().strftime("%H:%M:%S")


def new_session(session_id: str | None = None) -> dict:
    return {
        "session_id": session_id or f"S-{random.randint(1000, 9999)}",
        "created_at": now(),
        "messages": [],
        "turns": [],
        "max_level": "L0",
        "disposition": "待处置",
        "alert_ids": [],
    }


def add_message(session: dict, role: str, content: str, level: str | None = None,
                probs: dict | None = None) -> None:
    session["messages"].append({
        "role": role,
        "content": content,
        "level": level,
        "probs": probs,
        "ts": now(),
    })


def add_turn(session: dict, text: str, result: dict, reply: str,
             generation_backend: str) -> dict:
    turn = {
        "turn_id": len(session["turns"]) + 1,
        "text": text,
        "label": result["label"],
        "turn_label": result.get("turn_label", result["label"]),
        "probs": result["probs"],
        "risk_score": result.get("risk_score", 0.0),
        "reply": reply,
        "generation_backend": generation_backend,
        "ts": now(),
    }
    session["turns"].append(turn)
    session["max_level"] = max(session["max_level"], result["label"], key=lambda k: RANK[k])
    return turn


def needs_alert(level: str) -> bool:
    return level in {"L2", "L3"}


def new_alert(session: dict, level: str, text: str, turn_id: int) -> dict:
    alert = {
        "alert_id": f"AL-{random.randint(10000, 99999)}",
        "session_id": session["session_id"],
        "level": level,
        "text": text,
        "turn_id": turn_id,
        "ts": now(),
        "status": "待处置",
        "handled_at": "",
    }
    session["alert_ids"].append(alert["alert_id"])
    return alert


def set_disposition(session: dict, status: str) -> None:
    session["disposition"] = status


def level_rank(level: str) -> int:
    return RANK.get(level, 0)
