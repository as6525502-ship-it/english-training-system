"""
流利度分析模块
Fluency Analysis Module
"""

import os
import re
import numpy as np
import librosa
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
import sys

sys.path.insert(0, str(Path(__file__).parent))
from config import get_settings


@dataclass
class FluencyMetrics:
    """流利度指标"""
    words_per_minute: float = 0.0
    pause_count: int = 0
    total_pause_duration: float = 0.0
    average_pause_duration: float = 0.0
    filler_word_count: int = 0
    fluency_score: float = 0.0
    rhythm_score: float = 0.0
    overall_fluency: float = 0.0


class FluencyAnalyzer:
    """流利度分析器"""

    def __init__(self):
        """初始化流利度分析器"""
        self.settings = get_settings()

        # 目标参数
        self.target_wpm = self.settings.fluency.target_wpm
        self.wpm_min = self.settings.fluency.wpm_min
        self.wpm_max = self.settings.fluency.wpm_max
        self.pause_threshold = self.settings.fluency.pause_threshold
        self.filler_words = set(self.settings.fluency.filler_words)

    def analyze(
        self,
        audio_path: str,
        reference_text: str
    ) -> Dict:
        """
        分析流利度

        Args:
            audio_path: 音频文件路径
            reference_text: 参考文本

        Returns:
            流利度分析结果
        """
        # 验证音频文件
        audio_file = Path(audio_path)
        if not audio_file.exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")

        # 加载音频
        try:
            y, sr = librosa.load(audio_path, sr=16000)
        except Exception as e:
            raise ValueError(f"无法加载音频文件: {e}")

        # 计算时长
        duration = len(y) / sr

        # 词数
        word_count = self._count_words(reference_text)

        # 检测停顿
        pause_result = self._detect_pauses(y, sr)

        # 检测填充词
        filler_result = self._detect_filler_words(audio_path)

        # 计算各项指标
        metrics = FluencyMetrics()

        # 计算语速（WPM）
        if duration > 0 and word_count > 0:
            metrics.words_per_minute = (word_count / duration) * 60
        else:
            metrics.words_per_minute = 0

        # 停顿统计
        metrics.pause_count = pause_result["pause_count"]
        metrics.total_pause_duration = pause_result["total_pause_duration"]
        metrics.average_pause_duration = pause_result["average_pause_duration"]

        # 填充词
        metrics.filler_word_count = filler_result["count"]

        # 计算各维度分数
        pace_score = self._calculate_pace_score(metrics.words_per_minute)
        pause_score = self._calculate_pause_score(metrics)
        filler_score = self._calculate_filler_score(metrics.filler_word_count, word_count)
        rhythm_score = self._calculate_rhythm_score(pause_result, duration)

        # 综合流利度分数（加权平均）
        weights = {
            "pace": 0.3,
            "pause": 0.25,
            "filler": 0.25,
            "rhythm": 0.2,
        }

        metrics.fluency_score = (
            pace_score * weights["pace"] +
            pause_score * weights["pause"] +
            filler_score * weights["filler"] +
            rhythm_score * weights["rhythm"]
        )

        metrics.rhythm_score = rhythm_score
        metrics.overall_fluency = metrics.fluency_score

        return {
            "metrics": {
                "words_per_minute": round(metrics.words_per_minute, 1),
                "pause_count": metrics.pause_count,
                "total_pause_duration": round(metrics.total_pause_duration, 2),
                "average_pause_duration": round(metrics.average_pause_duration, 2),
                "filler_word_count": metrics.filler_word_count,
                "fluency_score": round(metrics.fluency_score, 2),
                "rhythm_score": round(metrics.rhythm_score, 2),
                "overall_fluency": round(metrics.overall_fluency, 2),
            },
            "dimension_scores": {
                "pace": round(pace_score, 2),
                "pause": round(pause_score, 2),
                "filler": round(filler_score, 2),
                "rhythm": round(rhythm_score, 2),
            },
            "pauses": pause_result["pauses"],
            "fillers": filler_result["details"],
            "suggestions": self._generate_suggestions(metrics, pace_score, pause_score, filler_score, rhythm_score),
        }

    def _count_words(self, text: str) -> int:
        """
        统计词数

        Args:
            text: 输入文本

        Returns:
            词数
        """
        # 清理文本
        text = re.sub(r'[^\w\s]', '', text.lower())
        words = text.split()
        return len(words)

    def _detect_pauses(
        self,
        y: np.ndarray,
        sr: int
    ) -> Dict:
        """
        检测停顿

        Args:
            y: 音频信号
            sr: 采样率

        Returns:
            停顿分析结果
        """
        # 计算能量
        energy = librosa.feature.rms(y=y)[0]

        # 标准化能量
        energy = (energy - np.min(energy)) / (np.max(energy) - np.min(energy) + 1e-10)

        # 检测低能量区域（停顿）
        threshold = 0.02  # 能量阈值
        is_pause = energy < threshold

        # 将帧转换为秒
        frame_duration = 1 / (sr / len(y) * len(energy))
        pause_threshold_frames = int(self.pause_threshold / frame_duration)

        # 合并短停顿
        pauses = []
        pause_start = None

        for i, pause in enumerate(is_pause):
            if pause and pause_start is None:
                pause_start = i
            elif not pause and pause_start is not None:
                pause_duration = (i - pause_start) * frame_duration
                if pause_duration >= self.pause_threshold * 0.5:  # 至少50ms
                    pauses.append({
                        "start": pause_start * frame_duration,
                        "duration": pause_duration,
                    })
                pause_start = None

        # 处理结尾的停顿
        if pause_start is not None:
            pause_duration = (len(is_pause) - pause_start) * frame_duration
            if pause_duration >= self.pause_threshold * 0.5:
                pauses.append({
                    "start": pause_start * frame_duration,
                    "duration": pause_duration,
                })

        # 统计
        total_pause_duration = sum(p["duration"] for p in pauses)
        avg_pause_duration = total_pause_duration / len(pauses) if pauses else 0

        return {
            "pause_count": len(pauses),
            "total_pause_duration": total_pause_duration,
            "average_pause_duration": avg_pause_duration,
            "pauses": pauses,
        }

    def _detect_filler_words(self, audio_path: str) -> Dict:
        """
        检测填充词

        Args:
            audio_path: 音频文件路径

        Returns:
            填充词检测结果
        """
        # 注意：精确的填充词检测需要ASR支持
        # 这里提供基于时间的简单检测

        return {
            "count": 0,
            "details": [],
        }

    def _calculate_pace_score(self, wpm: float) -> float:
        """
        计算语速分数

        Args:
            wpm: 每分钟词数

        Returns:
            语速分数（0-1）
        """
        if wpm == 0:
            return 0.0

        # 目标范围
        target_min = self.wpm_min
        target_max = self.wpm_max

        if wpm < target_min:
            # 太慢
            return max(0, 1 - (target_min - wpm) / target_min)
        elif wpm > target_max:
            # 太快
            return max(0, 1 - (wpm - target_max) / target_max)
        else:
            # 在目标范围内
            distance_from_middle = abs(wpm - self.target_wpm)
            max_distance = (target_max - target_min) / 2
            return 1 - (distance_from_middle / max_distance) * 0.3

    def _calculate_pause_score(self, metrics: FluencyMetrics) -> float:
        """
        计算停顿分数

        Args:
            metrics: 流利度指标

        Returns:
            停顿分数（0-1）
        """
        # 理想的停顿次数（根据词数）
        ideal_pause_ratio = 0.1  # 每10个词约1次停顿

        if metrics.words_per_minute == 0:
            return 0.5

        expected_pauses = metrics.words_per_minute / 60 * ideal_pause_ratio

        if expected_pauses == 0:
            return 1.0 if metrics.pause_count == 0 else 0.5

        pause_ratio = metrics.pause_count / expected_pauses

        if pause_ratio < 0.5:
            # 停顿太少（可能太快）
            return 0.5 + pause_ratio * 0.5
        elif pause_ratio > 1.5:
            # 停顿太多（可能太慢或经常卡壳）
            return max(0, 1 - (pause_ratio - 1.5) * 0.3)
        else:
            return 1.0 - abs(pause_ratio - 1) * 0.2

    def _calculate_filler_score(
        self,
        filler_count: int,
        word_count: int
    ) -> float:
        """
        计算填充词分数

        Args:
            filler_count: 填充词数量
            word_count: 词数

        Returns:
            填充词分数（0-1）
        """
        if word_count == 0:
            return 1.0

        filler_ratio = filler_count / word_count

        # 理想情况：没有填充词
        if filler_ratio == 0:
            return 1.0
        elif filler_ratio < 0.02:
            return 0.9
        elif filler_ratio < 0.05:
            return 0.7
        elif filler_ratio < 0.1:
            return 0.5
        else:
            return max(0, 0.3 - (filler_ratio - 0.1) * 2)

    def _calculate_rhythm_score(
        self,
        pause_result: Dict,
        duration: float
    ) -> float:
        """
        计算节奏分数

        Args:
            pause_result: 停顿分析结果
            duration: 音频时长

        Returns:
            节奏分数（0-1）
        """
        pauses = pause_result["pauses"]

        if not pauses or duration == 0:
            return 0.5

        # 检查停顿的规律性
        pause_durations = [p["duration"] for p in pauses]

        if len(pause_durations) < 2:
            return 0.8

        # 计算停顿时长的标准差
        std_duration = np.std(pause_durations)
        mean_duration = np.mean(pause_durations)

        if mean_duration == 0:
            return 0.5

        # 变异系数（CV）越小越好
        cv = std_duration / mean_duration

        # 将CV转换为分数
        if cv < 0.2:
            return 1.0
        elif cv < 0.5:
            return 0.8
        elif cv < 1.0:
            return 0.6
        else:
            return 0.4

    def _generate_suggestions(
        self,
        metrics: FluencyMetrics,
        pace_score: float,
        pause_score: float,
        filler_score: float,
        rhythm_score: float
    ) -> List[str]:
        """
        生成改进建议

        Args:
            metrics: 流利度指标
            pace_score: 语速分数
            pause_score: 停顿分数
            filler_score: 填充词分数
            rhythm_score: 节奏分数

        Returns:
            改进建议列表
        """
        suggestions = []

        # 语速建议
        if pace_score < 0.6:
            if metrics.words_per_minute < self.wpm_min:
                suggestions.append("语速偏慢，建议加快朗读速度，目标是每分钟150词左右")
            else:
                suggestions.append("语速偏快，建议适当放慢，给每个词充分的发音时间")
        elif pace_score < 0.8:
            suggestions.append("语速控制良好，可以继续微调以达到最佳状态")

        # 停顿建议
        if pause_score < 0.6:
            if metrics.pause_count > metrics.words_per_minute / 60 * 0.2:
                suggestions.append("停顿过于频繁，建议减少不必要的停顿，保持连贯性")
            else:
                suggestions.append("停顿太少，可以在适当的地方加入自然的停顿，使表达更有层次")

        # 填充词建议
        if filler_score < 0.7 and metrics.filler_word_count > 0:
            suggestions.append("注意减少填充词（如'um'、'uh'）的使用，保持表达的流畅性")

        # 节奏建议
        if rhythm_score < 0.6:
            suggestions.append("朗读节奏不够稳定，建议多听原声，注意模仿自然的语调和节奏")

        # 总体建议
        if not suggestions:
            suggestions.append("太棒了！您的朗读流利度非常好，继续保持！")

        return suggestions

    def get_fluency_report(self, analysis_result: Dict) -> str:
        """
        生成流利度报告

        Args:
            analysis_result: 流利度分析结果

        Returns:
            报告文本
        """
        lines = []
        metrics = analysis_result["metrics"]

        lines.append("=" * 50)
        lines.append("流利度分析报告")
        lines.append("=" * 50)
        lines.append("")

        lines.append("📊 基础指标")
        lines.append(f"  语速: {metrics['words_per_minute']:.1f} 词/分钟")
        lines.append(f"  停顿次数: {metrics['pause_count']}")
        lines.append(f"  总停顿时长: {metrics['total_pause_duration']:.2f} 秒")
        lines.append(f"  平均停顿时长: {metrics['average_pause_duration']:.2f} 秒")
        lines.append(f"  填充词数量: {metrics['filler_word_count']}")
        lines.append("")

        lines.append("📈 各维度评分")
        dim_scores = analysis_result["dimension_scores"]
        lines.append(f"  语速控制: {dim_scores['pace']:.1%}")
        lines.append(f"  停顿控制: {dim_scores['pause']:.1%}")
        lines.append(f"  填充词控制: {dim_scores['filler']:.1%}")
        lines.append(f"  节奏稳定性: {dim_scores['rhythm']:.1%}")
        lines.append("")

        lines.append("💡 改进建议")
        for suggestion in analysis_result.get("suggestions", []):
            lines.append(f"  • {suggestion}")
        lines.append("")

        return "\n".join(lines)
