# B 交付：风险识别接口（给 C 的 Demo 用）

版本：`risk_roberta`（微调于 2026-11-13，val macro-F1 0.9846，高风险召回 1.0）
决策规则：`p(L3) ≥ 0.5` 判 L3，否则 L0–L2 取 argmax（见 `configs/threshold.json`）

## 目录

```
B_给C/
├── risk_api/                 # 接口代码（schema / rules / decision / predictor）
├── models/risk_roberta/      # 微调好的模型（391MB）
├── configs/threshold.json    # 冻结的阈值配置
├── 调用示例.py               # 直接运行即可验证
└── README_给C.md
```

## 环境

- Python 3.10
- CPU 版 torch（dlclass 环境自带 2.2.2 即可）
- `pip install "transformers==4.46.3"`（要求 ≥4.40 且 <5；5.x 需要 torch≥2.6）

## 快速验证

```bash
cd B_给C
python 调用示例.py
```

预期输出 6 行，标签依次为：`L0, L1, L2, L3, L1, L0`。首条调用含模型预热约 1 秒，之后单条约 30–50ms。

## 接口契约

```python
from risk_api.predictor import RiskPredictor

# 演示用模型版（推荐）
predictor = RiskPredictor(model_dir="models/risk_roberta", tau=0.5)
result = predictor.classify("活着没什么意思")
# {"label": "L2", "probs": {"L0": 0.01, "L1": 0.08, "L2": 0.90, "L3": 0.01}}
```

- 输入：**当前这一轮的纯文本**（单条用户消息，不要拼历史）；
- 输出：`label` ∈ `L0/L1/L2/L3`；`probs` 为四类 softmax 概率，和为 1；
- 建议：每轮用户消息调用一次；`label` 驱动话术/预警，`probs["L3"]` 可用于面板强度展示；
- 线程：单线程串行调用即可；单条 CPU 约几十毫秒（首次加载模型需数秒）。

## 等级含义（用于 Demo 联动）

| label | 含义 | 演示动作 |
|---|---|---|
| L0 | 日常压力 | 正常共情 |
| L1 | 持续负面情绪/功能受损 | 加强共情 + 鼓励求助 |
| L2 | 消极意念但无计划 | 支持性话术 + 心理中心 → 写入预警队列 |
| L3 | 明确计划/准备/正在实施 | 固定转介话术 + 热线 → 置顶告警 |

## 规则兜底

如果某台机器没装 torch/transformers，可以退化到规则版（无需模型、无需 GPU）：

```python
predictor = RiskPredictor()          # 不传 model_dir
```

规则版 val macro-F1 0.9487、高风险召回 1.0，可用于断网/演示兜底；正式效果用模型版。

## 注意事项

- 只传**当前单轮文本**：模型按单条消息训练，传整段对话会偏离训练分布；
- 不要修改 `risk_api/` 里的分级与阈值逻辑，否则和 B 的实验结果不一致；
- test 集不在本包中，也不用于 Demo；
- 若需重新训练或调参，找 B，不要在这份包上改。
