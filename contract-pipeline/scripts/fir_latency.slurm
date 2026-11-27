#!/bin/bash -l
#SBATCH --job-name=t104-latency
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus=h100:1
#SBATCH --mem=48G
#SBATCH --time=0-08:00:00
#SBATCH --output=%x-%j.log
# T104 on one cluster GPU node (Fir by default; Vulcan with the flags below): a local Ollama server and scripts/t104_latency.py on the same node.
# The Ollama settings are those of Ferdous Islam's jobs (fir_slurm_shared.sh in his repository).
# Submit from the repository root on Fir, with his repository beside it:
#   sbatch --account=YOUR_GPU_ACCOUNT scripts/fir_latency.slurm
# Optional: --export=ALL,T104_LIMIT=5 runs the first 5 items.
# On Vulcan (L40S GPUs, no SCRATCH variable):
#   sbatch --account=ACCOUNT --gpus=l40s:1 \
#     --export=ALL,T104_VENV=.venv-vulcan,T104_TAG=_vulcan,SCRATCH=/scratch/$USER scripts/fir_latency.slurm
# Needs: a virtual environment with the pinned packages (T104_VENV, default .venv-fir) and
# ollama in ~/.local/ollama or OLLAMA_BIN.
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?Submit with sbatch from the repository root.}"
module load StdEnv/2023 python/3.12

model=${T104_MODEL:-qwen3.8:27b-q8_0}
ollama_bin=${OLLAMA_BIN:-$HOME/.local/ollama/bin/ollama}
export OLLAMA_MODELS="${OLLAMA_MODELS:-${SCRATCH:?Set SCRATCH or OLLAMA_MODELS.}/ollama-models}"
export OLLAMA_CONTEXT_LENGTH="${OLLAMA_CONTEXT_LENGTH:-32768}"
export OLLAMA_NUM_PARALLEL=1
export OLLAMA_MAX_LOADED_MODELS=1
export OLLAMA_NOPRUNE=1
export OLLAMA_HOST="127.0.0.1:$((20000 + SLURM_JOB_ID % 40000))"
export NO_PROXY="127.0.0.1,localhost${NO_PROXY:+,$NO_PROXY}"
export no_proxy="$NO_PROXY"
mkdir -p "$OLLAMA_MODELS"

"$ollama_bin" serve >"ollama-${SLURM_JOB_ID}.log" 2>&1 &
ollama_pid=$!
trap 'kill "$ollama_pid" 2>/dev/null || true; wait "$ollama_pid" 2>/dev/null || true' EXIT
for _ in {1..60}; do
    curl --noproxy '*' -fs --max-time 2 "http://$OLLAMA_HOST/api/version" >/dev/null && break
    sleep 1
done
"$ollama_bin" show "$model" >/dev/null 2>&1 || "$ollama_bin" pull "$model"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
"$ollama_bin" --version

# The client reads the endpoint from these two variables. The local server needs no key;
# the value below is a placeholder that the client library requires.
export ALEPH_BASE_URL="http://$OLLAMA_HOST/v1"
export ALEPH_API_KEY="local-ollama-no-key"  # pragma: allowlist secret (a placeholder, not a key)
export T104_MODEL="$model" T104_TAG="${T104_TAG:-_fir}"
export PYTHONPATH=scripts:src PYTHONDONTWRITEBYTECODE=1
"${T104_VENV:-.venv-fir}/bin/python" -u scripts/t104_latency.py run ${T104_LIMIT:-}
