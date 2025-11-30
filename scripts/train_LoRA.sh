#!/usr/bin/env bash
set -e

BASE_MODEL="/Users/rpandey/DevHub/OlfactaIQ/model/qwne2_3B"
DATA_DIR="/Users/rpandey/DevHub/OlfactaIQ/data/sft"
ADAPTER_DIR="/Users/rpandey/DevHub/OlfactaIQ/model/olfactaiq-lora"

python -m mlx_lm.lora \
  --model "$BASE_MODEL" \
  --train \
  --data "$DATA_DIR" \
  --fine-tune-type lora \
  --batch-size 1 \
  --iters 1000 \
  --adapter-path "$ADAPTER_DIR" \
  #--mask-prompt
