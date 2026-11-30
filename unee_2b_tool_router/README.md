# Unee-2B Tool Router

A local Python project where a small decision model (**Unee 2B**,
`uneeverse/unee-2b`, 1.88B parameters) selects one tool from a 30-tool registry,
then Qwen 3.5:0.8b (via Ollama) generates the tool arguments and explains the
result.

## Architecture

1. User enters a natural-language request.
2. `selector.py` splits multi-part requests, then asks Unee one multiple-choice
   question per segment (30 tools + `NONE`) over its `/v1/systemone` endpoint.
3. Qwen generates JSON arguments for the selected tool.
4. The Python executor invokes the mock LangChain tool.
5. Qwen explains the result.

All 30 tools in `dummy_tools.py` are simulations and return mock data.

## Step 1: start the Unee server (separate terminal)

Unee decisions run through `unee serve`, which starts llama.cpp and the Unee API
together. It needs llama.cpp installed and the 4-bit GGUF (1.27 GB).

```powershell
winget install llama.cpp
pip install unee
hf download uneeverse/unee-2b-GGUF --include "*Q4_K_M*" --local-dir models
unee serve --model models\unee-2b-Q4_K_M.gguf
```

Leave it running. Use the address it prints; the default here is
`http://127.0.0.1:8000` (set `DECISION_URL` if yours differs). Check it works:

```powershell
curl.exe -s localhost:8000/v1/systemone -H "Content-Type: application/json" -d "{\"state\":\"My card was charged twice\",\"questions\":{\"refund\":{\"type\":\"noul\",\"instructions\":\"Does the customer ask for money back?\"}}}"
```

## Step 2: run this project

```powershell
cd unee_2b_tool_router
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull qwen3.5:0.8b
python evaluate.py        # or: streamlit run app.py
```

## Settings (see `.env.example`)

| Variable | Default | Meaning |
|---|---|---|
| `DECISION_BACKEND` | `unee` | `unee` or `systemone_http` |
| `DECISION_MODEL` | `uneeverse/unee-2b` | label for output files |
| `DECISION_URL` | `http://127.0.0.1:8000` | where `unee serve` listens |
| `DESCRIPTION_MODE` | `short` | `short` = first paragraph of each tool description; `full` = whole docstring |
| `MIN_CONFIDENCE` | `0.25` | Picks below this go to `review` |

Picks also go to `review` when the model chooses `NONE` or returns an unknown
tool name. Tune `MIN_CONFIDENCE` with `evaluate.py`.

## Notes from the model card

- Apache-2.0; credit "Unee by UNEEVERSE" and keep the NOTICE file if you redistribute.
- English is strongest. Not for high-stakes decisions without human review.
- Reported CPU speed for one decision is about 2.6 s on 4 threads (a fast laptop),
  for a short prompt. Your 31-option prompt is longer, so expect slower.

## Confidence output

For every query, `evaluate.py` prints:

- `Confidence` : the confidence of each tool that was selected
- a table with the confidence of **every** tool for each query segment, highest first,
  with the selected tool marked (`<-- selected`)

The CSV keeps the original 12 columns and adds two at the end:

| Column | Example |
|---|---|
| `Actual Result Confidence` | `convert_distance=0.9342` |
| `Confidence of Each Tool` | `[1] Convert 100 kilometers to miles :: convert_distance=0.9342; convert_weight=0.0210; ...` |

Multi-tool queries list one `[n]` block per segment, separated by ` || `.
Confidences are the model's probabilities across all 31 options (30 tools + `NONE`).
The console table is long: use `python evaluate.py --top 5` (or set `EVAL_TOP=5`) to show
only the top 5; the CSV always has every tool. The Streamlit app shows the same table.

If a segment prints `no per-tool probabilities found ... answer keys: ...`, the model
returned no per-option numbers in a format this project recognises. Send that line
(it lists the keys the model did return) and the parser can be extended.

## Excel export (one column per tool)

`python evaluate.py` also saves `benchmark_<backend>_<model>.xlsx` next to the CSV.
To convert an existing CSV: `python export_excel.py benchmark_xxx.csv`.

| Sheet | Contents |
|---|---|
| `By Query` | One row per query: the original columns plus one column per tool (31 incl. `NONE`). A tool's value is the highest probability it received in any segment of that query. Bold = tool was selected. |
| `By Segment` | One row per query segment with the exact probabilities, the top tool, and whether it is in the expected set. |
| `Notes` | How to read the sheets. |

Needs the CSV produced by this version of `evaluate.py` and `pip install openpyxl`.

## Files

- `selector.py`: query splitting, tool selection, safety checks
- `decision_backends.py`: model backends and answer normalisation
- `dummy_tools.py`, `qwen_client.py`, `orchestrator.py`, `app.py`, `evaluate.py`, `config.py`

`python evaluate.py` writes `benchmark_<backend>_<model>.csv`.

## Troubleshooting

- **Connection refused:** `unee serve` is not running, or `DECISION_URL` has the wrong port.
- **`unee serve` cannot find llama.cpp:** install it (`winget install llama.cpp`) and reopen the terminal.
- **Timeouts or slow:** keep `DESCRIPTION_MODE=short`; use a GPU build of llama.cpp if you have one.
- **"Unknown or empty tool choice":** print the raw response and adjust `normalize()`.
- **Ollama connection error:** run `ollama list`; endpoint is `http://localhost:11434`.
