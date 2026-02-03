---
AIGC:
    ContentProducer: Minimax Agent AI
    ContentPropagator: Minimax Agent AI
    Label: AIGC
    ProduceID: "00000000000000000000000000000000"
    PropagateID: "00000000000000000000000000000000"
    ReservedCode1: 30450220288f1dfed5f26553115af5239dc4245ee8aeec9fa47d61d59faa47264abf0e93022100881a30ced74722f71c0d2091be779f8c91d94b3968e9fd89e0b666d93bfacd5d
    ReservedCode2: 3046022100c221158ca9655408e13c60e315c671f76ef4ac096ee7c6c875c3b1ffefdcb68d022100ccea011cbb21e8364c511d8c3c2e2dc5acb144adfe6ca226e8f32ed7f04a584b
---

# 英语发音训练系统 (English Training System)

一个基于AI的英语发音训练系统，提供文字转语音、语音识别、发音评估和错误纠正功能。

## 功能特点

- **文字转语音 (TTS)**: 使用Edge TTS生成标准发音
- **语音识别 (ASR)**: 使用OpenAI Whisper进行语音识别
- **发音评估**: 音素级别的准确度评估
- **流利度分析**: 语速、停顿、填充词检测
- **错误纠正**: 详细的改进建议和发音指导

## 系统要求

- Python 3.8+
- ffmpeg (用于音频处理)

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 安装ffmpeg (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

### 3. 安装ffmpeg (macOS)

```bash
brew install ffmpeg
```

### 4. 安装ffmpeg (Windows)

从 https://ffmpeg.org/download.html 下载并添加到系统PATH

## 运行系统

### 1. 启动后端服务

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. 启动前端界面

在新的终端中：

```bash
streamlit run frontend/app.py
```

### 3. 访问系统

打开浏览器访问 http://localhost:8501

## 项目结构

```
english-training-system/
├── backend/               # 后端服务
│   ├── __init__.py
│   ├── main.py           # FastAPI主应用
│   ├── config.py         # 配置加载器
│   ├── tts.py            # 文字转语音模块
│   ├── asr.py            # 语音识别模块
│   ├── evaluator.py      # 发音评估模块
│   ├── fluency.py        # 流利度分析模块
│   └── corrector.py      # 错误纠正模块
├── frontend/
│   └── app.py            # Streamlit前端应用
├── data/                  # 数据存储目录
├── audio/                 # 音频文件目录
├── uploads/              # 上传文件目录
├── config.yaml           # 配置文件
└── requirements.txt      # 依赖列表
```

## 配置说明

所有配置都在 `config.yaml` 文件中，主要包括：

- **TTS配置**: 语音选择、语言支持
- **ASR配置**: Whisper模型大小选择
- **评估配置**: 评分权重、等级阈值
- **流利度配置**: 目标语速、停顿阈值

## API接口

### 文字转语音
- `POST /api/tts` - 生成语音
- `GET /api/voices` - 获取可用语音列表

### 语音识别
- `POST /api/asr` - 语音转文字

### 发音评估
- `POST /api/evaluate` - 评估发音

### 其他
- `GET /api/languages` - 获取支持的语言
- `GET /health` - 健康检查

## 使用说明

1. 在输入框中输入要练习的英文句子
2. 点击"生成发音"听标准发音
3. 点击"开始录音"朗读句子
4. 等待系统评估您的发音
5. 查看评分和改进建议
6. 根据建议重复练习直到掌握

## 技术栈

- **后端**: FastAPI, Python
- **前端**: Streamlit
- **语音识别**: OpenAI Whisper
- **文字转语音**: Edge TTS
- **音频处理**: Librosa, SciPy

## 许可证

MIT License
