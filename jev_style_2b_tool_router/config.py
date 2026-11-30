import os

# ---- Decision model --------------------------------------------------
# jev_style       : Jev-Style models via the jev-style package, in-process (default)
# systemone_http  : call a server exposing POST /v1/systemone (vLLM / Ollama)
DECISION_BACKEND = os.getenv("DECISION_BACKEND", "jev_style")
DECISION_MODEL = os.getenv("DECISION_MODEL", "chaoliangUNSW/Jev-Style-2B-Decision-v3")  # 1.88B
DECISION_URL = os.getenv("DECISION_URL", "http://127.0.0.1:8765")

# Probabilities are a softmax over ~31 options, so a correct pick can have a
# modest top probability; 0.25 is a starting point. Tune with evaluate.py.
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.25"))


# short = first paragraph of each tool docstring (~10x fewer prompt tokens)
# full  = whole docstring (slower on CPU; may help tell similar tools apart)
DESCRIPTION_MODE = os.getenv("DESCRIPTION_MODE", "short")
