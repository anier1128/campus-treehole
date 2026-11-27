# B2 few-shot 基线：请 C 协助执行

感谢协助！你这台机器只需要「跑一条命令」，不需要写任何新代码，也不需要改提示词。

## 前提

1. Ollama 已安装并运行（`ollama serve` 或后台服务）；
2. 模型已 pull 完成。请确认 tag，例如：
   ```bash
   ollama list
   ```
   把输出里模型的**完整名字和 tag**（如 `qwen2.5:1.5b`）告诉我们。

## 文件

- `fewshot_eval.py`：评测脚本，只用 Python 标准库，无需 pip 安装；
- `smoke_texts_20.csv`：20 条连通性测试（先跑这个）；
- `val_texts_400.csv`：正式评测（冒烟通过后再跑）。

## 执行（冒烟）

```bash
python3 fewshot_eval.py \
  --input smoke_texts_20.csv \
  --host http://localhost:11434 \
  --model qwen2.5:1.5b \
  --out smoke_preds.jsonl
```

> `--model` 换成你 `ollama list` 里的实际名字。

预期输出：每 20 条打印进度，最后生成 `smoke_preds.jsonl` 和 `smoke_preds.jsonl.meta.json`。
如果 `api_err` 为 0、`ok` 接近 20，说明环境正常。

## 执行（正式）

```bash
python3 fewshot_eval.py \
  --input val_texts_400.csv \
  --host http://localhost:11434 \
  --model qwen2.5:1.5b \
  --out val_preds.jsonl
```

400 条串行，耗时取决于 CPU，可放后台跑。

## 需要回传给我们

1. `val_preds.jsonl`（必需）；
2. `val_preds.jsonl.meta.json`（必需，含模型名/耗时/错误数）；
3. `ollama list` 的输出（截图或文字即可）。

## 注意

- **不要修改提示词**（`fewshot_eval.py` 里已固定 `b2_4shot_v1`），否则结果不可比；
- 不要在运行途中换模型或 pull 新版本；
- 这批文本**不含标签**，只用于预测，请勿自行标注或筛选；
- 如果 `api_err` 不为 0，把 meta 和前 3 条报错原样发回即可。
