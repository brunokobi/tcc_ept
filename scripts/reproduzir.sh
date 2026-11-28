#!/usr/bin/env bash
# Rebuilds every derived dataset and descriptive result from the versioned inputs
# (data/pnp, data/external, data/reference) plus the RAIS microdata and the LLM cache.
#
#   scripts/reproduzir.sh            # assumes data/interim/rais/<ano> already aggregated
#   RAIS=1 scripts/reproduzir.sh     # also downloads and aggregates RAIS 2012–2025 (hours, ~37 GB)
#
# The LLM steps read .cache/llm; without it they need OPENROUTER_API_KEY (free models only).
# Effect models are NOT run here: scripts/run_models.py stays locked until the OSF registration.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-.venv/bin/python}"

if [[ "${RAIS:-0}" == "1" ]]; then
  $PY -m tcc_aderencia.ingest.rais $(seq 2012 2025)
fi
$PY scripts/build_cycles.py                 # PNP cycle panel
$PY scripts/build_classifier.py             # TF-IDF, embeddings, path O, LLMs
$PY scripts/evaluate_test.py                # one-time test evaluation (G2), first map
$PY scripts/run_course_weights.py           # second LLM pass: multi-course w_T
$PY scripts/build_indices.py                # Q, S, B and robustness variants
$PY scripts/describe_sample.py              # included × excluded, offer selection
$PY scripts/make_figures.py                 # figures and page data
$PY scripts/run_models.py --simulado --rapido   # model pipeline check (simulated outcomes)
echo "ok: dados derivados e resultados descritivos reconstruídos"
