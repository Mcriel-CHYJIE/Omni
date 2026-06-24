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
├── models/             ← 模型
│   ├── SenseVoiceSmall/  ← 语音编码器
│   ├── siglip2-base-.../ ← 视觉编码器
│   ├── mimi/             ← 音频编解码器
│   ├── campplus/         ← 说话人编码器
│   ├── weights/          ← 训练好的权重
│   └── minimind-3o/      ← Transformers 格式模型
├── dataset/            ← 训练数据
├── output/             ← 输出
└── data/
```

## 训练

1. 切到 **Training** 页
2. 确保 Dataset 路径指向 `dataset/`
3. 配置超参数（LR、Batch Size、Epochs、Seq Len）
4. 勾选训练阶段（T2A → A2A Projector → A2A Full）
5. 点击 **Start**

训练分三阶段，mini 数据集约 1.5 小时跑完。

### 数据集说明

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
