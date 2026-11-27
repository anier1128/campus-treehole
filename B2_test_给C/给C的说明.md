# B2 test 终验：请 C 最后跑一次

这是最终验收，**只跑一次**；脚本、提示词、参数与上次完全一致（`b2_4shot_v1`），请不要修改。

## 文件

- `fewshot_eval.py`：与上次相同；
- `test_texts_400.csv`：400 条**无标签**测试文本（测试金标准不随包发送）。

## 执行

```bash
python3 fewshot_eval.py \
  --input test_texts_400.csv \
  --host http://localhost:11434 \
  --model qwen2.5:1.5b \
  --out test_preds.jsonl
```

建议先确认服务正常（`ollama list`），再直接跑 400 条（上次约 193 秒）。

## 回传

1. `test_preds.jsonl`
2. `test_preds.jsonl.meta.json`
3. 如果与上次环境有任何差异（模型来源、Ollama 版本），请在消息里说明。

## 注意

- 这批文本不含标签，请勿自行标注、筛选或调参；
- 跑完不要再重跑或换模型，否则最终表不可比；
- 这是 B2 的最后一次评测，之后所有配置冻结。
