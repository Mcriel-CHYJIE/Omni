# =============================================================================
# MiniMind-O Studio — 启动入口
# =============================================================================
"""MiniMind-O Studio — Omni 模型训练与推理 GUI

用法:
    python run.py
"""

import sys, os, traceback
from pathlib import Path

# ── 确保程序目录在 Python 路径中 ──
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from minimind_o.run import main

if __name__ == '__main__':
    main()
