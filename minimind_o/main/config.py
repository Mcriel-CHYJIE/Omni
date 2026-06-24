"""MiniMind-O Studio — 配置模块"""
import json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # 09_minimind-o/

# ── JSON 配置文件 ──
if getattr(sys, 'frozen', False):
    _CFG_DIR = Path(os.environ.get('APPDATA', ROOT)) / 'MiniMind-O Studio'
else:
    _CFG_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = _CFG_DIR / 'settings.json'

_DEFAULT_PATHS = {
    'sense_voice': str(ROOT / 'models' / 'SenseVoiceSmall'),
    'siglip2': str(ROOT / 'models' / 'siglip2-base-p32-256-ve'),
    'mimi': str(ROOT / 'models' / 'mimi'),
    'campplus': str(ROOT / 'models' / 'campplus'),
    'llm_weight': str(ROOT / 'models' / 'weights' / 'llm_768.pth'),
    'dataset': str(ROOT / 'dataset'),
    'output': str(ROOT / 'output'),
}


def load_settings() -> dict:
    defaults = {}
    if SETTINGS_FILE.exists():
        try:
            saved = json.loads(SETTINGS_FILE.read_text('utf-8'))
            defaults.update(saved)
        except:
            pass
    return defaults


def save_settings(data: dict):
    _CFG_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), 'utf-8')


def load_paths() -> dict:
    defaults = dict(_DEFAULT_PATHS)
    data = load_settings()
    saved_paths = data.get('paths', {})
    defaults.update(saved_paths)
    return defaults


def save_paths(paths: dict):
    data = load_settings()
    data['paths'] = paths
    save_settings(data)
