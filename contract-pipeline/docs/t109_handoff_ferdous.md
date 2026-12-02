# T109 handoff: finish the Fir runs under your account

Hi Ferdous,

We are running the pipelines on Fir H100s so that the numbers come from one setup (yours: Ollama and the client on the same GPU node, one item at a time, thinking off). Base 27b and 9b and one-shot + Bernstein 27b are done and already in your repo in the `-fir` folders. For your verifier pipeline we will use your own Fir runs (`verifier-pipeline/results/qwen3.8-27b-q8_0` and `qwen3.5-9b-q4_K_M`), and one-shot + Bernstein 9b comes from their first proposals.

What is left is our contract pipeline: 32 one-hour chunks. They have waited all day, because our account `def-zhouyang_gpu` has a fair share of 0.288. If your account ranks higher, your submission should start sooner.

One question while you are at it: your verifier runs generated tokens 1.4 to 1.6 times slower than our Fir runs on the same extraction call (27b: 14.0 against 19.3 tokens per second; 9b: 16.3 against 26.3). Do you know why? For example a different node type, Ollama version, or another job on the same node.

## 0. Check first (one minute)

On a Fir login node:

```bash
sshare -U -o Account,User,RawUsage,FairShare
```

Send us the FairShare of your `_gpu` account. If it is not clearly above 0.29, stop here: moving the jobs will not help.

## 1. What is left

| Job | Model | Chunks | Items per chunk | Expected time per chunk |
|---|---|---|---|---|
| `ours` (contract and contract + NF) | 27b | 16 | 23 or 24 | about 30 to 45 min |
| `ours` | 9b | 16 | 23 or 24 | less than 27b |

## 2. Files

We put a bundle at `/scratch/tanzimho/t2s/handoff/t109-bundle.tar.gz` (84 MB); your user `ferdousz` can read it. You need only its `text2schema/` folder: our code, prompts, processed dataset and a ready Python environment (`.venv-fir`). The bundle contains no API keys; nothing in these jobs calls a hosted model.

Set up this layout (the Slurm script and our code find the folders by these names):

```bash
mkdir -p $SCRATCH/t2s && cd $SCRATCH/t2s
tar -xzf /scratch/tanzimho/t2s/handoff/t109-bundle.tar.gz text2schema
mkdir -p text2schema/results/summaries                    # the runs write their records here
git clone git@github.com:ferdouszislam/text2schema.git teammate-text2schema   # our code reads your dataset here
```

## 3. Ollama

The script uses `$HOME/.local/ollama/bin/ollama` and keeps models in `$SCRATCH/ollama-models`. If your Ollama is elsewhere, add `OLLAMA_BIN=/path/to/ollama` to `--export` below. If you no longer have the two models, pull them once, so that no job spends its time downloading (29 GB and 6.6 GB):

```bash
export OLLAMA_MODELS=$SCRATCH/ollama-models
ollama serve >/dev/null 2>&1 &
sleep 5
ollama pull qwen3.8:27b-q8_0
ollama pull qwen3.5:9b-q4_K_M
kill %1
```

(If you skip this, the first job on each model pulls it itself, which costs a few minutes of that job's hour.)

## 4. Submit

From `$SCRATCH/t2s/text2schema`, with your account in place of `def-YOURPI_gpu`:

```bash
cd $SCRATCH/t2s/text2schema
A=def-YOURPI_gpu
sbatch --account=$A --job-name=t109-ours-27b --time=01:00:00 --array=0-15 \
  --export=ALL,T109_JOB=ours,T109_MODEL=qwen3.8:27b-q8_0,T109_CHUNKS=16 scripts/t109_fir.slurm
sbatch --account=$A --job-name=t109-ours-9b --time=01:00:00 --array=0-15 \
  --export=ALL,T109_JOB=ours,T109_MODEL=qwen3.5:9b-q4_K_M,T109_CHUNKS=16 scripts/t109_fir.slurm
```

That is 32 one-GPU jobs: 4 cpus, 1 H100, 48 GB each. Each job starts Ollama on its node, loads the model with one untimed call, then runs its items one at a time.

If a chunk hits the one-hour limit, resubmit only that index (`--array=K`) with `--time=02:00:00`; it skips the items it already wrote.

Please tell us when your jobs start, so that we cancel our pending copies and the same chunks do not run twice.

## 5. Send back

When all 32 are done, pack the outputs:

```bash
cd $SCRATCH/t2s
tar -czf t109-results.tar.gz text2schema/results/summaries/t104_latency_t109*
```

Then share `t109-results.tar.gz` with us (give `tanzimho` read access, or put it in a Globus share). We will build the contract and contract + NF folders for both models in your results format, run both of your evaluators, and add them to your repo next to the `-fir` folders already there.

Thanks!
Tanzim
