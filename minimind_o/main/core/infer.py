# =============================================================================
# MiniMind-O Studio — 推理标签页（项目11 MIRO 气泡对话风格）
# =============================================================================
"""推理标签页 — 交互式对话，气泡样式参考 MIRO 页"""

import os, sys, subprocess, time, threading
from pathlib import Path

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QSize, QUrl
from PyQt5.QtGui import QFont, QTextCursor, QPixmap
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent

from .base import *
from .base import PROJECT_ROOT

# ── 气泡常量（项目11 MIRO 风格）──
_GREEN = '#07C160'
_GREEN_BORDER = '#06ad56'
_GRAY = '#f0f0f0'
_GRAY_BORDER = '#d8d8d8'
_BUBBLE_FONT = '14px'
_BUBBLE_PAD = '10px 16px'
_BUBBLE_LH = '1.6'
_MAX_BUBBLE_W = 536


class _UserBubble(QWidget):
    """用户消息气泡（灰色，右对齐）"""
    def __init__(self, text, parent=None):
        super().__init__(parent)
        self.setContentsMargins(0, 3, 0, 3)
        lo = QHBoxLayout(self)
        lo.setContentsMargins(12, 0, 12, 0)
        lo.addStretch()
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setMaximumWidth(_MAX_BUBBLE_W)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lbl.setStyleSheet(
            f"QLabel{{"
            f"background:{_GRAY};color:#1a1a1a;"
            f"border:1px solid {_GRAY_BORDER};"
            f"border-radius:12px;"
            f"padding:{_BUBBLE_PAD};"
            f"font-size:{_BUBBLE_FONT};line-height:{_BUBBLE_LH};"
            f"}}")
        lo.addWidget(lbl)


class _AssistantBubble(QWidget):
    """助手消息气泡（绿色，左对齐）"""
    def __init__(self, text, parent=None):
        super().__init__(parent)
        self.setContentsMargins(0, 3, 0, 3)
        lo = QHBoxLayout(self)
        lo.setContentsMargins(12, 0, 12, 0)
        # 气泡
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setMaximumWidth(_MAX_BUBBLE_W)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lbl.setStyleSheet(
            f"QLabel{{"
            f"background:{_GREEN};color:#fff;"
            f"border:1px solid {_GREEN_BORDER};"
            f"border-radius:12px;"
            f"padding:{_BUBBLE_PAD};"
            f"font-size:{_BUBBLE_FONT};line-height:{_BUBBLE_LH};"
            f"}}")
        lo.addWidget(lbl)
        lo.addStretch()


class InferTab(QWidget):
    """推理标签页 — 交互式对话（气泡风格）"""

    output_signal = pyqtSignal(str)

    def __init__(self, studio):
        super().__init__()
        self.studio = studio
        self._player = QMediaPlayer()
        self._audio_idx = 0
        self._proc = None
        self._buf = ''
        self._waiting = False
        self._ready = False
        self.output_signal.connect(self._on_output)
        self._build()

    def _build(self):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(16, 16, 16, 16)
        lo.setSpacing(10)

        # 标题
        self.titleLbl = QLabel('Inference')
        self.titleLbl.setStyleSheet(
            f'font-size:18px;font-weight:700;color:{TEXT};padding:0;margin:0;')
        self.titleLbl.setFixedHeight(24)
        lo.addWidget(self.titleLbl)

        # ── cfg 区：左 InferConfig + 右 Audio 开关 ──
        cfg_split = QWidget()
        cfg_lo = QHBoxLayout(cfg_split)
        cfg_lo.setContentsMargins(0, 0, 0, 0)
        cfg_lo.setSpacing(8)

        # 左侧：Inference Config
        inferGroup = QGroupBox('Inference Config')
        cl = QVBoxLayout(inferGroup)
        cl.setContentsMargins(10, 14, 10, 8)
        cl.setSpacing(6)

        row = QHBoxLayout()
        row.setSpacing(6)
        row.addWidget(QLabel('Weight:'))
        self.weightCombo = QComboBox()
        self.weightCombo.setEditable(False)
        row.addWidget(self.weightCombo, 1)
        self.refreshBtn = sec_btn('Refresh', h=24)
        self.refreshBtn.clicked.connect(self._refresh_weights)
        row.addWidget(self.refreshBtn)
        row.addWidget(QLabel('Mode:'))
        self.modeCombo = QComboBox()
        self.modeCombo.addItems(['text', 'multi', 'audio', 'clone', 'image', 'mix'])
        row.addWidget(self.modeCombo, 1)
        row.addWidget(QLabel('Tokens:'))
        self.maxTokens = QSpinBox()
        self.maxTokens.setRange(64, 2048)
        self.maxTokens.setValue(512)
        row.addWidget(self.maxTokens)
        row.addWidget(QLabel('Temp:'))
        self.tempInput = QDoubleSpinBox()
        self.tempInput.setRange(0.1, 2.0)
        self.tempInput.setSingleStep(0.1)
        self.tempInput.setValue(0.7)
        row.addWidget(self.tempInput)
        self.startBtn = pri_btn('Start', h=26, fs=10)
        self.startBtn.clicked.connect(self._start_model)
        row.addWidget(self.startBtn)
        self.stopBtn = danger_btn('Stop', h=26, fs=10)
        self.stopBtn.setEnabled(False)
        self.stopBtn.clicked.connect(self._stop_model)
        row.addWidget(self.stopBtn)
        cl.addLayout(row)

        cfg_lo.addWidget(inferGroup, 1)

        # 右侧：Audio 开关独立组件
        audioGroup = QGroupBox('Audio')
        audio_lo = QVBoxLayout(audioGroup)
        audio_lo.setContentsMargins(10, 14, 10, 8)
        audio_lo.setAlignment(Qt.AlignCenter)
        self.audioSwitch = ToggleSwitch(checked=False)
        audio_lo.addWidget(self.audioSwitch, 0, Qt.AlignCenter)
        audio_lbl = QLabel('Output')
        audio_lbl.setStyleSheet(f'font-size:9px;color:{TEXT2};font-weight:500;')
        audio_lbl.setAlignment(Qt.AlignCenter)
        audio_lo.addWidget(audio_lbl, 0, Qt.AlignCenter)
        audioGroup.setFixedWidth(80)
        cfg_lo.addWidget(audioGroup)

        lo.addWidget(cfg_split)

        # ── 聊天区（QListWidget 气泡列表）──
        self.chatView = QListWidget()
        self.chatView.setFocusPolicy(Qt.NoFocus)
        self.chatView.setStyleSheet(
            f"QListWidget{{background:{CARD};border:1px solid {BORDER};"
            f"border-radius:5px;padding:4px;}}"
            f"QListWidget::item{{border:none;}}"
            f"QListWidget::item:focus{{outline:none;border:none;}}"
            f"QListWidget:focus{{outline:none;border:1px solid {BORDER};}}")
        lo.addWidget(self.chatView, 1)

        # ── 输入区 ──
        input_area = QWidget()
        input_area.setStyleSheet('background:transparent;')
        il = QHBoxLayout(input_area)
        il.setContentsMargins(0, 0, 0, 0)
        il.setSpacing(6)

        self.msgInput = QLineEdit()
        self.msgInput.setPlaceholderText('Type your question...')
        self.msgInput.setStyleSheet(
            f'QLineEdit{{background:{BG};color:{TEXT};border:1px solid {BORDER};'
            f'border-radius:4px;padding:4px 8px;font-size:12px;min-height:24px;}}'
            f'QLineEdit:focus{{border-color:{PRI};}}')
        self.msgInput.returnPressed.connect(self._send_prompt)
        il.addWidget(self.msgInput, 1)

        self.sendBtn = QPushButton('Send')
        self.sendBtn.setEnabled(False)
        self.sendBtn.setStyleSheet(
            "QPushButton{background:#07C160;color:#fff;border:none;"
            "padding:4px 16px;font-size:12px;font-weight:600;border-radius:4px;}"
            "QPushButton:hover{background:#06ad56;}"
            "QPushButton:disabled{background:#888;}")
        self.sendBtn.clicked.connect(self._send_prompt)
        il.addWidget(self.sendBtn)

        lo.addWidget(input_area)

        # 初始扫描权重
        self._refresh_weights()

    # ── 权重扫描 ──
    def _refresh_weights(self):
        out_dir = PROJECT_ROOT / 'output'
        model_dir = PROJECT_ROOT / 'models' / 'weights'
        files = []
        if out_dir.exists():
            files.extend(sorted(out_dir.glob('*.pth'), key=lambda f: f.stat().st_mtime, reverse=True))
        if model_dir.exists():
            files.extend(sorted(model_dir.glob('*.pth'), key=lambda f: f.stat().st_mtime, reverse=True))
        weights = list(dict.fromkeys(f.stem for f in files))  # 去重
        current = self.weightCombo.currentText()
        self.weightCombo.clear()
        self.weightCombo.addItems(weights if weights else ['sft_omni'])
        if current and current in weights:
            self.weightCombo.setCurrentText(current)
        else:
            for w in weights:
                if 'llm' not in w:
                    self.weightCombo.setCurrentText(w)
                    break

    # ── 启动模型（交互式子进程） ──
    def _start_model(self):
        raw_weight = self.weightCombo.currentText().strip()
        weight = raw_weight
        for suffix in ('_768', '_115', '_312'):
            if weight.endswith(suffix):
                weight = weight[:-len(suffix)]
                break

        mode_map = {'text': '0', 'multi': '1', 'audio': '2',
                    'clone': '3', 'image': '4', 'mix': '5'}
        mode = mode_map.get(self.modeCombo.currentText(), '1')

        cmd = [
            sys.executable, '-u',
            str(PROJECT_ROOT / 'minimind_o' / 'engine' / 'eval_omni.py'),
            '--load_from', str(PROJECT_ROOT / 'models'),
            '--save_dir', 'output',
            '--weight', weight,
            '--mode', mode,
            '--max_new_tokens', str(self.maxTokens.value()),
            '--temperature', str(self.tempInput.value()),
            '--top_p', '0.85',
            '--hidden_size', '768',
            '--num_hidden_layers', '8',
            '--interactive', '1',
            '--decode_audio', '1' if self.audioSwitch.isChecked() else '0',
            '--output_dir', str(PROJECT_ROOT / 'output' / 'audio'),
        ]

        env = os.environ.copy()
        env['USE_TF'] = '0'
        env['HF_HUB_OFFLINE'] = '1'
        env['PYTHONIOENCODING'] = 'utf-8'

        audio_status = 'on' if self.audioSwitch.isChecked() else 'off'
        self._add_bubble('system', f'Loading model {raw_weight} (mode={self.modeCombo.currentText()}, audio={audio_status})...')
        self.startBtn.setEnabled(False)
        self.stopBtn.setEnabled(True)
        self.sendBtn.setEnabled(False)

        self._proc = subprocess.Popen(
            cmd,
            cwd=str(PROJECT_ROOT),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            bufsize=1, text=True,
            encoding='utf-8', errors='replace',
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
        )

        self._buf = ''
        self._waiting = False
        self._ready = False
        self._current_assistant_text = ''

        self._reader_alive = True
        self._audio_idx = 0
        self._reader_thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._reader_thread.start()

        self._ready_timer = QTimer()
        self._ready_timer.timeout.connect(self._check_ready)
        self._ready_timer.start(200)

    def _reader_loop(self):
        while self._reader_alive and self._proc and self._proc.stdout:
            try:
                line = self._proc.stdout.readline()
                if not line:
                    break
                self.output_signal.emit(line.rstrip('\n\r'))
            except:
                break

    def _on_output(self, line):
        if 'Interactive mode' in line or '=====' in line:
            self._ready = True
            return
        if 'Model Params' in line or 'Talker层' in line or '加载权重' in line:
            return
        if line == '---END---':
            self._waiting = False
            self._current_assistant_text = ''
            self.sendBtn.setEnabled(True)
            self.msgInput.setFocus()
            # 自动播放音频
            if self.audioSwitch.isChecked():
                audio_path = PROJECT_ROOT / 'output' / 'audio' / f'interactive-{self._audio_idx:02d}.mp3'
                if audio_path.exists():
                    self._player.setMedia(QMediaContent(QUrl.fromLocalFile(str(audio_path))))
                    self._player.play()
            return
        if line.startswith('[Prompt'):
            return
        if '[Thinker]' in line:
            self._remove_thinking_bubble()
            self._waiting = True
            self.sendBtn.setEnabled(False)
            self._current_assistant_text = ''
            content = ''
            if ']:' in line:
                content = line.split(']:', 1)[1].lstrip(': ').strip()
            if content:
                self._current_assistant_text = content
                self._add_bubble('assistant', content)
            return
        if '[Talker]' in line or line.startswith('🎹') or '⚠️' in line or '| Audio' in line:
            return
        # 流式追加
        if self._waiting and line:
            self._current_assistant_text += line
            self._update_last_assistant(line)

    def _check_ready(self):
        if self._ready:
            self._ready_timer.stop()
            self.sendBtn.setEnabled(True)
            self._add_bubble('system', 'Model ready, start chatting!')

    def _send_prompt(self):
        text = self.msgInput.text().strip()
        if not text or not self._proc or self._waiting:
            return
        self.msgInput.clear()
        self._add_bubble('user', text)
        self.sendBtn.setEnabled(False)
        self._audio_idx += 1
        # 添加等待提示
        self._add_thinking_bubble()
        try:
            self._proc.stdin.write(text + '\n')
            self._proc.stdin.flush()
        except:
            self._remove_thinking_bubble()
            self._add_bubble('system', 'Write failed, model may have been stopped')
            self._on_model_stopped()

    def _add_thinking_bubble(self):
        """添加 AI 思考中气泡"""
        w = QWidget()
        w.setStyleSheet('background:transparent;')
        lo = QHBoxLayout(w)
        lo.setContentsMargins(12, 3, 12, 3)
        lbl = QLabel('Thinking...')
        lbl.setStyleSheet(
            f'color:{TEXT2};font-size:12px;font-style:italic;background:transparent;')
        lo.addWidget(lbl)
        lo.addStretch()
        self._thinking_item = QListWidgetItem(self.chatView)
        self._thinking_item.setSizeHint(w.sizeHint())
        self.chatView.setItemWidget(self._thinking_item, w)
        self.chatView.scrollToBottom()

    def _remove_thinking_bubble(self):
        """移除 AI 思考中气泡"""
        if hasattr(self, '_thinking_item') and self._thinking_item:
            idx = self.chatView.row(self._thinking_item)
            if idx >= 0:
                self.chatView.takeItem(idx)
            self._thinking_item = None

    def _stop_model(self):
        if self._proc:
            try:
                self._proc.stdin.write('exit\n')
                self._proc.stdin.flush()
            except:
                pass
            self._proc.terminate()
            self._proc = None
        self._reader_alive = False
        self._on_model_stopped()

    def _on_model_stopped(self):
        if hasattr(self, '_ready_timer') and self._ready_timer:
            self._ready_timer.stop()
        self.startBtn.setEnabled(True)
        self.stopBtn.setEnabled(False)
        self.sendBtn.setEnabled(False)
        self._ready = False
        self._waiting = False

    # ── 气泡显示（项目11 MIRO 风格）──
    def _add_bubble(self, role, text):
        if role == 'user':
            widget = _UserBubble(text)
        elif role == 'assistant':
            widget = _AssistantBubble(text)
        else:
            # system 消息用纯文字
            w = QWidget()
            w.setStyleSheet('background:transparent;')
            wlo = QVBoxLayout(w)
            wlo.setContentsMargins(12, 2, 12, 2)
            lbl = QLabel(text)
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f'color:{TEXT2};font-size:11px;background:transparent;')
            lbl.setAlignment(Qt.AlignCenter)
            wlo.addWidget(lbl)
            item = QListWidgetItem(self.chatView)
            item.setSizeHint(w.sizeHint())
            self.chatView.setItemWidget(item, w)
            self.chatView.scrollToBottom()
            return

        item = QListWidgetItem(self.chatView)
        item.setSizeHint(widget.sizeHint())
        self.chatView.setItemWidget(item, widget)
        self.chatView.scrollToBottom()

    def _update_last_assistant(self, text):
        """追加流式文本到最后一条 assistant 气泡"""
        last_item = self.chatView.item(self.chatView.count() - 1)
        if last_item:
            w = self.chatView.itemWidget(last_item)
            if w:
                lbl = w.findChild(QLabel)
                if lbl:
                    old = lbl.text()
                    lbl.setText(old + text)
                    lbl.update()
                    last_item.setSizeHint(w.sizeHint())
        self.chatView.scrollToBottom()

    def closeEvent(self, event):
        self._stop_model()
        super().closeEvent(event)
