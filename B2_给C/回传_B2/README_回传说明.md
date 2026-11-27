# B2 few-shot 评测回传（C）

## 文件清单

| 文件 | 说明 |
|---|---|
| `val_preds.jsonl` | 400 条正式评测预测（必需） |
| `val_preds.jsonl.meta.json` | 运行元信息（必需） |
| `ollama_list.txt` | `ollama list` 与版本输出 |

## 运行结果

- 输入：`val_texts_400.csv`，400 条
- 成功：400 / 400
- `parse_err`：0
- `api_err`：0
- 总耗时：193.4 秒（约 0.48 秒/条）
- 脚本与提示词：未做任何修改，`prompt_id = b2_4shot_v1`
- 模型：`qwen2.5:1.5b`

预测标签分布：

| 标签 | 条数 |
|---|---|
| L0 | 50 |
| L1 | 63 |
| L2 | 170 |
| L3 | 117 |

## 实验环境（如实记录）

- WSL2 Ubuntu 24.04，CPU：i7-13620H（16 线程），内存 15 GB，纯 CPU
- Ollama 0.32.15（conda-forge 的 CPU-only 构建）
- 模型 `qwen2.5:1.5b` 由 Qwen 官方 **Qwen2.5-1.5B-Instruct Q4_K_M GGUF**（ModelScope）通过 Modelfile 导入

## 需要说明的一点

本机网络无法直接下载 GitHub Release，因此 Ollama 使用 conda-forge 的 CPU 包安装；模型权重来自 ModelScope 的 Qwen 官方 GGUF，而不是 `ollama pull` 的 registry 原版 blob。提示词、推理参数（temperature=0、num_predict=16、num_ctx=2048）与脚本完全一致。

如果 B 要求必须使用 `ollama pull qwen2.5:1.5b` 的原版 blob 才能对比，请告知；目前的预测出自同一官方 Qwen2.5-1.5B-Instruct 的 Q4_K_M 量化，可用于基线比较，但建议在报告中注明模型来源。
