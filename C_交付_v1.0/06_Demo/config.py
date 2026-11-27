# -*- coding: utf-8 -*-
"""Demo 的路径与运行参数。"""
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
ROOT = DEMO_DIR.parent
PROJECT_ROOT = ROOT.parent

# B 的接口包（文件夹名含全角括号，用 Path 处理）
B_DIR = PROJECT_ROOT / "B_给C（classify接口及训练模型）"
MODEL_DIR = B_DIR / "models" / "risk_roberta"

# C 的提示库
PROMPT_DIR = ROOT / "01_提示库"

# 本地生成模型
OLLAMA_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL = "qwen2.5:1.5b"

# B 冻结的 L3 阈值
TAU = 0.5
