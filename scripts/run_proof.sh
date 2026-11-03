#!/bin/bash
# Standalone execution wrapper for observational climatology verification
PYTHON_EXE="/Users/saptarshisadhu/miniconda3/envs/EDA/bin/python"
if [ ! -f "$PYTHON_EXE" ]; then
    PYTHON_EXE="python3"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Executing verify_climatology_metrics.py..."
$PYTHON_EXE "verify_climatology_metrics.py"
echo "Executing evaluate_chronological_forecasting.py..."
$PYTHON_EXE "evaluate_chronological_forecasting.py"
echo "Execution finished with status: $?"
