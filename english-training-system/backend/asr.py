"""
语音识别引擎
Automatic Speech Recognition Engine
"""

import os
import torch
import whisper
from pathlib import Path
from typing import Optional, Dict, List
import sys

sys.path.insert(0, str(Path(__file__).parent))
from config import get_settings


class ASREngine:
    """语音识别引擎（基于OpenAI Whisper）"""

    def __init__(self):
        """初始化ASR引擎"""
        self.settings = get_settings()
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Whisper模型选项
        self.model_sizes = {
            "tiny": "tiny",
            "base": "base",
            "small": "small",
            "medium": "medium",
            "large": "large",
        }

        # 语言代码映射
        self.language_map = {
            "en": "english",
            "zh": "chinese",
            "zh-CN": "chinese",
            "en-US": "english",
            "en-GB": "english",
        }

    def load_model(self, model_size: Optional[str] = None) -> None:
        """
        加载Whisper模型

        Args:
            model_size: 模型大小，如果为None则使用配置中的值
        """
        if self.model is not None:
            return

        if model_size is None:
            model_size = self.settings.asr.model_size

        # 验证模型大小
        if model_size not in self.model_sizes:
            print(f"警告: 未知的模型大小 {model_size}，使用 'base'")
            model_size = "base"

        print(f"加载Whisper {model_size} 模型...")
        print(f"设备: {self.device}")

        try:
            self.model = whisper.load_model(
                model_size,
                device=self.device
            )
            print(f"Whisper {model_size} 模型加载完成")
        except Exception as e:
            print(f"加载模型失败: {e}")
            # 降级到CPU
            self.device = "cpu"
            self.model = whisper.load_model(
                model_size,
                device=self.device
            )

    def transcribe(
        self,
        audio_path: str,
        language: str = "en"
    ) -> Dict:
        """
        语音转文字

        Args:
            audio_path: 音频文件路径
            language: 语言代码

        Returns:
            识别结果，包含text、language、confidence等
        """
        # 确保模型已加载
        if self.model is None:
            self.load_model()

        # 验证音频文件
        audio_file = Path(audio_path)
        if not audio_file.exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")

        try:
            # 准备音频
            audio = whisper.load_audio(audio_path)

            # 转录参数
            options = {}

            # 设置语言
            if language in self.language_map:
                options["language"] = self.language_map[language]

            # 执行转录
            result = self.model.transcribe(audio, **options)

            # 计算置信度（基于日志概率）
            text = result["text"].strip()

            # 简单置信度计算（Whisper不直接提供，使用文本长度等估算）
            confidence = self._estimate_confidence(result, text)

            return {
                "text": text,
                "language": language,
                "confidence": confidence,
                "segments": result.get("segments", []),
                "duration": result.get("duration", 0),
            }

        except Exception as e:
            print(f"语音识别失败: {e}")
            raise

    def _estimate_confidence(
        self,
        result: Dict,
        text: str
    ) -> float:
        """
        估算识别置信度

        Args:
            result: Whisper返回的结果
            text: 识别的文本

        Returns:
            置信度分数（0-1）
        """
        # 基础置信度
        confidence = 0.8

        # 根据文本长度调整
        if len(text) > 0:
            # 较长的文本通常置信度更高
            confidence += min(len(text) / 1000, 0.1)

        # 根据是否存在".."等不确定标记调整
        if "..." in text:
            confidence -= 0.05

        # 根据词错误率调整（如果有参考文本）
        # 这里简单处理
        confidence = max(0.0, min(1.0, confidence))

        return confidence

    def transcribe_batch(
        self,
        audio_paths: List[str],
        language: str = "en"
    ) -> List[Dict]:
        """
        批量语音识别

        Args:
            audio_paths: 音频文件路径列表
            language: 语言代码

        Returns:
            识别结果列表
        """
        results = []

        for audio_path in audio_paths:
            try:
                result = self.transcribe(audio_path, language)
                results.append(result)
            except Exception as e:
                print(f"批量ASR失败: {audio_path} - {e}")
                results.append({
                    "text": "",
                    "language": language,
                    "confidence": 0.0,
                    "error": str(e),
                })

        return results

    def get_supported_languages(self) -> List[str]:
        """
        获取支持的语言列表

        Returns:
            支持的语言代码列表
        """
        return self.settings.asr.supported_languages

    def get_model_info(self) -> Dict:
        """
        获取模型信息

        Returns:
            模型信息字典
        """
        return {
            "model_size": self.settings.asr.model_size,
            "device": self.device,
            "supported_languages": self.get_supported_languages(),
        }

    def word_level_transcribe(
        self,
        audio_path: str,
        language: str = "en"
    ) -> Dict:
        """
        词级别的语音识别

        Args:
            audio_path: 音频文件路径
            language: 语言代码

        Returns:
            包含词级别时间戳的识别结果
        """
        # 确保模型已加载
        if self.model is None:
            self.load_model()

        # 验证音频文件
        audio_file = Path(audio_path)
        if not audio_file.exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")

        try:
            # 准备音频
            audio = whisper.load_audio(audio_path)

            # 转录参数（包含词级时间戳）
            options = {
                "word_timestamps": True,
            }

            # 设置语言
            if language in self.language_map:
                options["language"] = self.language_map[language]

            # 执行转录
            result = self.model.transcribe(audio, **options)

            return {
                "text": result["text"],
                "language": language,
                "words": self._extract_words(result),
            }

        except Exception as e:
            print(f"词级语音识别失败: {e}")
            raise

    def _extract_words(self, result: Dict) -> List[Dict]:
        """
        提取词级信息

        Args:
            result: Whisper返回的结果

        Returns:
            词列表，包含词文本、开始时间、结束时间
        """
        words = []

        for segment in result.get("segments", []):
            for word in segment.get("words", []):
                words.append({
                    "word": word.get("word", "").strip(),
                    "start": word.get("start", 0),
                    "end": word.get("end", 0),
                })

        return words

    def audio_preprocessing(self, audio_path: str) -> str:
        """
        音频预处理

        Args:
            audio_path: 原始音频文件路径

        Returns:
            处理后的音频文件路径
        """
        import subprocess
        import librosa
        import numpy as np

        # 转换为16kHz单声道 WAV
        output_path = str(Path(audio_path).with_suffix(".processed.wav"))

        try:
            # 使用ffmpeg转换
            subprocess.run([
                "ffmpeg", "-y",
                "-i", audio_path,
                "-ar", "16000",
                "-ac", "1",
                "-c:a", "pcm_s16le",
                output_path
            ], check=True, capture_output=True)

            return output_path

        except subprocess.CalledProcessError:
            # 如果ffmpeg不可用，使用librosa
            y, sr = librosa.load(audio_path, sr=16000, mono=True)

            # 保存为WAV
            import scipy.io.wavfile
            scipy.io.wavfile.write(output_path, 16000, y.astype(np.int16))

            return output_path
