# MiniMind-O Studio

基于 PyQt5 的 Omni 多模态模型训练与推理 GUI，支持文本/语音/图像三模态交互。

## 环境

```bash
conda create -n minimind python=3.11
conda activate minimind
pip install -r minimind_o/requirements.txt
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install PyQt5 soundfile librosa pydub
```

## 启动

```bash
python run.py
```

## 项目结构

```
09_minimind-o/
├── run.py              ← 启动入口
├── minimind_o/         ← 程序代码
│   ├── main/           ← GUI
│   ├── engine/         ← 引擎（训练/推理）
│   └── docs/
├── models/             ← 模型（需下载）
│   ├── SenseVoiceSmall/  ← 语音编码器
│   ├── siglip2-base-.../ ← 视觉编码器
│   ├── mimi/             ← 音频编解码器
│   ├── campplus/         ← 说话人编码器
│   ├── speaker/          ← 音色数据
│   ├── weights/          ← 训练好的权重
│   └── minimind-3o/      ← Transformers 格式模型
├── dataset/            ← 训练数据（需下载）
├── output/             ← 输出
└── data/
```

## 下载模型

模型文件太大，未包含在仓库中。请从原作者仓库下载后放入对应目录：

### 编码器模型

```bash
# 从 HuggingFace 下载（推荐）
# SenseVoice 语音编码器
git lfs clone https://huggingface.co/FunAudioLLM/SenseVoiceSmall models/SenseVoiceSmall

# SigLIP2 视觉编码器
git lfs clone https://huggingface.co/google/siglip2-base-patch16-256 models/siglip2-base-p32-256-ve

# Mimi 音频编解码器
git lfs clone https://huggingface.co/kyutai/mimi models/mimi

# 说话人编码器
# 从 https://github.com/jingyaogong/minimind-o 下载 model/campplus/
```

### 预训练权重

从 [jingyaogong/minimind-o/releases](https://github.com/jingyaogong/minimind-o/releases) 下载：

| 文件 | 下载后放入 |
|------|-----------|
| `llm_768.pth` | `models/weights/` |
| `sft_omni_768.pth` | `models/weights/` |

### 训练数据

从 [jingyaogong/minimind-o/releases](https://github.com/jingyaogong/minimind-o/releases) 下载 parquet 文件放入 `dataset/`。

> 快速体验用 mini 版本（~1.5h 跑完），完整版 5GB+ 每文件。

| 文件 | 大小 | 说明 |
|------|------|------|
| `sft_t2a_mini.parquet` | 1.5G | 文本→音频（快速入门） |
| `sft_a2a_mini.parquet` | 841M | 音频→音频（快速入门） |
| `sft_t2a.parquet` | 5.0G | 文本→音频（完整版） |
| `sft_a2a.parquet` | 5.4G | 音频→音频（完整版） |
| `sft_i2t.parquet` | 4.6G | 图像→文本（完整版） |

## 推理

1. 切到 **Inference** 页
2. 选权重（训练好的 `sft_zero_768` 或预训练 `sft_omni_768`）
3. 选模式（text / multi / audio / clone / image / mix）
4. 点击 **Start Model** 加载模型
5. 在输入框打字，Enter 发送

### 推理模式

| 模式 | 说明 |
|------|------|
| text | 纯文本问答 |
| multi | 多轮对话 |
| audio | 音频输入→语音回复 |
| clone | 音色克隆 |
| image | 图像理解 |
| mix | 混合模式 |

### 语音输出

开启 **Audio** 开关后，AI 回答会自动合成语音并播放。
