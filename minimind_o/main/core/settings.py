# =============================================================================
# MiniMind-O Studio — 设置页（项目11 QGroupBox 风格）
# =============================================================================
"""设置标签页"""

import os, sys, json
from pathlib import Path

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QColor

from .base import *
from .base import PROJECT_ROOT, _IS_DARK, STYLE, DARK_QSS, ToggleSwitch
from ..config import load_settings, save_settings, load_paths, save_paths


class SettingsTab(QWidget):
    """设置标签页"""

    theme_changed = pyqtSignal(bool)

    def __init__(self, studio):
        super().__init__()
        self.studio = studio
        self._build()
        self._load()

    def _build(self):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(16, 16, 16, 16)
        lo.setSpacing(10)

        self.titleLabel = QLabel('Settings')
        self.titleLabel.setStyleSheet(
            f'font-size:18px;font-weight:700;color:{TEXT};padding:0;margin:0;')
        self.titleLabel.setFixedHeight(24)
        lo.addWidget(self.titleLabel)

        # ── Environment ──
        envGroup = QGroupBox('Environment')
        el = QVBoxLayout(envGroup)
        el.setContentsMargins(10, 14, 10, 8)
        el.setSpacing(4)

        self.gpuLabel = QLabel('Detecting GPU...')
        self.gpuLabel.setStyleSheet(f'font-size:11px;color:{TEXT2};')
        el.addWidget(self.gpuLabel)

        self.cpuLabel = QLabel('Detecting system...')
        self.cpuLabel.setStyleSheet(f'font-size:11px;color:{TEXT2};')
        el.addWidget(self.cpuLabel)

        lo.addWidget(envGroup)

        # ── Model Paths ──
        pathGroup = QGroupBox('Model Paths')
        pl = QVBoxLayout(pathGroup)
        pl.setContentsMargins(10, 14, 10, 8)
        pl.setSpacing(4)

        self._pathWidgets = {}
        for key, label in [
            ('sense_voice', 'SenseVoice encoder'),
            ('siglip2', 'SigLIP2 vision encoder'),
            ('mimi', 'Mimi codec'),
            ('campplus', 'CAMPPlus speaker encoder'),
            ('llm_weight', 'Base LLM weight'),
            ('dataset', 'Training dataset'),
            ('output', 'Output directory'),
        ]:
            hl = QHBoxLayout()
            hl.setSpacing(6)
            le = QLineEdit()
            hl.addWidget(QLabel(label + ':'), 1)
            hl.addWidget(le, 2)
            btn = sec_btn('Browse', h=22)
            btn.clicked.connect(lambda checked, k=key, e=le: self._browse(k, e))
            hl.addWidget(btn)
            pl.addLayout(hl)
            self._pathWidgets[key] = le

        lo.addWidget(pathGroup)

        # ── 主题 ──
        themeGroup = QGroupBox('Theme')
        tl = QVBoxLayout(themeGroup)
        tl.setContentsMargins(10, 14, 10, 8)
        tl.setSpacing(4)

        thRow = QHBoxLayout()
        thRow.setSpacing(8)
        thRow.addWidget(QLabel('Dark Mode'))
        self.themeToggle = ToggleSwitch(checked=_IS_DARK)
        self.themeToggle.toggled.connect(self._on_theme_toggle)
        thRow.addWidget(self.themeToggle)
        thRow.addStretch()
        tl.addLayout(thRow)

        lo.addWidget(themeGroup)

        # 保存按钮
        bl = QHBoxLayout()
        bl.setSpacing(6)
        self.saveBtn = pri_btn('Save Settings', h=28, fs=12)
        self.saveBtn.clicked.connect(self._save)
        bl.addWidget(self.saveBtn)
        bl.addStretch()
        lo.addLayout(bl)

        lo.addStretch()

        self._detect_env()

    def _browse(self, key, le):
        d = QFileDialog.getExistingDirectory(self, f'Select {key} path', le.text())
        if d:
            le.setText(d)

    def _detect_env(self):
        try:
            import torch
            gpu_ok = torch.cuda.is_available()
            if gpu_ok:
                name = torch.cuda.get_device_name(0)
                mem = torch.cuda.get_device_properties(0).total_memory / 1e9
                self.gpuLabel.setText(f'GPU: {name} ({mem:.0f} GB VRAM)')
            else:
                self.gpuLabel.setText(f'GPU: CUDA not detected')
        except:
            self.gpuLabel.setText(f'GPU: detection failed')

        import platform, multiprocessing
        cpu = platform.processor() or 'N/A'
        cores = multiprocessing.cpu_count()
        self.cpuLabel.setText(f'CPU: {cpu} ({cores}核) | Python: {sys.version.split()[0]}')

    def _load(self):
        paths = load_paths()
        for key, le in self._pathWidgets.items():
            le.setText(paths.get(key, ''))

    def _save(self):
        paths = {}
        for key, le in self._pathWidgets.items():
            paths[key] = le.text().strip()
        save_paths(paths)

        data = load_settings()
        data['theme_dark'] = self.themeToggle.isChecked()
        save_settings(data)

        QMessageBox.information(self, 'Settings', 'Settings saved')

    def _on_theme_toggle(self, checked):
        self.theme_changed.emit(checked)
