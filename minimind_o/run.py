# =============================================================================
# MiniMind-O Studio — 程序入口
# =============================================================================
"""MiniMind-O Studio — Omni 模型训练与推理 GUI"""

import sys, os, traceback
from pathlib import Path
from datetime import datetime
from multiprocessing import freeze_support
freeze_support()

_CRASH_LOG = Path(__file__).resolve().parent.parent / 'output' / 'crash.log'


def _ensure_crash_dir():
    _CRASH_LOG.parent.mkdir(parents=True, exist_ok=True)


def _write_crash_log(exc_type, exc_value, exc_tb):
    _ensure_crash_dir()
    with open(_CRASH_LOG, 'a', encoding='utf-8') as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Crash at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Type: {exc_type.__name__}\n")
        f.write(f"Value: {exc_value}\n")
        traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
        f.write(f"{'='*60}\n")


def _crash_handler(exc_type, exc_value, exc_tb):
    _write_crash_log(exc_type, exc_value, exc_tb)
    try:
        from PyQt5.QtWidgets import QApplication, QMessageBox
        app = QApplication.instance()
        if app:
            msg = f"Program crashed.\n\nError: {exc_type.__name__}\n{exc_value}\n\nDetails saved to:\n{_CRASH_LOG}"
            QMessageBox.critical(None, 'Program Error', msg)
    except:
        pass
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _crash_handler

import threading


def _thread_crash_handler(args):
    _write_crash_log(args.exc_type, args.exc_value, args.exc_traceback)
    try:
        from PyQt5.QtWidgets import QApplication, QMessageBox
        app = QApplication.instance()
        if app:
            msg = f"Thread crashed.\n\nError: {args.exc_type.__name__}\n{args.exc_value}\n\nDetails saved to:\n{_CRASH_LOG}"
            QMessageBox.critical(None, 'Program Error', msg)
    except:
        pass


threading.excepthook = _thread_crash_handler


def main():
    from PyQt5.QtWidgets import QApplication, QMessageBox
    app = QApplication(sys.argv)

    missing = []
    try:
        import torch
    except ImportError:
        missing.append('torch')
    try:
        import PyQt5
    except ImportError:
        missing.append('PyQt5')

    if missing:
        QMessageBox.critical(None, 'Missing Dependencies',
            f'Missing required packages: {", ".join(missing)}\n\nPlease run: pip install {" ".join(missing)}')
        sys.exit(1)

    from .main import MainWindow
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
