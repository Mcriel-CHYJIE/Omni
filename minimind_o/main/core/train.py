# =============================================================================
# MiniMind-O Studio — 训练标签页（左右布局：左cfg + 右日志）
# =============================================================================
"""训练标签页"""

import os, sys, subprocess, json
from pathlib import Path

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

from .base import *
from .base import PROJECT_ROOT
from .train_service import Trainer


class TrainTab(QWidget):
    """训练标签页"""

    def __init__(self, studio):
        super().__init__()
        self.studio = studio
        self.trainer = None
        self._build()

    def _build(self):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(16, 16, 16, 16)
        lo.setSpacing(10)

        # 标题
        self.titleLabel = QLabel('Training')
        self.titleLabel.setStyleSheet(
            f'font-size:18px;font-weight:700;color:{TEXT};padding:0;margin:0;')
        self.titleLabel.setFixedHeight(24)
        lo.addWidget(self.titleLabel)

        # 左右分栏
        split = QWidget()
        split_lo = QHBoxLayout(split)
        split_lo.setContentsMargins(0, 0, 0, 0)
        split_lo.setSpacing(8)

        # ═══ 左侧：配置区 ═══
        left = QWidget()
        left_lo = QVBoxLayout(left)
        left_lo.setContentsMargins(0, 0, 0, 0)
        left_lo.setSpacing(6)

        trainGroup = QGroupBox('Training Config')
        cl = QVBoxLayout(trainGroup)
        cl.setContentsMargins(10, 14, 10, 8)
        cl.setSpacing(6)

        # 数据集路径
        dl = QHBoxLayout()
        dl.setSpacing(6)
        dl.addWidget(QLabel('Dataset:'))
        self.dataPath = QLineEdit(load_paths().get('dataset', ''))
        dl.addWidget(self.dataPath, 1)
        self.browseDataBtn = sec_btn('Browse', h=24)
        self.browseDataBtn.clicked.connect(self._browse_data)
        dl.addWidget(self.browseDataBtn)
        cl.addLayout(dl)

        # 预训练权重选择
        wl = QHBoxLayout()
        wl.setSpacing(6)
        wl.addWidget(QLabel('Base Weight:'))
        self.baseWeightCombo = QComboBox()
        self.baseWeightCombo.addItems(['llm_768', 'sft_omni_768', 'sft_zero_768'])
        wl.addWidget(self.baseWeightCombo, 1)
        self.refreshWeightsBtn = sec_btn('Refresh', h=24)
        self.refreshWeightsBtn.clicked.connect(self._refresh_base_weights)
        wl.addWidget(self.refreshWeightsBtn)
        cl.addLayout(wl)

        # 超参（两列）
        grid = QGridLayout()
        grid.setSpacing(4)

        grid.addWidget(QLabel('Learning Rate'), 0, 0)
        self.lrInput = QLineEdit('0.0005')
        grid.addWidget(self.lrInput, 0, 1)
        grid.addWidget(QLabel('Batch Size'), 0, 2)
        self.bsInput = QSpinBox()
        self.bsInput.setRange(1, 256)
        self.bsInput.setValue(24)
        grid.addWidget(self.bsInput, 0, 3)

        grid.addWidget(QLabel('Epochs'), 1, 0)
        self.epInput = QSpinBox()
        self.epInput.setRange(1, 100)
        self.epInput.setValue(1)
        grid.addWidget(self.epInput, 1, 1)
        grid.addWidget(QLabel('Seq Len'), 1, 2)
        self.seqInput = QSpinBox()
        self.seqInput.setRange(128, 2048)
        self.seqInput.setValue(512)
        grid.addWidget(self.seqInput, 1, 3)

        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        cl.addLayout(grid)

        left_lo.addWidget(trainGroup)

        # 全量数据集（单独组件）
        dataGroup = QGroupBox('Dataset')
        data_lo = QHBoxLayout(dataGroup)
        data_lo.setContentsMargins(10, 14, 10, 8)
        data_lo.setSpacing(6)
        self.fullDataSwitch = ToggleSwitch(checked=False)
        data_lo.addWidget(self.fullDataSwitch)
        data_lo.addWidget(QLabel('Full (5GB per file)'))
        data_lo.addStretch()
        left_lo.addWidget(dataGroup)

        # 选项（单独组件）
        optGroup = QGroupBox('Options')
        opt_lo = QHBoxLayout(optGroup)
        opt_lo.setContentsMargins(10, 14, 10, 8)
        opt_lo.setSpacing(6)

        # torch.compile
        tc_w = QWidget()
        tc_lo = QHBoxLayout(tc_w)
        tc_lo.setContentsMargins(0, 0, 0, 0)
        tc_lo.setSpacing(4)
        self.compileSwitch = ToggleSwitch(checked=False)
        self.compileSwitch.setEnabled(False)
        tc_lo.addWidget(self.compileSwitch)
        tc_lbl = QLabel('torch.compile')
        tc_lbl.setStyleSheet(f'font-size:10px;color:{TEXT};font-weight:500;')
        tc_lo.addWidget(tc_lbl)
        tc_lo.addStretch()
        opt_lo.addWidget(tc_w, 1)

        # MoE
        moe_w = QWidget()
        moe_lo = QHBoxLayout(moe_w)
        moe_lo.setContentsMargins(0, 0, 0, 0)
        moe_lo.setSpacing(4)
        self.moeSwitch = ToggleSwitch(checked=False)
        moe_lo.addWidget(self.moeSwitch)
        moe_lbl = QLabel('MoE')
        moe_lbl.setStyleSheet(f'font-size:10px;color:{TEXT};font-weight:500;')
        moe_lo.addWidget(moe_lbl)
        moe_lo.addStretch()
        opt_lo.addWidget(moe_w, 1)

        left_lo.addWidget(optGroup)

        # 训练阶段（单独组件）
        phaseGroup = QGroupBox('Phases')
        phaseGroup.setStyleSheet(
            f"QGroupBox::title{{subcontrol-origin:margin;left:8px;padding:0 5px;"
            f"background:{CARD};color:{TEXT2};}}")
        ph_lo = QVBoxLayout(phaseGroup)
        ph_lo.setContentsMargins(10, 14, 10, 8)
        ph_lo.setSpacing(4)
        self.phaseItems = [
            ('T2A Text-to-Audio', 'sft_t2a_mini.parquet', 512, 'all', 5e-4, 24),
            ('A2A Audio Projector', 'sft_a2a_mini.parquet', 640, 'audio_proj', 5e-4, 24),
            ('A2A Full Fine-tune', 'sft_a2a_mini.parquet', 768, 'all', 2e-5, 10),
            ('Vision Image-to-Text', 'sft_i2t_mini.parquet', 768, 'vision_proj', 5e-5, 16),
        ]
        self.phaseSwitches = []
        for name, *rest in self.phaseItems:
            row = QWidget()
            row_lo = QHBoxLayout(row)
            row_lo.setContentsMargins(0, 0, 0, 0)
            row_lo.setSpacing(4)
            sw = ToggleSwitch(checked=True)
            row_lo.addWidget(sw)
            lbl = QLabel(name)
            lbl.setStyleSheet(f'font-size:11px;color:{TEXT};font-weight:500;')
            row_lo.addWidget(lbl)
            row_lo.addStretch()
            ph_lo.addWidget(row)
            self.phaseSwitches.append(sw)
        left_lo.addWidget(phaseGroup)

        # 控制按钮（单独组件）
        ctrlGroup = QGroupBox('Control')
        ctrl_lo = QHBoxLayout(ctrlGroup)
        ctrl_lo.setContentsMargins(10, 14, 10, 8)
        ctrl_lo.setSpacing(6)
        self.startBtn = pri_btn('Start', h=28, fs=12)
        self.startBtn.clicked.connect(self._start_training)
        ctrl_lo.addWidget(self.startBtn, 1)
        self.stopBtn = danger_btn('Stop', h=28, fs=12)
        self.stopBtn.setEnabled(False)
        self.stopBtn.clicked.connect(self._stop_training)
        ctrl_lo.addWidget(self.stopBtn, 1)
        self.skipBtn = warn_btn('Skip', h=28, fs=12)
        self.skipBtn.setEnabled(False)
        self.skipBtn.clicked.connect(self._skip_phase)
        ctrl_lo.addWidget(self.skipBtn, 1)
        left_lo.addWidget(ctrlGroup)

        left_lo.addStretch()
        split_lo.addWidget(left, 1)

        # ═══ 右侧：图表 + 日志 ═══
        right = QWidget()
        right_lo = QVBoxLayout(right)
        right_lo.setContentsMargins(0, 0, 0, 0)
        right_lo.setSpacing(6)

        # 图表区（2 行 2 列）
        chart_widget = QWidget()
        cl = QVBoxLayout(chart_widget)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(4)
        r1 = QHBoxLayout()
        r1.setSpacing(4)
        self.lossChart = LossChart()
        r1.addWidget(self.lossChart, 1)
        self.lrChart = LrChart()
        r1.addWidget(self.lrChart, 1)
        cl.addLayout(r1, 1)
        right_lo.addWidget(chart_widget, 1)

        # 日志面板
        self.logPanel = LogPanel('Training Log')
        right_lo.addWidget(self.logPanel, 2)

        split_lo.addWidget(right, 2)

        lo.addWidget(split, 1)

    def _refresh_base_weights(self):
        """扫描 models/weights/ 下的可用权重"""
        d = PROJECT_ROOT / 'models' / 'weights'
        weights = []
        if d.exists():
            weights = sorted([f.stem for f in d.glob('*.pth')], reverse=True)
        current = self.baseWeightCombo.currentText()
        self.baseWeightCombo.clear()
        self.baseWeightCombo.addItems(weights if weights else ['llm_768'])
        if current and current in weights:
            self.baseWeightCombo.setCurrentText(current)

    def _browse_data(self):
        d = QFileDialog.getExistingDirectory(self, 'Select dataset directory', self.dataPath.text())
        if d:
            self.dataPath.setText(d)

    def _start_training(self):
        data_dir = self.dataPath.text().strip()
        base_weight = self.baseWeightCombo.currentText().strip()
        # 去除 _768/_moe 后缀
        for suffix in ('_768', '_115', '_312', '_moe'):
            if base_weight.endswith(suffix):
                base_weight = base_weight[:-len(suffix)]
                break
        model_name = time.strftime('%m%d_%H%M') + '_sft'
        self._set_inputs_enabled(False)
        self.trainer = Trainer(
            studio=self.studio, data_dir=data_dir,
            phases=self.phaseItems, phase_switches=self.phaseSwitches,
            log_panel=self.logPanel, base_weight=base_weight,
            model_name=model_name,
            full_data=self.fullDataSwitch.isChecked(),
            loss_chart=self.lossChart, lr_chart=self.lrChart,
            on_done_cb=lambda: self._set_inputs_enabled(True),
            compile_checked=self.compileSwitch.isChecked(), moe_checked=self.moeSwitch.isChecked(),
            lr_text=self.lrInput.text().strip(), bs_val=self.bsInput.value(),
            ep_val=self.epInput.value(), seq_val=self.seqInput.value(),
            start_btn=self.startBtn, stop_btn=self.stopBtn, skip_btn=self.skipBtn,
        )
        self.trainer.start()

    def _stop_training(self):
        if self.trainer:
            self.trainer.stop()

    def _skip_phase(self):
        if self.trainer:
            self.trainer.skip()

    def _set_inputs_enabled(self, enabled):
        """训练期间锁定/解锁参数设置"""
        self.dataPath.setEnabled(enabled)
        self.browseDataBtn.setEnabled(enabled)
        self.baseWeightCombo.setEnabled(enabled)
        self.refreshWeightsBtn.setEnabled(enabled)
        self.fullDataSwitch.setEnabled(enabled)
        self.lrInput.setEnabled(enabled)
        self.bsInput.setEnabled(enabled)
        self.epInput.setEnabled(enabled)
        self.seqInput.setEnabled(enabled)
        self.compileSwitch.setEnabled(enabled)
        self.moeSwitch.setEnabled(enabled)
        for sw in self.phaseSwitches:
            sw.setEnabled(enabled)
