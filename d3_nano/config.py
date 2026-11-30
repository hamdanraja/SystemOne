import os

# ---- Decision model --------------------------------------------------
# d3_transformers : load a System One model locally via Hugging Face
# systemone_http  : call a server exposing POST /v1/systemone (vLLM / Ollama)
# laya            : the original Laya router (kept for A/B comparison)
DECISION_BACKEND = os.getenv("DECISION_BACKEND", "d3_transformers")
DECISION_MODEL = os.getenv("DECISION_MODEL", "vllm-sr/d3-nano")  # ~2.2B
DECISION_DEVICE = os.getenv("DECISION_DEVICE", "")  # "", "cpu" or "cuda"
DECISION_URL = os.getenv("DECISION_URL", "http://localhost:8000")

# D3 has no built-in abstain, so low-confidence picks go to review.
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.50"))

LAYA_PRELOAD = os.getenv("LAYA_PRELOAD", "false").lower() == "true"

# short = first paragraph of each tool docstring (~10x fewer prompt tokens)
# full  = whole docstring (slower on CPU; may help tell similar tools apart)
DESCRIPTION_MODE = os.getenv("DESCRIPTION_MODE", "short")
