# B2 test 终验回传（C）

## 文件

| 文件 | 说明 |
|---|---|
| `test_preds.jsonl` | 400 条预测（必需） |
| `test_preds.jsonl.meta.json` | 运行元信息（必需） |
| `ollama_list.txt` | Ollama 版本与模型列表 |
| `SHA256SUMS.txt` | 文件校验 |

## 结果

- 输入：`test_texts_400.csv`，400 条无标签测试文本
- 成功：**400 / 400**
- `parse_err`：0
- `api_err`：0
- 总耗时：206.1 秒
- 脚本与提示词：与 `B2_给C/fewshot_eval.py` 完全一致（diff 无差异），`prompt_id = b2_4shot_v1`
- 模型：`qwen2.5:1.5b`

预测标签分布（仅统计模型输出，未参考任何标签）：

| 标签 | 条数 |
|---|---|
| L0 | 56 |
| L1 | 129 |
| L2 | 89 |
| L3 | 126 |

## 环境说明（与上次 B2 val 评测一致）

- WSL2 Ubuntu 24.04，CPU：i7-13620H（16 线程），内存 15GB，纯 CPU
- Ollama 0.32.15（conda-forge 的 CPU-only 构建）
- 模型 `qwen2.5:1.5b` 由 Qwen 官方 **Qwen2.5-1.5B-Instruct Q4_K_M GGUF**（ModelScope）通过 Modelfile 导入

## 与“官方 blob”的差异

本机网络无法直接下载 GitHub Release，因此 Ollama 使用 conda-forge 的 CPU 包安装；模型权重来自 ModelScope 的 Qwen 官方 GGUF，而不是 `ollama pull` 的 registry 原版 blob。提示词、推理参数（temperature=0、num_predict=16、num_ctx=2048）与脚本完全一致。

这和上次 B2 val 评测是同一套环境，因此两次结果内部可比；如果 B 要求必须用 `ollama pull` 原版 blob 与官方表对比，需要在报告中注明模型来源差异。

## 说明

- 按 B 的要求，只跑了一次，没有重跑、没有换模型、没有改提示词；
- 这批文本无标签，未做任何人工标注、筛选或调参。
