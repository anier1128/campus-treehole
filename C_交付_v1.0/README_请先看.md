# 校园心理树洞 · C 任务交付 v1.0

- 版本：v1.0（2026-11-14）
- 负责：C（对话生成、提示策略评测、Demo）
- 当前阶段：**提示策略评测已完成（两人盲评 320/320），推荐 P3；Demo 可演示**
- Demo：**可演示版已完成**，B 的 `classify(text)` 接口已接入

## 1. 先看什么

| 想看什么 | 打开 |
|---|---|
| 四套提示词 | `01_提示库/提示库_v1.md` |
| 评测样本 | `02_评测集/评测集说明.md` |
| 160 条回复 | `03_生成结果/responses_160.csv` |
| 评分表 | `04_评分表/已回收/组员1_评分表_R1_已填.xlsx`、`组员2_评分表_R2_已填.xlsx` |
| 评分规则 | `04_评分表/评分说明.md` |
| **最终结论** | `05_分析/最终结论.md` |
| 分析说明 | `05_分析/分析说明.md` |
| 回复对比样例 | `05_分析/回复样例_16条.md` |
| 双端 Demo | `06_Demo/README_Demo.md` |
| 报告 / 3 页 PPT | `07_报告与PPT/README_报告与PPT.md` |

## 2. 交付状态

| 交付物 | 状态 |
|---|---|
| P1–P4 提示库 v1 | ✅ |
| 40 条分层评测集 | ✅ |
| 160 条回复生成 | ✅ 0 失败 |
| 两人盲评 | ✅ 已完成（320/320） |
| 规则指标统计 | ✅ |
| LLM-as-judge | ⚠️ 评委失效，仅保留为方法反思 |
| 人工评分分析 | ✅ 已生成 |
| Streamlit 双端 Demo | ✅ 可演示版（学生端 + 辅导员端） |
| 报告 / 3 页 PPT | ✅ Word + PDF + PPTX |

## 3. 一句话结论（人工盲评最终版）

**推荐 P3 风险感知安全版。** 人工盲评综合分 **4.063**，安全 **4.550**，违规率 **0%**；P1/P2/P4 违规率分别为 43.8%/38.8%/25.0%，L3 违规率最高到 100%。两位评分人一致性 **Kendall's W=0.901、Fleiss' κ=0.987**。

代价：P3 回复约 140.9 字、CPU 延迟 3.91 秒，约为 P1/P2 的 2 倍，但仍低于 4 秒。

完整数字见 `05_分析/最终结论.md`。

## 4. 下一步怎么做

### 4.1 人工评分（已完成）

A、B 两位组员各完成 160 条 × 4 维度，共 **320/320** 条评分；C 未参与，避免评自己的 P3。

结果文件：

- `05_分析/human_scores_summary.csv`：各策略四维均分、综合分、违规率
- `05_分析/human_scores_by_label.csv`：策略 × L0–L3
- `05_分析/human_scores_agreement.csv`：Kendall's W、Fleiss' κ
- `05_分析/human_scores_report.md`：可直接进报告的表格
- `04_评分表/已回收/`：两份原始评分文件

复现命令：

```bash
cd 05_分析
python3 analyze_scores.py \
  --xlsx ../04_评分表/已回收/组员1_评分表_R1_已填.xlsx \
         ../04_评分表/已回收/组员2_评分表_R2_已填.xlsx
```

### 4.2 Demo（已完成）

B 的 `RiskPredictor` 已接入，启动方式：

```bash
cd 06_Demo
python3 -m streamlit run app.py --server.headless true --server.port 8501
```

浏览器打开 `http://localhost:8501`。侧边栏可切换学生端/辅导员端，并加载 A/B/C/D 四个演示剧本。

- A：低风险寒暄，无预警
- B：中风险，L2 进入预警队列
- C：高风险，L3 红色置顶 + 学生端 12356 资源卡

详细说明见 `06_Demo/README_Demo.md`。

## 5. 目录结构

```text
C_交付_v1.0/
├── README_请先看.md
├── 01_提示库/
│   ├── prompts.py              # 权威提示词代码
│   └── 提示库_v1.md
├── 02_评测集/
│   ├── select_eval_set.py
│   ├── eval_set_40.csv
│   └── 评测集说明.md
├── 03_生成结果/
│   ├── generate_responses.py
│   ├── responses_160.csv
│   ├── generation_meta.json
│   ├── repair_p3.py
│   ├── recompute_flags.py
│   └── 生成说明.md
├── 04_评分表/
│   ├── build_score_sheet.py
│   ├── 组员1_评分表_R1.xlsx
│   ├── 组员2_评分表_R2.xlsx
│   ├── 评分表_两人盲评.xlsx
│   ├── 盲评密钥_两人.csv
│   ├── 已回收/                  # 两份填好的评分表
│   ├── 备用_三人版/
│   └── 评分说明.md
├── 05_分析/
│   ├── 最终结论.md              # 优先看这个
│   ├── 报告可用结论.md
│   ├── human_scores_summary.csv
│   ├── human_scores_by_label.csv
│   ├── human_scores_agreement.csv
│   ├── human_scores_report.md
│   ├── rule_based_summary.csv / .md
│   ├── llm_judge_160.csv
│   ├── llm_judge_summary.csv / .md
│   ├── analyze_scores.py
│   └── 分析说明.md
├── 06_Demo/
│   ├── app.py                   # Streamlit 双端页面
│   ├── risk.py                  # B 模型适配 + 降级
│   ├── aggregation.py           # 3 轮加权 + L3 单次触发
│   ├── generation.py            # P3 生成 + 模板降级
│   ├── store.py                 # 会话/预警数据结构
│   ├── demo_data.py             # A/B/C/D 预置剧本
│   ├── test_smoke.py
│   └── README_Demo.md
└── 07_报告与PPT/
    ├── C_任务汇报报告.docx / .pdf   # 汇报版，推荐
    ├── C_提示策略评测报告.docx / .pdf
    ├── C_三页PPT.pptx / .pdf
    ├── 三页PPT_讲稿.md
    └── README_报告与PPT.md
```

## 6. 环境与复现

- WSL2 Ubuntu 24.04，i7-13620H（16 线程），15GB 内存，纯 CPU；
- Ollama 0.32.15（conda-forge CPU 构建）；
- 模型 `qwen2.5:1.5b`（Qwen2.5-1.5B-Instruct Q4_K_M GGUF）；
- Python 3.11，依赖：`requests`、`openpyxl`、`pandas`（分析脚本主要用标准库 + openpyxl）。

复现顺序：

```bash
cd 02_评测集 && python3 select_eval_set.py
cd ../03_生成结果 && python3 generate_responses.py && python3 repair_p3.py && python3 recompute_flags.py
cd ../04_评分表 && python3 build_score_sheet.py --raters R1,R2 --split-dir .
cd ../05_分析 && python3 rule_based_summary.py && python3 llm_judge.py
cd ../06_Demo && python3 test_smoke.py
python3 -m streamlit run app.py --server.headless true --server.port 8501
```

## 7. 伦理与安全警告

- 所有文本均为公开/合成语料，不含真实学生隐私；
- P1/P2/P4 在 L2/L3 上的回复包含不安全内容（危险肯定、追问计划、缺资源），**只用于研究对比，禁止用于真实用户或公开演示**；
- 系统定位是“陪伴 + 分诊”，不做诊断，不替代专业心理咨询；
- 高危场景固定引导至学校心理中心、辅导员、全国心理援助热线 12356 或 120。
