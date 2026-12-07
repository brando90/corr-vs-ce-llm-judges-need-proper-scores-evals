# Source before every Experiment 80 command: no paid-API keys, offline Hugging Face, writable cache on /lfs.
unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY
export HF_HOME=/lfs/skampere1/0/brando9/.cache/huggingface HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export PY=/lfs/skampere1/0/brando9/uv_envs/veribench/bin/python
# PYTHONPATH from the login profile points at a Python 3.12 site-packages that breaks this 3.11 env (zstandard)
export PYTHONPATH=
export PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false
