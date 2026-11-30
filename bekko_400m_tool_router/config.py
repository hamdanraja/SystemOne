import os

DECISION_BACKEND = os.getenv("DECISION_BACKEND", "bekko")
DECISION_MODEL = os.getenv("DECISION_MODEL", "hotchpotch/bekko-system-one-v0-400m")  # 395M
DECISION_DEVICE = os.getenv("DECISION_DEVICE", "")  # "", "cpu" or "cuda"
DECISION_URL = os.getenv("DECISION_URL", "http://localhost:8765")

MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.25"))
DESCRIPTION_MODE = os.getenv("DESCRIPTION_MODE", "short")
