"""
文字转语音引擎
Text-to-Speech Engine
"""

import os
import asyncio
import edge_tts
from pathlib import Path
from typing import Optional, List, Dict
import sys

sys.path.insert(0, str(Path(__file__).parent))
from config import get_settings


class TTSEngine:
    """文字转语音引擎"""

    def __init__(self):
        """初始化TTS引擎"""
        self.settings = get_settings()
        self.audio_dir = Path(__file__).parent.parent / self.settings.directories.audio
        self.audio_dir.mkdir(parents=True, exist_ok=True)

        # 支持的语音映射
        self.voice_map = {
            # 英语
            "en-US": "en-US-AriaNeural",
            "en-GB": "en-GB-SoniaNeural",
            "en-AU": "en-AU-NatashaNeural",
            "en-IN": "en-IN-HeeraNeural",
            # 中文
            "zh-CN": "zh-CN-XiaoxiaoNeural",
            "zh-TW": "zh-CN-HuiYuanNeural",
            "zh-HK": "zh-HK-HiuGaaiNeural",
        }

    async def _synthesize_async(
        self,
        text: str,
        voice: str,
        language: str
    ) -> str:
        """
        异步生成语音

        Args:
            text: 输入文本
            voice: 语音名称
            language: 语言代码

        Returns:
            音频文件路径
        """
        try:
            # 生成唯一文件名
            import uuid
            file_id = str(uuid.uuid4())
            audio_filename = f"{file_id}.mp3"
            audio_path = self.audio_dir / audio_filename

            # 使用edge-tts生成语音
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(audio_path))

            return str(audio_path)

        except Exception as e:
            print(f"TTS生成失败: {e}")
            raise

    def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        language: str = "en-US"
    ) -> str:
        """
        生成语音（同步接口）

        Args:
            text: 输入文本
            voice: 语音名称，如果为None则根据语言自动选择
            language: 语言代码

        Returns:
            音频文件路径
        """
        # 确定语音
        if voice is None:
            voice = self.voice_map.get(language, self.settings.tts.default_voice_en)

        # 使用asyncio.run()创建新的事件循环
        try:
            audio_path = asyncio.run(
                self._synthesize_async(text, voice, language)
            )
            return audio_path
        except RuntimeError as e:
            if "Cannot run the event loop while another loop is running" in str(e):
                # 如果已有事件循环，使用nest或直接运行
                return asyncio.get_event_loop().run_until_complete(
                    self._synthesize_async(text, voice, language)
                )
            raise

    def get_available_voices(self) -> List[Dict[str, str]]:
        """
        获取可用的语音列表

        Returns:
            语音列表，每个语音包含名称、性别、语言等信息
        """
        # edge-tts支持的所有语音
        voices = [
            {"id": "en-US-AriaNeural", "name": "Aria", "gender": "Female", "language": "en-US"},
            {"id": "en-US-GuyNeural", "name": "Guy", "gender": "Male", "language": "en-US"},
            {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "Female", "language": "en-US"},
            {"id": "en-US-AriaNeural", "name": "Aria", "gender": "Female", "language": "en-US"},
            {"id": "en-GB-SoniaNeural", "name": "Sonia", "gender": "Female", "language": "en-GB"},
            {"id": "en-GB-RyanNeural", "name": "Ryan", "gender": "Male", "language": "en-GB"},
            {"id": "zh-CN-XiaoxiaoNeural", "name": "晓晓", "gender": "Female", "language": "zh-CN"},
            {"id": "zh-CN-YunxiNeural", "name": "云希", "gender": "Male", "language": "zh-CN"},
            {"id": "zh-CN-YunyangNeural", "name": "云扬", "gender": "Male", "language": "zh-CN"},
            {"id": "zh-CN-XiaoyouNeural", "name": "晓悠", "gender": "Female", "language": "zh-CN"},
        ]

        # 去重
        seen = set()
        unique_voices = []
        for voice in voices:
            if voice["id"] not in seen:
                seen.add(voice["id"])
                unique_voices.append(voice)

        return unique_voices

    def synthesize_batch(
        self,
        texts: List[str],
        voice: Optional[str] = None,
        language: str = "en-US"
    ) -> List[str]:
        """
        批量生成语音

        Args:
            texts: 文本列表
            voice: 语音名称
            language: 语言代码

        Returns:
            音频文件路径列表
        """
        audio_paths = []

        for text in texts:
            try:
                audio_path = self.synthesize(text, voice, language)
                audio_paths.append(audio_path)
            except Exception as e:
                print(f"批量TTS失败: {text[:50]}... - {e}")
                audio_paths.append(None)

        return audio_paths

    def get_voice_for_language(self, language: str) -> str:
        """
        根据语言获取默认语音

        Args:
            language: 语言代码

        Returns:
            语音ID
        """
        return self.voice_map.get(language, self.settings.tts.default_voice_en)

    def text_preprocessing(self, text: str) -> str:
        """
        文本预处理

        Args:
            text: 原始文本

        Returns:
            处理后的文本
        """
        import re

        # 清理多余的空白字符
        text = re.sub(r'\s+', ' ', text).strip()

        # 处理常见的缩写
        abbreviations = {
            "Mr.": "Mister",
            "Mrs.": "Missus",
            "Dr.": "Doctor",
            "Prof.": "Professor",
            "vs.": "versus",
            "etc.": "etcetera",
            "i.e.": "that is",
            "e.g.": "for example",
        }

        for abbr, full in abbreviations.items():
            text = text.replace(abbr, full)

        return text
