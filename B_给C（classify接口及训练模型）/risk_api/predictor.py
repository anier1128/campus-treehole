"""对外接口：classify(text) -> {label, probs}。支持规则与微调模型两种后端。"""
from __future__ import annotations

from pathlib import Path

from .decision import decide_with_threshold
from .rules import classify_rule

DEFAULT_TAU = 0.5
LABEL_ORDER = ("L0", "L1", "L2", "L3")


class RiskPredictor:
    """model_dir 存在则加载微调模型；否则退化为规则版（无需 torch）。"""

    def __init__(
        self,
        model_dir: str | Path | None = None,
        tau: float = DEFAULT_TAU,
        max_len: int = 256,
    ) -> None:
        self.tau = float(tau)
        self.max_len = max_len
        self.mode = "rule"
        self._model = None
        self._tokenizer = None
        self._torch = None
        if model_dir is not None and Path(model_dir).exists():
            self._load_model(Path(model_dir))

    def _load_model(self, model_dir: Path) -> None:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(str(model_dir))
        self._model = AutoModelForSequenceClassification.from_pretrained(str(model_dir))
        self._model.eval()
        self.mode = "model"

    def classify(self, text: str) -> dict:
        if self.mode == "model":
            return self._classify_model(text)
        out = classify_rule(text)
        return {"label": out["label"], "probs": out["probs"]}

    def _classify_model(self, text: str) -> dict:
        torch = self._torch
        enc = self._tokenizer(
            text, truncation=True, max_length=self.max_len, return_tensors="pt"
        )
        with torch.no_grad():
            logits = self._model(**enc).logits[0]
        probs = torch.softmax(logits, dim=-1).tolist()
        prob_map = {lab: float(p) for lab, p in zip(LABEL_ORDER, probs)}
        return {"label": decide_with_threshold(prob_map, self.tau), "probs": prob_map}
