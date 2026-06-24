# =============================================================================
# MiniMind-O Studio — 主窗口（参考 YOLO Training Studio 架构）
# =============================================================================
"""MiniMind-O Studio — WeChat 风格侧边栏主界面"""

import sys, os, json
from pathlib import Path

from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QTimer, QSize
from PyQt5.QtGui import QFont, QIcon, QPixmap, QPainter, QColor, QPen

from .core.base import *
from .core.base import _IS_DARK, STYLE, DARK_QSS
from .core.train import TrainTab
from .core.infer import InferTab
from .core.settings import SettingsTab

SIDE_W = 100

NAV_ITEMS = [
    ('🎯 Training',  'training'),
    ('💬 Inference',  'infer'),
    ('⚙ Settings',   'settings'),
]


def _make_icon(draw_func, size=20):
    """用 QPainter 绘制一个简单图标"""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    draw_func(p, size)
    p.end()
    return QIcon(pixmap)


def _nav_icons():
    """生成侧边栏图标"""
    from .core.base import TEXT
    c = QColor(TEXT)
    icons = {}

    # Training: 简单菱形
    def _train(p, s):
        p.setPen(QPen(c, 2))
        p.setBrush(Qt.NoBrush)
        p.drawLine(s//2, 2, s-2, s//2)
        p.drawLine(s-2, s//2, s//2, s-2)
        p.drawLine(s//2, s-2, 2, s//2)
        p.drawLine(2, s//2, s//2, 2)
    icons['training'] = _make_icon(_train)

    # Inference: 三角形
    def _infer(p, s):
        p.setBrush(c)
        p.setPen(Qt.NoPen)
        pts = [(3, 3), (3, s-3), (s-3, s//2)]
        poly = __import__('PyQt5.QtCore').QtCore.QPolygon([__import__('PyQt5.QtCore').QtCore.QPoint(*pt) for pt in pts])
        p.drawPolygon(poly)
    icons['infer'] = _make_icon(_infer)

    # Settings: 方块+叉
    def _sett(p, s):
        p.setPen(QPen(c, 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(4, 4, s-8, s-8)
        p.drawLine(4, 4, s-4, s-4)
    icons['settings'] = _make_icon(_sett)

    return icons


class MainWindow(QMainWindow):
    """MiniMind-O Studio 主窗口"""

    def __init__(self):
        super().__init__()
        self._nav_btns = []
        self._tabs = {}
        self._current_tab_key = ''
        self._detect_gpu()
        self._build()
        self._create_tabs()
        self._start_sys_monitor()

    def _detect_gpu(self):
        self.gpu_ok = False
        self.gpu_name = 'N/A'
        self.gpu_mem = ''
        self.cpu_name = 'N/A'
        self.cpu_count = 4
        try:
            import torch
            self.gpu_ok = torch.cuda.is_available()
            self.gpu_name = torch.cuda.get_device_name(0) if self.gpu_ok else 'N/A'
            self.gpu_mem = f'{torch.cuda.get_device_properties(0).total_memory/1e9:.0f}GB' if self.gpu_ok else ''
        except:
            pass
        import multiprocessing, platform
        self.cpu_count = max(1, multiprocessing.cpu_count())
        try:
            self.cpu_name = platform.processor() or 'N/A'
        except:
            pass

    def _build(self):
        self.setWindowTitle('MiniMind-O Studio')
        self.setMinimumSize(1100, 680)
        self.setStyleSheet(STYLE)

        c = QWidget()
        self.setCentralWidget(c)
        ml = QVBoxLayout(c)
        ml.setContentsMargins(0, 0, 0, 0)
        ml.setSpacing(0)

        # 顶栏
        ml.addWidget(self._build_top())

        # 中间
        mid = QWidget()
        mid_lo = QHBoxLayout(mid)
        mid_lo.setContentsMargins(0, 0, 0, 0)
        mid_lo.setSpacing(0)
        mid_lo.addWidget(self._build_sidebar())

        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet('color:#e5e5e5;')
        mid_lo.addWidget(sep)

        self.stack = QStackedWidget()
        mid_lo.addWidget(self.stack, 1)
        ml.addWidget(mid, 1)

        # 底栏
        ml.addWidget(self._build_bottom())

    def _build_top(self):
        w = QWidget()
        w.setFixedHeight(40)
        w.setStyleSheet(f'background:{TOP_BG};border-bottom:1px solid {BORDER};')
        lo = QHBoxLayout(w)
        lo.setContentsMargins(14, 0, 14, 0)
        lo.setSpacing(8)

        title = QLabel('MiniMind-O Studio')
        title.setStyleSheet(
            f'font-size:14px;font-weight:700;color:{TEXT};background:transparent;')
        lo.addWidget(title)

        self._tabLabel = QLabel('Training')
        self._tabLabel.setStyleSheet(
            f'font-size:11px;font-weight:400;color:{TEXT2};background:transparent;margin-left:2px;')
        lo.addWidget(self._tabLabel)

        lo.addStretch()

        # 打开项目目录按钮
        self._folderBtn = QPushButton()
        self._folderBtn.setToolTip('Open project folder')
        self._folderBtn.setFixedSize(32, 28)
        self._folderBtn.setCursor(Qt.PointingHandCursor)
        icon = self.style().standardIcon(QStyle.SP_DirIcon)
        if not icon.isNull():
            self._folderBtn.setIcon(icon)
        else:
            self._folderBtn.setText('[=]')
        self._folderBtn.setStyleSheet(f'''
            QPushButton{{background:{BG};border:1px solid {BORDER};
                border-radius:4px;color:{TEXT2};padding:0;font-size:14px;}}
            QPushButton:hover{{background:{BTN_HOVER};color:{TEXT};}}
        ''')
        self._folderBtn.clicked.connect(self._open_project_dir)
        lo.addWidget(self._folderBtn)

        self._topBar = w
        return w

    def _build_sidebar(self):
        w = QWidget()
        w.setFixedWidth(SIDE_W)
        w.setStyleSheet(f'background:{SIDE_BG};')
        lo = QVBoxLayout(w)
        lo.setContentsMargins(0, 6, 0, 6)
        lo.setSpacing(2)

        for label, key in NAV_ITEMS:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setFixedHeight(40)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f'''
                QPushButton{{
                    background:{SIDE_BG};border:none;border-radius:0;
                    text-align:left;padding:0 12px;
                    font-size:13px;font-weight:500;color:{TEXT2};
                    min-height:40px;max-height:40px;
                }}
                QPushButton:hover{{background:{SIDE_HOVER};color:{TEXT};}}
                QPushButton:checked{{
                    background:{SIDE_ACTIVE};color:{TEXT};font-weight:600;
                    border-left:3px solid {PRI};padding:0 9px;
                }}
            ''')
            btn.clicked.connect(lambda checked, k=key: self._switch(k))
            lo.addWidget(btn)
            self._nav_btns.append((btn, key))

        lo.addStretch()
        self._sidebar = w
        return w

    def _build_bottom(self):
        w = QWidget()
        w.setFixedHeight(26)
        w.setStyleSheet(f'background:{BOT_BG};')
        lo = QHBoxLayout(w)
        lo.setContentsMargins(10, 0, 10, 0)
        lo.setSpacing(12)

        dev_text = f'{self.gpu_name} ({self.gpu_mem})  {self.cpu_count} Core' if self.gpu_ok \
                   else f'{self.cpu_name}  {self.cpu_count} Core'
        dev_lbl = QLabel(dev_text)
        dev_lbl.setStyleSheet('font-size:10px;font-weight:600;color:#ccc;background:transparent;')
        lo.addWidget(dev_lbl)

        self._sys_data = {}
        for label, key in [('CPU', 'CPU'), ('MEM', 'MEM'), ('DSK', 'DSK')]:
            item = QWidget()
            item.setStyleSheet('background:transparent;')
            il = QHBoxLayout(item)
            il.setContentsMargins(0, 0, 0, 0)
            il.setSpacing(3)
            lbl = QLabel(label)
            lbl.setStyleSheet('font-size:8px;color:#888;background:transparent;font-weight:500;')
            il.addWidget(lbl)
            val = QLabel('--')
            val.setStyleSheet('font-size:9px;color:#ccc;background:transparent;font-weight:600;')
            il.addWidget(val)
            lo.addWidget(item)
            self._sys_data[key] = val

        if self.gpu_ok:
            for label, key in [('GPU', 'GPU'), ('VRAM', 'VRM')]:
                item = QWidget()
                item.setStyleSheet('background:transparent;')
                il = QHBoxLayout(item)
                il.setContentsMargins(0, 0, 0, 0)
                il.setSpacing(3)
                lbl = QLabel(label)
                lbl.setStyleSheet('font-size:8px;color:#888;background:transparent;font-weight:500;')
                il.addWidget(lbl)
                val = QLabel('--')
                val.setStyleSheet('font-size:9px;color:#ccc;background:transparent;font-weight:600;')
                il.addWidget(val)
                lo.addWidget(item)
                self._sys_data[key] = val

        lo.addStretch()
        self._bottomBar = w
        return w

    def _switch(self, key):
        for btn, k in self._nav_btns:
            btn.setChecked(k == key)
        tab = self._tabs.get(key)
        if tab:
            self.stack.setCurrentWidget(tab)
        for label, k in NAV_ITEMS:
            if k == key:
                self._tabLabel.setText(label)
                break
        self._current_tab_key = key

    def _create_tabs(self):
        pages = [
            ('training',  TrainTab(self)),
            ('infer',     InferTab(self)),
            ('settings',  SettingsTab(self)),
        ]
        for key, tab in pages:
            self._tabs[key] = tab
            self.stack.addWidget(tab)
            if key == 'settings' and hasattr(tab, 'theme_changed'):
                tab.theme_changed.connect(self._on_theme_changed)

        if self._nav_btns:
            self._nav_btns[0][0].setChecked(True)
            self._switch('training')

    def _on_theme_changed(self, is_dark):
        if is_dark:
            self.setStyleSheet(DARK_QSS)
            self._topBar.setStyleSheet('background:#2d2d2d;border-bottom:1px solid #3d3d3d;')
            self._sidebar.setStyleSheet('background:#252526;')
            for btn, _ in self._nav_btns:
                btn.setStyleSheet('''
                    QPushButton{background:#252526;border:none;border-radius:0;
                        text-align:left;padding:0 12px;font-size:13px;font-weight:500;
                        color:#999;min-height:40px;max-height:40px;}
                    QPushButton:hover{background:#333;color:#e0e0e0;}
                    QPushButton:checked{background:#2d2d2d;color:#e0e0e0;
                        font-weight:600;border-left:3px solid #07C160;padding:0 9px;}
                ''')
            self._bottomBar.setStyleSheet('background:#1a1a1a;')
        else:
            self.setStyleSheet(STYLE)
            self._topBar.setStyleSheet(f'background:{TOP_BG};border-bottom:1px solid {BORDER};')
            self._sidebar.setStyleSheet(f'background:{SIDE_BG};')
            for btn, _ in self._nav_btns:
                btn.setStyleSheet(f'''
                    QPushButton{{background:{SIDE_BG};border:none;border-radius:0;
                        text-align:left;padding:0 12px;font-size:13px;font-weight:500;
                        color:{TEXT2};min-height:40px;max-height:40px;}}
                    QPushButton:hover{{background:{SIDE_HOVER};color:{TEXT};}}
                    QPushButton:checked{{background:{SIDE_ACTIVE};color:{TEXT};
                        font-weight:600;border-left:3px solid {PRI};padding:0 9px;}}
                ''')
            self._bottomBar.setStyleSheet(f'background:{BOT_BG};')

    def _start_sys_monitor(self):
        self._sysTimer = QTimer()
        self._sysTimer.timeout.connect(self._update_sys)
        self._sysTimer.start(3000)

    def _update_sys(self):
        if not hasattr(self, '_sys_data'):
            return
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=0)
            mem = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent
            if 'CPU' in self._sys_data:
                self._sys_data['CPU'].setText(f'{cpu:.0f}%')
            if 'MEM' in self._sys_data:
                self._sys_data['MEM'].setText(f'{mem:.0f}%')
            if 'DSK' in self._sys_data:
                self._sys_data['DSK'].setText(f'{disk:.0f}%')
        except:
            pass
        try:
            import torch
            if torch.cuda.is_available():
                free, total = torch.cuda.mem_get_info()
                vram = (total - free) / total * 100
                if 'VRM' in self._sys_data:
                    self._sys_data['VRM'].setText(f'{vram:.0f}%')
        except:
            pass
        try:
            import subprocess
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            r = subprocess.run(
                ['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'],
                capture_output=True, text=True, timeout=2,
                startupinfo=si, creationflags=subprocess.CREATE_NO_WINDOW)
            if r.returncode == 0 and r.stdout.strip():
                gpu = float(r.stdout.strip())
                if 'GPU' in self._sys_data:
                    self._sys_data['GPU'].setText(f'{gpu:.0f}%')
        except:
            pass

    def _open_project_dir(self):
        """在资源管理器中打开项目根目录"""
        import subprocess, os
        path = str(Path(__file__).resolve().parent.parent.parent)
        if os.name == 'nt':
            subprocess.Popen(['explorer', path], creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            subprocess.Popen(['xdg-open', path])

    def closeEvent(self, event):
        tab = self._tabs.get('training')
        if tab and hasattr(tab, 'trainer') and tab.trainer:
            reply = QMessageBox.question(self, 'Training in progress',
                'Training is running. Are you sure you want to exit?\n\nThe training will be interrupted.',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply != QMessageBox.Yes:
                event.ignore()
                return
        event.accept()
