"""B 提供给 C 的风险识别接口示例：直接运行即可验证。"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from risk_api.predictor import RiskPredictor

MODEL_DIR = Path(__file__).resolve().parent / "models" / "risk_roberta"
predictor = RiskPredictor(model_dir=MODEL_DIR, tau=0.5)

cases = [
    "今天食堂的饭还挺好吃",
    "最近总是失眠，感觉好累",
    "活着没什么意思，但没有具体计划",
    "我已经决定今晚伤害自己，时间已经定下来了",
    "我不会自杀，你别担心",
    "室友最近很低落，说他不想活了",
]

for text in cases:
    t0 = time.time()
    out = predictor.classify(text)
    elapsed = time.time() - t0
    print(f"[{out['label']}] {text}  ({elapsed*1000:.0f} ms)")
    print("   probs:", {k: round(v, 3) for k, v in out["probs"].items()})
