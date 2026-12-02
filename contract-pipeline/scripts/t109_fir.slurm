#!/bin/bash -l
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus=h100:1
#SBATCH --mem=48G
#SBATCH --array=0-7
#SBATCH --output=%x-%A_%a.log
# T109: every pipeline on Fir, one H100 per chunk (8 chunks, T109_CHUNKS), Ollama and the client on the same node, one
# item at a time, so all latencies share one setup (that of Ferdous Islam's runs).
# T109_JOB:
#   base      his base pipeline (one call writes the SQL), his launcher, in $T2S/his
#   verifier  his verifier pipeline, at most 10 proposals, his launcher, in $T2S/his
#   oneshot1  his verifier pipeline cut at one proposal (extraction + first proposal), in
#             $T2S/his-os1; scripts/t109_collect.py adds Bernstein synthesis (one-shot+Bernstein)
#   ours      contract and contract+nf (scripts/t104_latency.py with T104_PIPES=ours)
# T109_TEST=1: a smoke test on two items per chunk.
# T109_MODEL: an Ollama tag, qwen3.8:27b-q8_0 or qwen3.5:9b-q4_K_M.
# Submit from $T2S/text2schema (T2S=/scratch/$USER/t2s):
#   sbatch --account=def-zhouyang_gpu --job-name=t109-ours-27b --time=08:00:00 \
#     --export=ALL,T109_JOB=ours,T109_MODEL=qwen3.8:27b-q8_0 scripts/t109_fir.slurm
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?Submit with sbatch from the text2schema root.}"
module load StdEnv/2023 python/3.12

job=${T109_JOB:?Set T109_JOB.}
model=${T109_MODEL:?Set T109_MODEL.}
k=${SLURM_ARRAY_TASK_ID:?Submit as an array 0-7.}
chunks=${T109_CHUNKS:-8}
t2s=$(dirname "$PWD")
ollama_bin=${OLLAMA_BIN:-$HOME/.local/ollama/bin/ollama}
export OLLAMA_MODELS="${OLLAMA_MODELS:-$SCRATCH/ollama-models}"
export OLLAMA_CONTEXT_LENGTH=32768 OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_NOPRUNE=1
export OLLAMA_HOST="127.0.0.1:$((20000 + SLURM_JOB_ID % 40000))"
export NO_PROXY="127.0.0.1,localhost${NO_PROXY:+,$NO_PROXY}" no_proxy="127.0.0.1,localhost"
mkdir -p "$OLLAMA_MODELS"
api="http://$OLLAMA_HOST"

"$ollama_bin" serve >"ollama-${SLURM_JOB_ID}.log" 2>&1 &
ollama_pid=$!
trap 'kill "$ollama_pid" 2>/dev/null || true; wait "$ollama_pid" 2>/dev/null || true' EXIT
for _ in {1..60}; do
    curl --noproxy '*' -fs --max-time 2 "$api/api/version" >/dev/null && break
    sleep 1
done
"$ollama_bin" show "$model" >/dev/null 2>&1 || "$ollama_bin" pull "$model"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
echo "job $job model $model chunk $k node $(hostname)"
# Load the model before the first timed item (t104 does the same with one untimed call).
curl --noproxy '*' -fs --max-time 600 "$api/api/generate" \
    -d "{\"model\": \"$model\", \"prompt\": \"ready\", \"stream\": false, \"think\": false}" \
    >/dev/null && echo "model loaded"

# The 375 cleaned items in contiguous chunks, as in Ferdous's fir_slurm_shared.sh (he used 4;
# 8 shorter chunks start sooner in a full queue).
n=375 size=$((n / chunks)) extra=$((n % chunks))
start=$((k * size + (k < extra ? k : extra) + 1))
end=$((start + size + (k < extra ? 1 : 0) - 1))
limit=""
if [[ -n ${T109_TEST:-} ]]; then  # smoke test: two items of the chunk (his) or of all (ours)
    end=$((start + 1)) limit=8
fi

case "$job" in
base | verifier | oneshot1)
    dir=$t2s/his; pipe=$job; iters=10
    [[ $job == oneshot1 ]] && dir=$t2s/his-os1 && pipe=verifier && iters=1
    cd "$dir"
    .venv/bin/python -u run_pipeline.py --pipeline "$pipe" --backend ollama --model "$model" \
        --api-base "$api" --api-key "" --max-iterations "$iters" \
        --start-index "$start" --end-index "$end" || [[ $? -eq 1 ]]
    ;;
ours)
    export ALEPH_BASE_URL="$api/v1"
    export ALEPH_API_KEY="local-ollama-no-key"  # pragma: allowlist secret (a placeholder, not a key)
    export T104_MODEL="$model" T104_TAG="_t109_${model//[:.]/-}" T104_PIPES=ours
    export T104_SHARE=$chunks T104_PART="$k" PYTHONPATH=scripts:src PYTHONDONTWRITEBYTECODE=1
    .venv-fir/bin/python -u scripts/t104_latency.py run $limit
    ;;
*)
    echo "Unknown T109_JOB $job" >&2
    exit 2
    ;;
esac
