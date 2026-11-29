"""Outcome-First research spike. All artifacts under /workspace so they survive
container recycling (site-packages in the image do not persist; /workspace does)."""
import os

os.environ.setdefault("HF_HOME", "/workspace/.cache/huggingface")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
