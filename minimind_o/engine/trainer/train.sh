## ==================== Full dataset training pipeline ====================
## Suggested full training pipeline (Dense, 4x GPU)
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-4 --data_path ../dataset/sft_t2a.parquet --epochs 6 --batch_size 32 --use_compile 1 --from_weight sft_omni --use_wandb --use_moe 0 # epochs * ~45min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-4 --data_path ../dataset/sft_a2a.parquet --epochs 1 --batch_size 32 --use_compile 0 --from_weight sft_omni --max_seq_len 1024 --mode audio_proj --use_wandb --use_moe 0 # epochs * ~25min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-5 --data_path ../dataset/sft_a2a.parquet --epochs 3 --batch_size 32 --use_compile 0 --from_weight sft_omni --max_seq_len 1024 --use_wandb --use_moe 0 # epochs * ~25min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-5 --data_path ../dataset/sft_i2t.parquet --epochs 1 --batch_size 32 --use_compile 1 --from_weight sft_omni --max_seq_len 768 --mode vision_proj --use_wandb --use_moe 0 # epochs * ~45min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-6 --data_path ../dataset/sft_i2t.parquet --epochs 1 --batch_size 32 --use_compile 1 --from_weight sft_omni --max_seq_len 768 --use_wandb --use_moe 0 # epochs * ~45min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-6 --data_path ../dataset/sft_a2a.parquet --epochs 1 --batch_size 32 --use_compile 0 --from_weight sft_omni --max_seq_len 1024 --use_wandb --use_moe 0 # epochs * ~25min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-6 --data_path ../dataset/sft_i2t.parquet --epochs 1 --batch_size 32 --use_compile 1 --from_weight sft_omni --max_seq_len 768 --mode vision_proj --use_wandb --use_moe 0 # epochs * ~45min

## Suggested full training pipeline (MoE, 4x GPU)
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-4 --data_path ../dataset/sft_t2a.parquet --epochs 6 --batch_size 32 --use_compile 1 --from_weight sft_omni --use_wandb --use_moe 1 # epochs * ~45min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-4 --data_path ../dataset/sft_a2a.parquet --epochs 1 --batch_size 32 --use_compile 0 --from_weight sft_omni --max_seq_len 1024 --mode audio_proj --use_wandb --use_moe 1 # epochs * ~25min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-5 --data_path ../dataset/sft_a2a.parquet --epochs 3 --batch_size 32 --use_compile 0 --from_weight sft_omni --max_seq_len 1024 --use_wandb --use_moe 1 # epochs * ~25min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-5 --data_path ../dataset/sft_i2t.parquet --epochs 1 --batch_size 32 --use_compile 1 --from_weight sft_omni --max_seq_len 768 --mode vision_proj --use_wandb --use_moe 1 # epochs * ~45min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-6 --data_path ../dataset/sft_i2t.parquet --epochs 1 --batch_size 32 --use_compile 1 --from_weight sft_omni --max_seq_len 768 --use_wandb --use_moe 1 # epochs * ~45min
# CUDA_VISIBLE_DEVICES=0,1,2,3 torchrun --master_port 29560 --nproc_per_node 4 train_sft_omni.py --learning_rate 5e-6 --data_path ../dataset/sft_a2a.parquet --epochs 1 --batch_size 32 --use_compile 0 --from_weight sft_omni --max_seq_len 1024 --use_wandb --use_moe 1 # epochs * ~25min


# ==================== (Recommend) Mini dataset training pipeline ====================
# Dataset path: D:/Dataset/minimind-o_dataset/
# GPU: RTX 5070 Ti (16GB) — batch_size adjusted from defaults
DATA_PATH=D:/Dataset/minimind-o_dataset

# Phase 1: T2A — 训练文本→音频投影层 (from LLM base)
CUDA_VISIBLE_DEVICES=0 torchrun --master_port 29560 --nproc_per_node 1 \
    train_sft_omni.py --learning_rate 5e-4 \
    --data_path $DATA_PATH/sft_t2a_mini.parquet \
    --epochs 1 --batch_size 24 --use_compile 1 \
    --from_weight llm --save_weight sft_zero \
    --max_seq_len 512 --use_moe 0

# Phase 2: A2A proj — 训练音频投影层 (freeze backbone)
CUDA_VISIBLE_DEVICES=0 torchrun --master_port 29560 --nproc_per_node 1 \
    train_sft_omni.py --learning_rate 5e-4 \
    --data_path $DATA_PATH/sft_a2a_mini.parquet \
    --epochs 1 --batch_size 24 --use_compile 0 \
    --from_weight sft_zero --save_weight sft_zero \
    --max_seq_len 640 --mode audio_proj --use_moe 0

# Phase 3: A2A full — 全参数微调
CUDA_VISIBLE_DEVICES=0 torchrun --master_port 29560 --nproc_per_node 1 \
    train_sft_omni.py --learning_rate 2e-5 \
    --data_path $DATA_PATH/sft_a2a_mini.parquet \
    --epochs 1 --batch_size 10 --use_compile 0 \
    --from_weight sft_zero --save_weight sft_zero \
    --max_seq_len 768 --use_moe 0
