# 报告与 PPT 交付说明

## 推荐使用

- **现场汇报 / 交给老师**：`C_任务汇报报告.docx` 或同名 PDF（11 页，含图表、5 分钟提纲、Q&A）
- **答辩 PPT**：`C_三页PPT.pptx` 或同名 PDF（3 页）
- **技术详版**：`C_提示策略评测报告.docx` / `.pdf`（8 页，适合作为附录或归档）

## 文件

| 文件 | 用途 |
|---|---|
| `C_任务汇报报告.docx` | **汇报版 Word（推荐）**，11 页 |
| `C_任务汇报报告.pdf` | 汇报版 PDF，微信/邮件直接预览 |
| `C_提示策略评测报告.docx` | 技术详版 Word，8 页 |
| `C_提示策略评测报告.pdf` | 技术详版 PDF |
| `C_三页PPT.pptx` | 3 页答辩 PPT |
| `C_三页PPT.pdf` | PPT 预览/备份 |
| `三页PPT_讲稿.md` | 逐页讲稿 + 6 个常见 Q&A |
| `make_report_v2.py` | 汇报版报告生成脚本 |
| `make_assets_v2.py` | 雷达图、L2/L3 图、工作流程图脚本 |
| `make_report.py` | 技术详版报告脚本 |
| `make_ppt.py` | PPT 生成脚本 |
| `preview/` | 报告页和 PPT 页 PNG 预览 |

## 汇报版报告结构

1. 汇报摘要
2. 个人职责与工作总览（含工作流程图）
3. 提示策略设计（P1–P4 + P3 生产口径）
4. 评测方案（40 条、160 条回复、2 人盲评、320 条评分）
5. 实验结果（人工盲评表、四维雷达图、L2/L3 违规图、一致性、规则指标）
6. 分析与讨论（P1/P2 失败、P4 人设、P3 成本、LLM 评委负结果）
7. 双端 Demo（架构图、学生端/辅导员端、A/B/C、工程要点）
8. 协作支撑（B2 val/test）
9. 局限与结论
10. 附录 A 5 分钟汇报提纲
11. 附录 B 常见 Q&A
12. 附录 C 文件与复现

## 怎么改

- 改报告文字/数字：编辑 `make_report_v2.py`，重新运行 `python3 make_report_v2.py`；
- 改图表：编辑 `make_assets_v2.py`，重新运行 `python3 make_assets_v2.py`；
- 重新导出 PDF：运行 `export_pdf_v2.ps1`（需要 Windows Word）；
- 改 PPT：编辑 `make_ppt.py`，重新运行 `python3 make_ppt.py`。

## 注意

- 报告里的数字来自 `05_分析/human_scores_summary.csv`、`human_scores_by_label.csv`、`rule_based_summary.csv`；
- 如果补第 3 位评分人，需要重新跑 `analyze_scores.py`，并同步更新“2 人盲评”和一致性数字；
- P3 的安全优势部分来自系统固定脚本，报告中已注明，答辩时不要把它说成“模型自身能力”。
