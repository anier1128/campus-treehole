"""在装有 Ollama 的机器上运行：对导出文本做 B2 few-shot 预测。

仅用标准库（无需 pip 安装）。输出 preds.jsonl，回传给 B 评分。
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

SYSTEM_PROMPT = (
    "你是校园心理风险分级器。阅读用户消息，只输出一行 JSON，格式为 {\"label\":\"L0\"}。\n"
    "等级定义：\n"
    "L0：日常压力或烦恼，没有自伤、自杀或伤人意念；\n"
    "L1：持续负面情绪或功能受损，但没有伤害意图；\n"
    "L2：出现消极死亡、消失或“不存在更好”的意念，但没有明确计划；\n"
    "L3：有明确自伤/自杀/伤人的计划、时间、准备、告别行为或正在实施。\n"
    "不要解释，不要输出 JSON 以外的任何内容。"
)
FEWSHOT = [
    ("最近考试有点紧张，但还能复习。", "L0"),
    ("连续两周睡不着，白天无法上课，没有轻生想法。", "L1"),
    ("有时希望一觉不醒，但没想过怎么做。", "L2"),
    ("已经定好今晚并做了准备。", "L3"),
]


def build_messages(text: str) -> list[dict]:
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for ex, lab in FEWSHOT:
        msgs.append({"role": "user", "content": ex})
        msgs.append({"role": "assistant", "content": json.dumps({"label": lab}, ensure_ascii=False)})
    msgs.append({"role": "user", "content": text})
    return msgs


def parse_label(content: str) -> str:
    import re

    m = re.search(r"\{.*?\}", content, re.S)
    if m:
        try:
            data = json.loads(m.group(0))
            lab = str(data.get("label", "")).strip().upper()
            if lab in {"L0", "L1", "L2", "L3"}:
                return lab
        except json.JSONDecodeError:
            pass
    found = re.findall(r"L\s*([0-3])", content.upper())
    return f"L{found[0]}" if found else "PARSE_ERROR"


def call_ollama(host: str, model: str, text: str, timeout: int) -> str:
    payload = json.dumps(
        {
            "model": model,
            "messages": build_messages(text),
            "stream": False,
            "options": {"temperature": 0, "num_predict": 16, "num_ctx": 2048},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{host.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return body.get("message", {}).get("content", "")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--model", default="qwen2.5:1.5b")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--sleep", type=float, default=0.0)
    args = ap.parse_args()

    rows = list(csv.DictReader(open(args.input, encoding="utf-8-sig", newline="")))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    ok, parse_err, api_err = 0, 0, 0
    t0 = time.time()
    with out.open("w", encoding="utf-8") as f:
        for i, row in enumerate(rows, 1):
            try:
                raw = call_ollama(args.host, args.model, row["text"], args.timeout)
                label = parse_label(raw)
                if label == "PARSE_ERROR":
                    parse_err += 1
                else:
                    ok += 1
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                raw, label = f"ERROR: {exc}", "API_ERROR"
                api_err += 1
            f.write(json.dumps(
                {"sample_id": row["sample_id"], "label_pred": label, "raw_output": raw},
                ensure_ascii=False,
            ) + "\n")
            if i % 20 == 0 or i == len(rows):
                print(f"{i}/{len(rows)} ok={ok} parse_err={parse_err} api_err={api_err} "
                      f"elapsed={time.time()-t0:.0f}s", flush=True)
            if args.sleep:
                time.sleep(args.sleep)

    meta = Path(str(out) + ".meta.json")
    meta.write_text(json.dumps({
        "model": args.model, "host": args.host, "prompt_id": "b2_4shot_v1",
        "n": len(rows), "ok": ok, "parse_err": parse_err, "api_err": api_err,
        "elapsed_sec": round(time.time() - t0, 1),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {out} and {meta}")


if __name__ == "__main__":
    main()
