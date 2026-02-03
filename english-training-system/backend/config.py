"""
配置加载器
Configuration Loader
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """应用配置"""
    name: str = "英语发音训练系统"
    version: str = "2.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000


class DirectoriesConfig(BaseModel):
    """目录配置"""
    audio: str = "audio"
    uploads: str = "uploads"
    models: str = "models"
    data: str = "data"
    tests: str = "tests"


class TTSConfig(BaseModel):
    """TTS配置"""
    default_voice_en: str = "en-US-AriaNeural"
    default_voice_zh: str = "zh-CN-XiaoxiaoNeural"
    supported_languages: list = Field(default_factory=lambda: ["en-US", "zh-CN"])
    audio_format: str = "mp3"
    sample_rate: int = 16000
    bitrate: int = 128


class ASRConfig(BaseModel):
    """ASR配置"""
    model_size: str = "base"
    supported_languages: list = Field(default_factory=lambda: ["en", "zh"])
    chunk_length: int = 30
    device: str = "auto"


class ScoringConfig(BaseModel):
    """评分配置"""
    accuracy_weight: float = 0.5
    fluency_weight: float = 0.3
    completeness_weight: float = 0.2


class RatingConfig(BaseModel):
    """评分等级配置"""
    excellent: float = 4.5
    good: float = 3.5
    fair: float = 2.5
    poor: float = 1.5
    fail: float = 0.0


class EvaluationConfig(BaseModel):
    """发音评估配置"""
    scoring: ScoringConfig = Field(default_factory=ScoringConfig)
    rating: RatingConfig = Field(default_factory=RatingConfig)
    phoneme_enabled: bool = True
    similarity_threshold: float = 0.7


class FluencyConfig(BaseModel):
    """流利度分析配置"""
    target_wpm: int = 150
    wpm_min: int = 100
    wpm_max: int = 200
    pause_threshold: float = 0.5
    filler_words: list = Field(default_factory=lambda: ["um", "uh", "like", "you know"])


class UsersConfig(BaseModel):
    """用户配置"""
    max_practice_records: int = 1000
    data_retention_days: int = 365


class LoggingConfig(BaseModel):
    """日志配置"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: str = "logs/app.log"


class FrontendConfig(BaseModel):
    """前端配置"""
    host: str = "0.0.0.0"
    port: int = 8501
    primary_color: str = "#FF4B4B"
    background_color: str = "#FFFFFF"
    secondary_background_color: str = "#F0F2F6"
    text_color: str = "#262730"


class Settings(BaseModel):
    """全局设置"""
    app: AppConfig = Field(default_factory=AppConfig)
    directories: DirectoriesConfig = Field(default_factory=DirectoriesConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    asr: ASRConfig = Field(default_factory=ASRConfig)
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)
    fluency: FluencyConfig = Field(default_factory=FluencyConfig)
    users: UsersConfig = Field(default_factory=UsersConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    frontend: FrontendConfig = Field(default_factory=FrontendConfig)


def load_config(config_path: Optional[str] = None) -> Settings:
    """
    加载配置文件

    Args:
        config_path: 配置文件路径，如果为None则使用默认路径

    Returns:
        Settings: 配置对象
    """
    if config_path is None:
        # 默认配置文件路径
        config_path = Path(__file__).parent.parent / "config.yaml"
    else:
        config_path = Path(config_path)

    # 如果配置文件不存在，返回默认配置
    if not config_path.exists():
        print(f"警告: 配置文件 {config_path} 不存在，使用默认配置")
        return Settings()

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)

        # 解析嵌套的配置
        settings_dict = {}

        if config_data:
            for key, value in config_data.items():
                if isinstance(value, dict):
                    # 如果值是字典，递归处理
                    settings_dict[key] = value
                else:
                    settings_dict[key] = value

        return Settings(**settings_dict)

    except Exception as e:
        print(f"错误: 加载配置文件失败: {e}，使用默认配置")
        return Settings()


# 全局配置实例
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """获取全局配置实例"""
    global _settings
    if _settings is None:
        _settings = load_config()
    return _settings


def reload_settings(config_path: Optional[str] = None) -> Settings:
    """重新加载配置"""
    global _settings
    _settings = load_config(config_path)
    return _settings
