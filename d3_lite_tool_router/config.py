import os

DECISION_BACKEND = os.getenv("DECISION_BACKEND", "d3_transformers")
DECISION_MODEL = os.getenv("DECISION_MODEL", "vllm-sr/d3-lite")  # 0.85B
DECISION_DEVICE = os.getenv("DECISION_DEVICE", "")  # "", "cpu" or "cuda"
DECISION_URL = os.getenv("DECISION_URL", "http://localhost:8000")

MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.50"))
DESCRIPTION_MODE = os.getenv("DESCRIPTION_MODE", "short")
