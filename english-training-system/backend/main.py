"""
英语训练系统后端主应用
English Training System Backend Main Application
"""

import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager

# 添加backend目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import tempfile
import shutil
import uuid
import json

from config import get_settings
from tts import TTSEngine
from asr import ASREngine
from evaluator import PronunciationEvaluator
from fluency import FluencyAnalyzer
from corrector import ErrorCorrector

# 创建必要的目录
settings = get_settings()
dir_names = ['audio', 'uploads', 'data', 'logs']
for dir_name in dir_names:
    dir_path = Path(__file__).parent.parent / getattr(settings.directories, dir_name, dir_name)
    dir_path.mkdir(parents=True, exist_ok=True)

# 初始化核心引擎
tts_engine = TTSEngine()
asr_engine = ASREngine()
evaluator = PronunciationEvaluator()
fluency_analyzer = FluencyAnalyzer()
corrector = ErrorCorrector()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    print("英语训练系统启动中...")
    print(f"版本: {settings.app.version}")
    print(f"ASR模型: {settings.asr.model_size}")
    print("系统就绪！")

    yield

    # 关闭时
    print("英语训练系统关闭...")


# 创建FastAPI应用
app = FastAPI(
    title="英语发音训练系统 API",
    description="提供文字转语音、语音识别、发音评估等功能",
    version="2.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 数据模型 ====================

class TTSRequest(BaseModel):
    """TTS请求"""
    text: str
    language: str = "en-US"
    voice: Optional[str] = None


class TTSResponse(BaseModel):
    """TTS响应"""
    audio_url: str
    text: str
    language: str


class ASRRequest(BaseModel):
    """ASR请求"""
    language: str = "en"


class ASRResponse(BaseModel):
    """ASR响应"""
    text: str
    language: str
    confidence: float


class EvaluationRequest(BaseModel):
    """发音评估请求"""
    reference_text: str
    audio_url: Optional[str] = None


class EvaluationResponse(BaseModel):
    """发音评估响应"""
    overall_score: float
    overall_rating: str
    accuracy_score: float
    fluency_score: float
    completeness_score: float
    words: List[dict]
    suggestions: List[str]


class PracticeRecord(BaseModel):
    """练习记录"""
    id: str
    text: str
    score: float
    rating: str
    timestamp: str
    mistakes: List[dict] = []


# ==================== API端点 ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "英语发音训练系统",
        "version": "2.0.0",
        "status": "运行中"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.post("/api/tts", response_model=TTSResponse)
async def text_to_speech(request: TTSRequest):
    """
    文字转语音

    Args:
        request: TTS请求，包含文本、语言和语音选择

    Returns:
        TTS响应，包含音频URL
    """
    import asyncio

    try:
        # 确定语音
        if request.voice is None:
            if request.language.startswith("zh"):
                voice = settings.tts.default_voice_zh
            else:
                voice = settings.tts.default_voice_en
        else:
            voice = request.voice

        # 在线程池中执行TTS（避免阻塞事件循环）
        loop = asyncio.get_event_loop()
        audio_path = await loop.run_in_executor(
            None,
            lambda: tts_engine.synthesize(request.text, voice, request.language)
        )

        # 生成URL
        audio_filename = os.path.basename(audio_path)
        audio_url = f"/audio/{audio_filename}"

        return TTSResponse(
            audio_url=audio_url,
            text=request.text,
            language=request.language
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS失败: {str(e)}")


@app.post("/api/asr", response_model=ASRResponse)
async def speech_to_text(
    audio: UploadFile = File(...),
    language: str = Form("en")
):
    """
    语音识别

    Args:
        audio: 上传的音频文件
        language: 识别语言

    Returns:
        ASR响应，包含识别文本和置信度
    """
    try:
        # 保存上传的音频
        file_id = str(uuid.uuid4())
        audio_path = Path(__file__).parent.parent / "uploads" / f"{file_id}.wav"

        with open(audio_path, "wb") as f:
            shutil.copyfileobj(audio.file, f)

        # 语音识别
        result = asr_engine.transcribe(str(audio_path), language)

        # 清理上传的文件
        audio_path.unlink(missing_ok=True)

        return ASRResponse(
            text=result["text"],
            language=result["language"],
            confidence=result["confidence"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ASR失败: {str(e)}")


@app.post("/api/evaluate", response_model=EvaluationResponse)
async def evaluate_pronunciation(
    reference_text: str = Form(...),
    audio: UploadFile = File(...)
):
    """
    发音评估

    Args:
        reference_text: 参考文本
        audio: 用户朗读的音频文件

    Returns:
        发音评估结果
    """
    try:
        # 保存音频文件
        file_id = str(uuid.uuid4())
        audio_path = Path(__file__).parent.parent / "uploads" / f"{file_id}.wav"

        with open(audio_path, "wb") as f:
            shutil.copyfileobj(audio.file, f)

        # 语音识别获取用户朗读内容
        asr_result = asr_engine.transcribe(str(audio_path), "en")
        recognized_text = asr_result["text"]

        # 评估发音
        eval_result = evaluator.evaluate(
            reference_text=reference_text,
            audio_path=str(audio_path),
            recognized_text=recognized_text
        )

        # 分析流利度
        fluency_result = fluency_analyzer.analyze(str(audio_path), reference_text)

        # 综合评分
        accuracy = eval_result.get("accuracy_score", 0.0)
        fluency = fluency_result.get("fluency_score", 0.0)
        completeness = eval_result.get("completeness_score", 0.0)

        # 计算总体评分
        overall_score = (
            accuracy * settings.evaluation.scoring.accuracy_weight +
            fluency * settings.evaluation.scoring.fluency_weight +
            completeness * settings.evaluation.scoring.completeness_weight
        )

        # 评定等级
        if overall_score >= settings.evaluation.rating.excellent:
            rating = "优秀"
        elif overall_score >= settings.evaluation.rating.good:
            rating = "良好"
        elif overall_score >= settings.evaluation.rating.fair:
            rating = "一般"
        elif overall_score >= settings.evaluation.rating.poor:
            rating = "较差"
        else:
            rating = "不合格"

        # 获取纠正建议
        mistakes = eval_result.get("mistakes", [])
        suggestions = corrector.get_suggestions(mistakes)

        # 清理文件
        audio_path.unlink(missing_ok=True)

        return EvaluationResponse(
            overall_score=round(overall_score, 2),
            overall_rating=rating,
            accuracy_score=round(accuracy, 2),
            fluency_score=round(fluency, 2),
            completeness_score=round(completeness, 2),
            words=eval_result.get("words", []),
            suggestions=suggestions
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"评估失败: {str(e)}")


@app.get("/audio/{filename}")
async def get_audio(filename: str):
    """
    获取音频文件

    Args:
        filename: 音频文件名

    Returns:
        音频文件
    """
    audio_path = Path(__file__).parent.parent / "audio" / filename

    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="音频文件不存在")

    return FileResponse(
        path=str(audio_path),
        media_type="audio/mpeg"
    )


@app.get("/api/voices")
async def get_available_voices():
    """
    获取可用的语音列表

    Returns:
        可用语音列表
    """
    voices = tts_engine.get_available_voices()
    return {"voices": voices}


@app.get("/api/languages")
async def get_supported_languages():
    """
    获取支持的语言列表

    Returns:
        支持的语言列表
    """
    return {
        "tts_languages": settings.tts.supported_languages,
        "asr_languages": settings.asr.supported_languages
    }


# ==================== 启动入口 ====================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.debug
    )
