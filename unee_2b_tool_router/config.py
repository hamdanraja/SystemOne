import os

# ---- Decision model --------------------------------------------------
# unee            : Unee via `unee serve` (default)
# systemone_http  : call a server exposing POST /v1/systemone (vLLM / Ollama)
DECISION_BACKEND = os.getenv("DECISION_BACKEND", "unee")
DECISION_MODEL = os.getenv("DECISION_MODEL", "uneeverse/unee-2b")  # 1.88B (served as 4-bit GGUF)
DECISION_URL = os.getenv("DECISION_URL", "http://127.0.0.1:8000")

# Probabilities are a softmax over ~31 options, so a correct pick can have a
# modest top probability; 0.25 is a starting point. Tune with evaluate.py.
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.25"))


# short = first paragraph of each tool docstring (~10x fewer prompt tokens)
# full  = whole docstring (slower on CPU; may help tell similar tools apart)
DESCRIPTION_MODE = os.getenv("DESCRIPTION_MODE", "short")
