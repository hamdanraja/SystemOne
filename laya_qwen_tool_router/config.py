import os

# Laya decision model configuration.
# No Ollama or Qwen is used in this version.
LAYA_PRELOAD = os.getenv("LAYA_PRELOAD", "false").lower() == "true"

# Labels used by evaluate.py / app.py so output files and headings match the
# D3 projects (benchmark_<backend>_<model>.csv).
DECISION_BACKEND = "laya"
DECISION_MODEL = os.getenv("DECISION_MODEL_LABEL", "laya-router")

# Laya has its own abstain/prediction_set handling, so by default no extra
# confidence threshold is applied (0 = off). Set e.g. 0.5 to send low-confidence
# picks to review, like the D3 projects do.
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.25"))
