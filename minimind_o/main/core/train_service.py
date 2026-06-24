# =============================================================================
# MiniMind-O Studio — 训练业务逻辑（参考 YOLO Training Studio 的 Trainer）
# =============================================================================
"""训练业务逻辑 — 工作线程 + 阶段管理"""

import os, sys, subprocess, threading
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal

from .base import *
from .base import PROJECT_ROOT


class TrainWorker(QObject):
    """训练工作线程（非 QThread，用 threading.Thread）"""
    log = pyqtSignal(str)
    phase_done = pyqtSignal(int)  # exit_code

    def __init__(self, cmd, workdir, env=None):
        super().__init__()
        self.cmd = cmd
        self.workdir = workdir
        self._env = env or os.environ.copy()
        self._stop_event = threading.Event()
        self._thread = None
        self.stdout_emitter = StreamEmitter(self.log)

    def _run(self):
        self.log.emit(format_log(get_timestamp(),
            f'<span style="color:{BLUE}">启动: {" ".join(self.cmd[-6:])}</span>'))
        proc = subprocess.Popen(
            self.cmd,
            cwd=self.workdir,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            bufsize=1, text=True, env=self._env,
            encoding='utf-8', errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
        )
        for line in iter(proc.stdout.readline, ''):
            if self._stop_event.is_set():
                # 等待进程优雅退出（已发送 .stop_signal）
                try:
                    proc.wait(timeout=15)
                except:
                    proc.terminate()
                    proc.wait()
                break
            if line:
                self.stdout_emitter.write(line)
        proc.wait()
        self.phase_done.emit(proc.returncode)

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        # 创建停止信号文件，让训练脚本保存权重后优雅退出
        try:
            sig_file = os.path.join(self.workdir, self.cmd[1] if len(self.cmd) > 1 else '', '.stop_signal')
            # 使用 save_dir 作为信号文件位置
            for i, arg in enumerate(self.cmd):
                if arg == '--save_dir' and i + 1 < len(self.cmd):
                    sig_file = os.path.join(self.cmd[i + 1], '.stop_signal')
                    break
            with open(sig_file, 'w') as f:
                f.write('stop')
        except:
            pass


class Trainer:
    """训练阶段管理器"""

    def __init__(self, studio, data_dir, phases, phase_switches,
                 log_panel, base_weight, model_name, full_data,
                 loss_chart, lr_chart, on_done_cb,
                 compile_checked, moe_checked,
                 lr_text, bs_val, ep_val, seq_val,
                 start_btn, stop_btn, skip_btn):
        self.studio = studio
        self.data_dir = data_dir
        self.phases = phases
        self.phase_switches = phase_switches
        self.base_weight = base_weight
        self.model_name = model_name
        self.full_data = full_data
        self.loss_chart = loss_chart
        self.lr_chart = lr_chart
        self.on_done_cb = on_done_cb
        self._steps = []
        self._total_losses = []
        self._text_losses = []
        self._audio_losses = []
        self._lrs = []
        self._chart_counter = 0
        self.log = log_panel
        self.compile_checked = compile_checked
        self.moe_checked = moe_checked
        self.lr_text = lr_text
        self.bs_val = bs_val
        self.ep_val = ep_val
        self.seq_val = seq_val
        self.start_btn = start_btn
        self.stop_btn = stop_btn
        self.skip_btn = skip_btn

        self._worker = None
        self._queue = []
        self._current_idx = 0

    def start(self):
        self._queue = []
        for i, sw in enumerate(self.phase_switches):
            if sw.isChecked():
                self._queue.append(i)

        if not self._queue:
            self.log.append(format_log(get_timestamp(),
                f'<span style="color:{RED}">请至少选择一个阶段</span>'))
            return

        self._current_idx = 0
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.skip_btn.setEnabled(True)
        self.log.clear()
        cfg_lines = [
            ('═══ 训练配置 ═══', PURPLE),
            (f'Base Weight: {self.base_weight}', TEXT2),
            (f'Model Name: {self.model_name}', TEXT2),
            (f'Dataset: {"Full" if self.full_data else "Mini"}', TEXT2),
            (f'LR: {self.lr_text} | Batch: {self.bs_val} | Epochs: {self.ep_val} | Max Seq: {self.seq_val}', TEXT2),
            (f'MoE: {"Yes" if self.moe_checked else "No"} | Compile: {"Yes" if self.compile_checked else "No"}', TEXT2),
        ]
        for text, color in cfg_lines:
            self.log.append(format_log(get_timestamp(), f'<span style="color:{color}">{text}</span>'))
            print(f'[{get_timestamp()}] {text}')
        self._run_next()

    def _run_next(self):
        if self._current_idx >= len(self._queue):
            self.log.append(format_log(get_timestamp(),
                f'<span style="color:{GREEN};font-weight:600">所有阶段训练完成</span>'))
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.skip_btn.setEnabled(False)
            if self.on_done_cb:
                self.on_done_cb()
            return

        idx = self._queue[self._current_idx]
        name, data_file, seq_len, mode, lr, bs = self.phases[idx]

        # 计算 from_weight 和 save_weight
        if self._current_idx == 0:
            from_w = self.base_weight
        else:
            from_w = self.model_name
        save_w = self.model_name

        # 数据集文件名：开启全量则去掉 _mini 后缀
        data_file_actual = data_file
        if self.full_data:
            data_file_actual = data_file.replace('_mini', '')

        self.log.append(format_log(get_timestamp(),
            f'<span style="color:{BLUE};font-weight:600">阶段 {self._current_idx+1}/{len(self._queue)}: {name} ({data_file_actual})</span>'))

        # 构建命令
        env = os.environ.copy()
        env['USE_TF'] = '0'  # 防止 transformers 导入 tensorflow（numpy 2.x 兼容）
        env['HF_HUB_OFFLINE'] = '1'  # 强制 transformers 使用本地文件，不校验 repo_id

        cmd = [
            sys.executable, '-u',
            str(PROJECT_ROOT / 'minimind_o' / 'engine' / 'trainer' / 'train_sft_omni.py'),
            '--data_path', str(Path(self.data_dir) / data_file_actual),
            '--save_dir', str(PROJECT_ROOT / 'output'),
            '--save_weight', save_w,
            '--from_weight', from_w,
            '--learning_rate', self.lr_text,
            '--batch_size', str(self.bs_val),
            '--epochs', str(self.ep_val),
            '--max_seq_len', str(seq_len),
            '--hidden_size', '768',
            '--num_hidden_layers', '8',
            '--num_workers', '0',  # Windows 多进程兼容
        ]
        if mode != 'all':
            cmd.extend(['--mode', mode])
        cmd.extend(['--use_compile', '0'])  # Windows 无 Triton，无法使用 torch.compile
        cmd.extend(['--use_moe', '1' if self.moe_checked else '0'])
        cmd.extend(['--from_resume', '0' if self._current_idx == 0 else '1'])

        # 编码器路径
        paths = load_paths()
        cmd.extend(['--audio_encoder_dir', paths.get('sense_voice', str(PROJECT_ROOT / 'models' / 'SenseVoiceSmall'))])
        cmd.extend(['--vision_dir', paths.get('siglip2', str(PROJECT_ROOT / 'models' / 'siglip2-base-p32-256-ve'))])

        self._worker = TrainWorker(cmd, str(PROJECT_ROOT), env=env)
        self._worker.log.connect(self._on_train_log)
        self._worker.phase_done.connect(self._on_done)
        self._worker.start()

    def _on_train_log(self, html_line):
        """处理训练日志：追加到日志面板 + 解析数值更新图表"""
        self.log.append(html_line)
        # 解析 Epoch 行: Epoch:[1/5](100/52039), loss:12.9822, text:6.2334, audio:6.7487, lr:0.00050000
        import re
        m = re.search(r'Epoch:\[\d+/\d+\]\((\d+)/\d+\), loss:\s*([\d.]+), text:\s*([\d.]+), audio:\s*([\d.]+), lr:\s*([\d.eE+-]+)', html_line)
        if m:
            step = int(m.group(1))
            total_loss = float(m.group(2))
            text_loss = float(m.group(3))
            audio_loss = float(m.group(4))
            lr = float(m.group(5))
            self._steps.append(step)
            self._total_losses.append(total_loss)
            self._text_losses.append(text_loss)
            self._audio_losses.append(audio_loss)
            self._lrs.append(lr)
            # 每 5 条更新一次图表减少卡顿
            self._chart_counter += 1
            if self._chart_counter % 5 == 0 or self._chart_counter <= 3:
                if self.loss_chart:
                    self.loss_chart.upd(self._steps, self._total_losses, self._text_losses, self._audio_losses)
                if self.lr_chart:
                    self.lr_chart.upd(self._steps, self._lrs)

    def _on_done(self, exit_code):
        if exit_code == 0:
            self.log.append(format_log(get_timestamp(),
                f'<span style="color:{GREEN}">阶段完成 (exit={exit_code})</span>'))
            self._current_idx += 1
            QTimer.singleShot(500, self._run_next)
        else:
            self.log.append(format_log(get_timestamp(),
                f'<span style="color:{RED};font-weight:600">阶段失败 (exit={exit_code})</span>'))
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.skip_btn.setEnabled(False)

    def stop(self):
        if self._worker:
            self._worker.stop()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.skip_btn.setEnabled(False)
        self.log.append(format_log(get_timestamp(),
            f'<span style="color:{AMBER}">训练已手动停止</span>'))
        if self.on_done_cb:
            self.on_done_cb()

    def skip(self):
        if self._worker:
            self._worker.stop()
        self._current_idx += 1
        QTimer.singleShot(500, self._run_next)
