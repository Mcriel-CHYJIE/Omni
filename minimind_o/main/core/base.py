# =============================================================================
# MiniMind-O Studio — 共享基础模块（全面参考 YOLO Training Studio）
# =============================================================================
"""共享基础模块 — 常量、UI 组件、工具函数"""

import sys, os, json, time, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # minimind_o/
PROJECT_ROOT = ROOT.parent  # 09_minimind-o/

from ..config import load_paths, SETTINGS_FILE

# ── 主题加载 ──
_IS_DARK = False
try:
    if SETTINGS_FILE.exists():
        _IS_DARK = bool(json.loads(SETTINGS_FILE.read_text('utf-8')).get('theme_dark', False))
except:
    pass

if _IS_DARK:
    BG, CARD, BORDER = '#1e1e1e', '#2d2d2d', '#3d3d3d'
    TEXT, TEXT2, TEXT3 = '#e0e0e0', '#999999', '#666666'
    PRI, PRI_H = '#07C160', '#06ad56'
    GREEN, RED, AMBER = '#07C160', '#ef4444', '#f59e0b'
    BLUE, PURPLE = '#3b82f6', '#8b5cf6'
    CON, CON_T = '#111111', '#d4d4d4'
    SIDE_BG, SIDE_HOVER, SIDE_ACTIVE = '#252526', '#333333', '#2d2d2d'
    TOP_BG, BOT_BG = '#2d2d2d', '#1a1a1a'
    BTN_HOVER = '#383838'
    SEC_HOVER = '#1a3d2d'
    WARN_HOVER = '#3d3010'
    SCROLL_H = '#555'
    SCROLL_HH = '#777'
else:
    BG, CARD, BORDER = '#f7f7f7', '#ffffff', '#e5e5e5'
    TEXT, TEXT2, TEXT3 = '#1a1a1a', '#7a7a7a', '#b0b0b0'
    PRI, PRI_H = '#07C160', '#06ad56'
    GREEN, RED, AMBER = '#07C160', '#ef4444', '#f59e0b'
    BLUE, PURPLE = '#3b82f6', '#8b5cf6'
    CON, CON_T = '#1e1e1e', '#d4d4d4'
    SIDE_BG, SIDE_HOVER, SIDE_ACTIVE = '#f0f0f0', '#e5e5e5', '#ffffff'
    TOP_BG, BOT_BG = '#ffffff', '#2b2b2b'
    BTN_HOVER = '#f0efed'
    SEC_HOVER = '#e8f5e9'
    WARN_HOVER = '#fff3e0'
    SCROLL_H = '#c0c0c0'
    SCROLL_HH = '#a0a0a0'

# ── 全局样式表（项目11风格）──
STYLE = f"""
QMainWindow,QWidget{{background:{BG};}}
QStackedWidget{{background:{CARD};}}
QGroupBox{{font-weight:600;font-size:10px;color:{TEXT};border:1px solid {BORDER};
    border-radius:6px;margin-top:8px;padding:10px 8px 8px;background:{CARD};}}
QGroupBox::title{{subcontrol-origin:margin;left:8px;padding:0 5px;
    background:{CARD};color:{TEXT3};}}
QPushButton{{border-radius:4px;padding:4px 14px;border:1px solid {BORDER};
    color:{TEXT};min-height:22px;font-size:11px;background:{CARD};}}
QPushButton:hover{{background:{BTN_HOVER};}}
QComboBox{{border:1px solid {BORDER};border-radius:4px;padding:2px 6px;
    background:{CARD};min-height:22px;color:{TEXT};font-size:11px;}}
QComboBox:focus{{border-color:{PRI};}}
QComboBox::drop-down{{border:none;width:16px;}}
QSpinBox,QDoubleSpinBox{{border:1px solid {BORDER};border-radius:4px;padding:2px 6px;
    background:{CARD};min-height:22px;color:{TEXT};font-size:11px;}}
QSpinBox:focus,QDoubleSpinBox:focus{{border-color:{PRI};}}
QSpinBox::up-button,QDoubleSpinBox::up-button{{width:0;padding:0;border:none;}}
QSpinBox::down-button,QDoubleSpinBox::down-button{{width:0;padding:0;border:none;}}
QProgressBar{{border:none;border-radius:1px;height:3px;background:{BORDER};text-align:center;}}
QProgressBar::chunk{{background:{PRI};border-radius:1px;}}
QTextEdit{{background:{CON};color:{CON_T};border:none;border-radius:5px;
    padding:8px;font-family:Consolas,Courier New;font-size:11px;}}
QCheckBox{{spacing:5px;font-size:11px;color:{TEXT};}}
QScrollBar:vertical{{width:6px;background:transparent;}}
QScrollBar::handle:vertical{{background:{SCROLL_H};border-radius:3px;min-height:30px;}}
QScrollBar::handle:vertical:hover{{background:{SCROLL_HH};}}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}}
QScrollBar:horizontal{{height:6px;background:transparent;}}
QScrollBar::handle:horizontal{{background:{SCROLL_H};border-radius:3px;min-width:30px;}}
QScrollBar::handle:horizontal:hover{{background:{SCROLL_HH};}}
QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal{{width:0;}}
QLabel{{color:{TEXT};}}
QLineEdit{{background:{CARD};color:{TEXT};border:1px solid {BORDER};border-radius:4px;padding:2px 6px;min-height:22px;font-size:11px;}}
QLineEdit:focus{{border-color:{PRI};}}
QListWidget{{background:{CARD};color:{TEXT};border:1px solid {BORDER};border-radius:4px;font-size:11px;}}
"""

DARK_QSS = f"""
QMainWindow,QWidget{{background:#1e1e1e;}}
QStackedWidget{{background:#2d2d2d;}}
QGroupBox{{font-weight:600;font-size:10px;color:#e0e0e0;border:1px solid #3d3d3d;
    border-radius:6px;margin-top:8px;padding:10px 8px 8px;background:#2d2d2d;}}
QGroupBox::title{{subcontrol-origin:margin;left:8px;padding:0 5px;
    background:#2d2d2d;color:#666;}}
QPushButton{{border-radius:4px;padding:4px 14px;border:1px solid #3d3d3d;
    color:#e0e0e0;min-height:22px;font-size:11px;background:#2d2d2d;}}
QPushButton:hover{{background:#383838;}}
QComboBox{{border:1px solid #3d3d3d;border-radius:4px;padding:2px 6px;
    background:#2d2d2d;min-height:22px;color:#e0e0e0;font-size:11px;}}
QComboBox:focus{{border-color:#07C160;}}
QComboBox::drop-down{{border:none;width:16px;}}
QSpinBox,QDoubleSpinBox{{border:1px solid #3d3d3d;border-radius:4px;padding:2px 6px;
    background:#2d2d2d;min-height:22px;color:#e0e0e0;font-size:11px;}}
QSpinBox:focus,QDoubleSpinBox:focus{{border-color:#07C160;}}
QSpinBox::up-button,QDoubleSpinBox::up-button{{width:0;padding:0;border:none;}}
QSpinBox::down-button,QDoubleSpinBox::down-button{{width:0;padding:0;border:none;}}
QProgressBar{{border:none;border-radius:1px;height:3px;background:#3d3d3d;text-align:center;}}
QProgressBar::chunk{{background:#07C160;border-radius:1px;}}
QTextEdit{{background:#111;color:#d4d4d4;border:none;border-radius:5px;
    padding:8px;font-family:Consolas,Courier New;font-size:11px;}}
QCheckBox{{spacing:5px;font-size:11px;color:#e0e0e0;}}
QScrollBar:vertical{{width:6px;background:transparent;}}
QScrollBar::handle:vertical{{background:#555;border-radius:3px;min-height:30px;}}
QScrollBar::handle:vertical:hover{{background:#777;}}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}}
QScrollBar:horizontal{{height:6px;background:transparent;}}
QScrollBar::handle:horizontal{{background:#555;border-radius:3px;min-width:30px;}}
QScrollBar::handle:horizontal:hover{{background:#777;}}
QScrollBar::add-line:horizontal,QScrollBar::sub-line:horizontal{{width:0;}}
QLabel{{color:#e0e0e0;}}
QLineEdit{{background:#2d2d2d;color:#e0e0e0;border:1px solid #3d3d3d;border-radius:4px;padding:2px 6px;min-height:22px;font-size:11px;}}
QLineEdit:focus{{border-color:#07C160;}}
QListWidget{{background:#2d2d2d;color:#e0e0e0;border:1px solid #3d3d3d;border-radius:4px;font-size:11px;}}
"""

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QObject, QThread, pyqtSignal, QTimer, QSize
from PyQt5.QtGui import QFont, QPixmap, QPainter, QPen, QTextCursor, QIcon, QColor, QBrush


# ── 按钮样式助手（项目11: inline 直接设置，避免全局 #id 传播问题）──

def pri_btn(text, h=26, fs=11):
    btn = QPushButton(text)
    btn.setFixedHeight(h)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(
        f"QPushButton{{background:{PRI};color:#fff;border:none;padding:4px 14px;"
        f"min-height:{h-10}px;font-size:{fs}px;font-weight:600;border-radius:4px;}}"
        f"QPushButton:hover{{background:{PRI_H};}}"
        f"QPushButton:disabled{{background:#a5d6a5;}}"
    )
    return btn


def danger_btn(text, h=26, fs=11):
    btn = QPushButton(text)
    btn.setFixedHeight(h)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(
        f"QPushButton{{background:{RED};color:#fff;border:none;padding:4px 14px;"
        f"min-height:{h-10}px;font-size:{fs}px;border-radius:4px;}}"
        f"QPushButton:hover{{background:#dc2626;}}"
        f"QPushButton:disabled{{background:#fca5a5;}}"
    )
    return btn


def sec_btn(text, h=22, fs=10):
    btn = QPushButton(text)
    btn.setFixedHeight(h)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(
        f"QPushButton{{background:{CARD};color:{PRI};border:1px solid {PRI};"
        f"min-height:{h-8}px;font-size:{fs}px;border-radius:3px;padding:2px 10px;}}"
        f"QPushButton:hover{{background:{SEC_HOVER};}}"
    )
    return btn


def warn_btn(text, h=22, fs=10):
    btn = QPushButton(text)
    btn.setFixedHeight(h)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(
        f"QPushButton{{background:{CARD};color:{AMBER};border:1px solid {AMBER};"
        f"min-height:{h-8}px;font-size:{fs}px;border-radius:3px;padding:2px 10px;}}"
        f"QPushButton:hover{{background:{WARN_HOVER};}}"
    )
    return btn


# ── 共享组件 ──

class LogPanel(QWidget):
    """控制台日志面板（项目11风格）"""
    def __init__(self, title='Console', parent=None, max_lines=800):
        super().__init__(parent)
        self._max_lines = max_lines
        self._log_lines = []
        self.setStyleSheet(f'background:transparent;')
        lo = QVBoxLayout(self)
        lo.setContentsMargins(4, 4, 4, 4)
        lo.setSpacing(0)

        self.editor = QTextEdit()
        self.editor.setReadOnly(True)
        self.editor.setStyleSheet(f"""
            QTextEdit {{
                background: {CON};
                color: {CON_T};
                border: none;
                border-radius: 5px;
                padding: 8px 10px;
                font-family: "Consolas", "Courier New", monospace;
                font-size: 13px;
            }}
        """)
        lo.addWidget(self.editor, 1)

    def append(self, html_line):
        self._log_lines.append(html_line)
        if len(self._log_lines) > self._max_lines:
            self._log_lines = self._log_lines[-self._max_lines:]
            self.editor.setHtml('\n'.join(self._log_lines))
        else:
            self.editor.append(html_line)
        self.editor.verticalScrollBar().setValue(
            self.editor.verticalScrollBar().maximum())

    def replace_last(self, html_line):
        if self._log_lines:
            self._log_lines[-1] = html_line
            self.editor.setHtml('\n'.join(self._log_lines))
            self.editor.verticalScrollBar().setValue(
                self.editor.verticalScrollBar().maximum())

    def clear(self):
        self.editor.clear()
        self._log_lines = []


class StreamEmitter:
    """重定向 stdout/stderr 到 Qt 信号（项目11: 含 ANSI escape 剥离）"""
    def __init__(self, signal):
        self.signal = signal

    def write(self, text):
        if text.strip():
            clean = re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', text)
            from .base import format_log, get_timestamp
            self.signal.emit(format_log(get_timestamp(), clean.rstrip('\n\r')))

    def flush(self):
        pass


class ToggleSwitch(QWidget):
    """iOS 风格滑动开关（项目11: 含 toggled 信号）"""
    toggled = pyqtSignal(bool)

    def __init__(self, checked=True, parent=None):
        super().__init__(parent)
        self._checked = checked
        self.setFixedSize(44, 22)
        self.setCursor(Qt.PointingHandCursor)

    def isChecked(self):
        return self._checked

    def setChecked(self, checked):
        if self._checked != checked:
            self._checked = checked
            self.toggled.emit(checked)
            self.update()

    def mousePressEvent(self, e):
        self.setChecked(not self._checked)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        bg = QColor('#07C160') if self._checked else QColor('#e7e5e4')
        p.setPen(Qt.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(0, 0, w, h, h // 2, h // 2)
        knob = QColor('#fff')
        p.setBrush(knob)
        pad = 2
        ks = h - pad * 2
        kx = w - ks - pad if self._checked else pad
        p.drawEllipse(kx, pad, ks, ks)
        p.end()


def make_hparam_row(label, widget, height=24):
    """带标签的水平行（项目11风格）"""
    cw = QWidget()
    cw.setStyleSheet(f'background:{BG};border-radius:4px;')
    cl = QHBoxLayout(cw)
    cl.setContentsMargins(8, 2, 8, 2)
    cl.setSpacing(6)
    lbl = QLabel(label)
    lbl.setStyleSheet(f'font-size:10px;color:{TEXT};font-weight:500;')
    cl.addWidget(lbl)
    cl.addWidget(widget, 1)
    return cw


class MetricCard(QWidget):
    """指标卡片（项目11风格）"""
    def __init__(self, label, color=TEXT, default='0', parent=None):
        super().__init__(parent)
        self.setStyleSheet(f'background:{BG};border-radius:6px;padding:6px;')
        lo = QVBoxLayout(self)
        lo.setContentsMargins(8, 6, 8, 6)
        lo.setSpacing(2)
        self.value_label = QLabel(default)
        self.value_label.setStyleSheet(
            f'font-size:18px;font-weight:600;color:{color};text-align:center;')
        self.value_label.setAlignment(Qt.AlignCenter)
        lo.addWidget(self.value_label)
        title_label = QLabel(label)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f'font-size:9px;color:{TEXT3};font-weight:500;')
        lo.addWidget(title_label)


# ── 工具函数 ──

def format_log(ts, msg):
    color = TEXT2
    if any(kw in msg for kw in ('Done', 'complete', 'saved', 'New best')):
        color = GREEN
    elif any(kw in msg for kw in ('ERROR', 'Error', 'error', 'failed', 'Failed')):
        color = RED
    elif any(kw in msg for kw in ('Warning', 'warning', 'warn')):
        color = AMBER
    return f'<span style="color:{TEXT3}">[{ts}]</span> <span style="color:{color}">{msg}</span>'


def get_timestamp():
    return time.strftime('%H:%M:%S')


# ── Matplotlib 图表（项目11风格）──
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class TrainChart(FigureCanvas):
    """训练图表基类"""
    def __init__(self, parent=None):
        self.fig = Figure(facecolor='white')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('white')
        self.ax.tick_params(labelsize=7, colors=TEXT3)
        for s in ['top', 'right']:
            self.ax.spines[s].set_visible(False)
        for s in ['left', 'bottom']:
            self.ax.spines[s].set_color(BORDER)
        self.ax.grid(True, alpha=0.4, color=BORDER, linewidth=0.5)
        super().__init__(self.fig)
        self.setParent(parent)
        self.fig.tight_layout(pad=0.6)

    def clr(self):
        self.ax.clear()
        self.ax.set_facecolor('white')
        for s in ['top', 'right']:
            self.ax.spines[s].set_visible(False)
        for s in ['left', 'bottom']:
            self.ax.spines[s].set_color(BORDER)
        self.ax.grid(True, alpha=0.4, color=BORDER, linewidth=0.5)
        self.ax.tick_params(labelsize=7, colors=TEXT3)

    def rf(self):
        self.fig.tight_layout(pad=0.6)
        self.draw()


class LossChart(TrainChart):
    """总损失 + Text损失 + Audio损失 曲线"""
    def upd(self, steps, total_losses, text_losses, audio_losses):
        self.clr()
        if steps and len(steps):
            self.ax.plot(steps, total_losses, color=RED, lw=1.5, label='Total')
            self.ax.plot(steps, text_losses, color=BLUE, lw=1, ls='--', label='Text')
            self.ax.plot(steps, audio_losses, color=AMBER, lw=1, ls='--', label='Audio')
            self.ax.set_title('Training Loss', fontsize=9, color=TEXT, fontweight='bold')
            self.ax.set_xlabel('Step', fontsize=7, color=TEXT2)
            self.ax.set_ylabel('Loss', fontsize=7, color=TEXT2)
            self.ax.legend(fontsize=6, framealpha=0.8)
        self.rf()


class LrChart(TrainChart):
    """学习率曲线"""
    def upd(self, steps, lrs):
        self.clr()
        if steps and len(steps) and any(v != 0 for v in lrs):
            self.ax.plot(steps, lrs, color=PURPLE, lw=1.5)
            self.ax.fill_between(steps, lrs, alpha=0.04, color=PURPLE)
            self.ax.set_title('Learning Rate', fontsize=9, color=TEXT, fontweight='bold')
            self.ax.set_xlabel('Step', fontsize=7, color=TEXT2)
            self.ax.set_ylabel('LR', fontsize=7, color=TEXT2)
        self.rf()
