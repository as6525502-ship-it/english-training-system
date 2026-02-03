"""
错误纠正模块
Error Correction Module
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
import sys

sys.path.insert(0, __import__('pathlib').Path(__file__).parent.__str__())


@dataclass
class PronunciationTip:
    """发音提示"""
    phoneme: str
    description: str
    tips: List[str]
    tongue_position: str
    lip_shape: str


class ErrorCorrector:
    """错误纠正器"""

    def __init__(self):
        """初始化错误纠正器"""
        # 常见发音问题及纠正方法
        self.common_mistakes = {
            # 元音问题
            "i:": {
                "common_errors": ["ɪ", "i"],
                "description": "长元音 /iː/",
                "tips": [
                    "微笑露齿，口角向两侧拉",
                    "舌尖抵下齿",
                    "舌前部抬向硬腭",
                    "声音持续且平稳"
                ],
                "tongue_position": "舌前部抬起，舌尖抵下齿",
                "lip_shape": "微笑状，嘴唇向两侧拉伸",
            },
            "ɪ": {
                "common_errors": ["i:", "i"],
                "description": "短元音 /ɪ/",
                "tips": [
                    "口型比长元音更放松",
                    "下巴稍微放松",
                    "发音短促有力",
                    "不要拖音"
                ],
                "tongue_position": "舌前部抬起，但比/iː/更低",
                "lip_shape": "中度放松的口型",
            },
            "æ": {
                "common_errors": ["e", "ɑ:"],
                "description": "元音 /æ/",
                "tips": [
                    "嘴巴张大",
                    "下巴完全放下",
                    "舌尖抵下齿",
                    "舌前部放平"
                ],
                "tongue_position": "舌前部放平，舌尖抵下齿",
                "lip_shape": "大张，椭圆形",
            },
            "ʌ": {
                "common_errors": ["ɑ:", "ə"],
                "description": "元音 /ʌ/",
                "tips": [
                    "嘴巴半张",
                    "舌头放平",
                    "下巴稍微抬起",
                    "发音短促"
                ],
                "tongue_position": "舌中部放平",
                "lip_shape": "半张，椭圆形",
            },
            "ə": {
                "common_errors": ["ʌ", "ɑ:"],
                "description": "中央元音 /ə/",
                "tips": [
                    "舌头完全放松",
                    "嘴巴半张",
                    "声音轻柔",
                    "不要重读"
                ],
                "tongue_position": "舌头完全放松，位置居中",
                "lip_shape": "自然放松，半张",
            },
            "ɔ:": {
                "common_errors": ["ɔ", "ɒ"],
                "description": "长元音 /ɔː/",
                "tips": [
                    "嘴唇圆撮",
                    "舌头后缩",
                    "下巴抬起",
                    "声音持续"
                ],
                "tongue_position": "舌后部抬起，靠近软腭",
                "lip_shape": "圆撮突出",
            },
            "ɒ": {
                "common_errors": ["ɔ:", "ɔ"],
                "description": "短元音 /ɒ/",
                "tips": [
                    "嘴唇圆撮但不如长元音",
                    "舌头后缩",
                    "下巴放松",
                    "发音短促"
                ],
                "tongue_position": "舌后部抬起，位置比/ɔː/更低",
                "lip_shape": "圆撮，但不如/ɔː/突出",
            },
            "ʊ": {
                "common_errors": ["u:", "u"],
                "description": "短元音 /ʊ/",
                "tips": [
                    "嘴唇圆撮",
                    "舌头后缩",
                    "下巴放松",
                    "发音短促"
                ],
                "tongue_position": "舌后部抬起，位置居中",
                "lip_shape": "圆撮，但比/uː/更放松",
            },
            "u:": {
                "common_errors": ["ʊ", "u"],
                "description": "长元音 /uː/",
                "tips": [
                    "嘴唇收紧圆撮",
                    "舌头后缩",
                    "下巴抬起",
                    "声音持续"
                ],
                "tongue_position": "舌后部高抬，靠近软腭",
                "lip_shape": "收紧圆撮，略微突出",
            },
            "ɑ:": {
                "common_errors": ["æ", "ɑ"],
                "description": "长元音 /ɑː/",
                "tips": [
                    "嘴巴大张",
                    "舌头放平后缩",
                    "下巴完全放下",
                    "声音持续"
                ],
                "tongue_position": "舌后部放平后缩",
                "lip_shape": "大张，椭圆形",
            },
            # 辅音问题
            "θ": {
                "common_errors": ["s", "z", "ð"],
                "description": "清辅音 /θ/",
                "tips": [
                    "舌尖轻触上齿",
                    "气流从舌齿间通过",
                    "声带不振动",
                    "不要咬舌"
                ],
                "tongue_position": "舌尖轻触上齿边缘",
                "lip_shape": "自然张开",
            },
            "ð": {
                "common_errors": ["z", "d", "θ"],
                "description": "浊辅音 /ð/",
                "tips": [
                    "舌尖轻触上齿",
                    "气流通过时振动声带",
                    "与/θ/对比练习",
                    "注意声带振动"
                ],
                "tongue_position": "舌尖轻触上齿边缘",
                "lip_shape": "自然张开",
            },
            "ʃ": {
                "common_errors": ["s", "tʃ", "ʒ"],
                "description": "清辅音 /ʃ/",
                "tips": [
                    "舌尖抬向硬腭前部",
                    "嘴唇圆撮前突",
                    "气流摩擦通过",
                    "声带不振动"
                ],
                "tongue_position": "舌尖抬向硬腭前部",
                "lip_shape": "圆撮前突",
            },
            "ʒ": {
                "common_errors": ["ʃ", "dʒ", "z"],
                "description": "浊辅音 /ʒ/",
                "tips": [
                    "舌尖抬向硬腭前部",
                    "嘴唇圆撮前突",
                    "气流通过时振动声带",
                    "与/ʃ/对比练习"
                ],
                "tongue_position": "舌尖抬向硬腭前部",
                "lip_shape": "圆撮前突",
            },
            "tʃ": {
                "common_errors": ["ʃ", "dʒ", "tr"],
                "description": "清辅音 /tʃ/",
                "tips": [
                    "先发/t/的音",
                    "迅速转向/ʃ/",
                    "气流冲破阻碍",
                    "声带不振动"
                ],
                "tongue_position": "舌尖先抵上齿龈，再抬向硬腭",
                "lip_shape": "先扁平，最后圆撮",
            },
            "dʒ": {
                "common_errors": ["ʒ", "tʃ", "dr"],
                "description": "浊辅音 /dʒ/",
                "tips": [
                    "先发/d/的音",
                    "迅速转向/ʒ/",
                    "气流通过时振动声带",
                    "与/tʃ/对比练习"
                ],
                "tongue_position": "舌尖先抵上齿龈，再抬向硬腭",
                "lip_shape": "先扁平，最后圆撮",
            },
            "ŋ": {
                "common_errors": ["n", "ng"],
                "description": "鼻辅音 /ŋ/",
                "tips": [
                    "舌后部抬向软腭",
                    "气流从鼻腔通过",
                    "嘴唇自然张开",
                    "与/n/对比练习"
                ],
                "tongue_position": "舌后部抬起接触软腭",
                "lip_shape": "自然张开",
            },
            "r": {
                "common_errors": ["l", "w", "ɹ"],
                "description": "辅音 /r/",
                "tips": [
                    "舌尖抬向硬腭前部",
                    "嘴唇稍微圆撮",
                    "不要卷舌",
                    "气流轻微振动"
                ],
                "tongue_position": "舌尖抬向硬腭前部，不接触",
                "lip_shape": "略微圆撮",
            },
            "l": {
                "common_errors": ["r", "n", "ɫ"],
                "description": "辅音 /l/",
                "tips": [
                    "舌尖抵上齿龈",
                    "气流从舌头两侧通过",
                    "舌边音",
                    "与/r/对比练习"
                ],
                "tongue_position": "舌尖抵上齿龈",
                "lip_shape": "自然张开",
            },
        }

        # 常见单词发音错误
        self.word_mistakes = {
            "ship": {
                "correct": "ʃɪp",
                "common_error": "sheep",
                "error": "元音/ɪ/发成了/iː/",
                "tip": "短元音/ɪ/要短促有力，不要拖长",
            },
            "sheep": {
                "correct": "ʃiːp",
                "common_error": "ship",
                "error": "元音/iː/太短",
                "tip": "长元音/iː/要持续发音，声音拉长",
            },
            "sit": {
                "correct": "sɪt",
                "common_error": "seat",
                "error": "元音/ɪ/发成了/iː/",
                "tip": "注意区分/ɪ/和/iː/",
            },
            "seat": {
                "correct": "siːt",
                "common_error": "sit",
                "error": "元音/iː/太短",
                "tip": "长元音要发满拍子",
            },
            "full": {
                "correct": "fʊl",
                "common_error": "fool",
                "error": "元音/ʊ/发成了/uː/",
                "tip": "短元音/ʊ/要短促，口型放松",
            },
            "fool": {
                "correct": "fuːl",
                "common_error": "full",
                "error": "元音/uː/不够长",
                "tip": "长元音/uː/要持续发音",
            },
            "bad": {
                "correct": "bæd",
                "common_error": "bed",
                "error": "元音æ发成了e",
                "tip": "æ的口型比e大，下巴完全放下",
            },
            "bed": {
                "correct": "bed",
                "common_error": "bad",
                "error": "元音e发成了æ",
                "tip": "e的口型比æ小，下巴稍微抬起",
            },
            "think": {
                "correct": "θɪŋk",
                "common_error": "sink",
                "error": "清辅音θ发成了s",
                "tip": "θ需要舌尖轻触上齿，气流摩擦通过",
            },
            "sink": {
                "correct": "sɪŋk",
                "common_error": "think",
                "error": "辅音s发成了θ",
                "tip": "s是舌尖接近上齿龈，不是上齿",
            },
            "very": {
                "correct": "ˈveri",
                "common_error": "wery",
                "error": "辅音v发成了w",
                "tip": "v是上齿轻触下唇，w是双唇圆撮",
            },
            "three": {
                "correct": "θriː",
                "common_error": "free",
                "error": "辅音θ发成了f",
                "tip": "θ需要舌尖轻触上齿，f是上齿咬下唇",
            },
            "world": {
                "correct": "wɜːld",
                "common_error": "word",
                "error": "多发了l的音",
                "tip": "world的l不发音，是/wɜːld/",
            },
            "answer": {
                "correct": "ˈɑːnsə",
                "common_error": "anser",
                "error": "n发成了其他音",
                "tip": "answer的n在k前面发ŋ的音",
            },
            "comb": {
                "correct": "kəʊm",
                "common_error": "colb",
                "error": "b不发音",
                "tip": "comb的b不发音，是/kəʊm/",
            },
            "castle": {
                "correct": "ˈkɑːsl",
                "common_error": "casel",
                "error": "t不发音",
                "tip": "castle的t不发音，是/ˈkɑːsl/",
            },
        }

    def get_suggestions(self, mistakes: List[Dict]) -> List[str]:
        """
        获取纠正建议

        Args:
            mistakes: 错误列表

        Returns:
            建议列表
        """
        suggestions = []

        for mistake in mistakes:
            word = mistake.get("word", "")
            recognized = mistake.get("recognized", "")
            error_type = mistake.get("error_type", "")

            if error_type == "phonetic":
                # 发音相似错误
                suggestion = self._get_phonetic_suggestion(word, recognized)
            elif error_type == "spelling":
                # 拼写/发音错误
                suggestion = self._get_spelling_suggestion(word, recognized)
            else:
                # 其他错误
                suggestion = self._get_general_suggestion(word)

            suggestions.append(suggestion)

        return suggestions

    def _get_phonetic_suggestion(self, word: str, recognized: str) -> str:
        """
        获取发音相似错误的建议

        Args:
            word: 正确单词
            recognized: 识别到的词

        Returns:
            建议
        """
        word_lower = word.lower()
        rec_lower = recognized.lower() if recognized else ""

        # 检查是否是常见错误
        if word_lower in self.word_mistakes:
            mistake_info = self.word_mistakes[word_lower]
            return f"'{word}': {mistake_info['tip']}"

        # 检查是否在常见错误列表中
        for correct, info in self.word_mistakes.items():
            if rec_lower == info.get("common_error", "").lower():
                return f"'{correct}': {info['tip']}"

        # 通用建议
        return f"注意'{word}'的正确发音，建议多听原声并模仿"

    def _get_spelling_suggestion(self, word: str, recognized: str) -> str:
        """
        获取拼写错误的建议

        Args:
            word: 正确单词
            recognized: 识别到的词

        Returns:
            建议
        """
        word_lower = word.lower()

        if word_lower in self.word_mistakes:
            mistake_info = self.word_mistakes[word_lower]
            return f"'{word}' 音标: {mistake_info['correct']} - {mistake_info['tip']}"

        # 返回音标和发音提示
        return f"'{word}' 的发音需要注意，请参照音标练习"

    def _get_general_suggestion(self, word: str) -> str:
        """
        获取一般性建议

        Args:
            word: 单词

        Returns:
            建议
        """
        return f"请正确朗读: '{word}'"

    def get_phoneme_tip(self, phoneme: str) -> Optional[PronunciationTip]:
        """
        获取音素发音提示

        Args:
            phoneme: 音素符号

        Returns:
            发音提示对象
        """
        if phoneme in self.common_mistakes:
            info = self.common_mistakes[phoneme]
            return PronunciationTip(
                phoneme=phoneme,
                description=info["description"],
                tips=info["tips"],
                tongue_position=info["tongue_position"],
                lip_shape=info["lip_shape"],
            )
        return None

    def get_common_mistakes(self, word: str) -> List[Dict]:
        """
        获取单词常见错误

        Args:
            word: 单词

        Returns:
            常见错误列表
        """
        word_lower = word.lower()

        if word_lower in self.word_mistakes:
            info = self.word_mistakes[word_lower]
            return [{
                "word": word,
                "correct_pronunciation": info["correct"],
                "common_error": info["common_error"],
                "error_description": info["error"],
                "tip": info["tip"],
            }]

        return []

    def get_all_phonemes(self) -> List[str]:
        """
        获取所有支持的音素

        Returns:
            音素列表
        """
        return list(self.common_mistakes.keys())

    def generate_practice_sentence(self, word: str, context: str = "") -> str:
        """
        生成练习句子

        Args:
            word: 目标单词
            context: 上下文（可选）

        Returns:
            练习句子
        """
        if context:
            return context

        # 生成简单的练习句子
        templates = [
            f"The word '{word}' is pronounced correctly.",
            f"Practice saying '{word}' slowly and carefully.",
            f"How do you pronounce '{word}'?",
            f"I want to learn how to say '{word}'.",
            f"Can you help me with the pronunciation of '{word}'?",
        ]

        import random
        return random.choice(templates)

    def get_detailed_feedback(self, evaluation_result: Dict) -> str:
        """
        获取详细反馈

        Args:
            evaluation_result: 评估结果

        Returns:
            详细反馈文本
        """
        lines = []
        lines.append("=" * 50)
        lines.append("发音纠正反馈")
        lines.append("=" * 50)
        lines.append("")

        mistakes = evaluation_result.get("mistakes", [])

        if not mistakes:
            lines.append("太棒了！没有发现发音错误。")
            return "\n".join(lines)

        lines.append(f"发现 {len(mistakes)} 个需要改进的地方:")
        lines.append("")

        for i, mistake in enumerate(mistakes, 1):
            word = mistake.get("word", "")
            recognized = mistake.get("recognized", "")
            error_type = mistake.get("error_type", "")
            suggestion = mistake.get("suggestion", "")

            lines.append(f"{i}. 单词: {word}")
            if recognized:
                lines.append(f"   您的发音接近: {recognized}")
            lines.append(f"   错误类型: {error_type}")
            lines.append(f"   建议: {suggestion}")
            lines.append("")

            # 提供详细的音素提示
            word_lower = word.lower()
            if word_lower in self.word_mistakes:
                info = self.word_mistakes[word_lower]
                lines.append(f"   正确音标: {info['correct']}")
                lines.append("")

        lines.append("💡 练习建议:")
        lines.append("  1. 先听原声，注意每个音素的发音特点")
        lines.append("  2. 对着镜子练习，观察口型和舌位")
        lines.append("  3. 从慢速开始，逐步加快到正常语速")
        lines.append("  4. 多次重复，直到形成肌肉记忆")
        lines.append("")

        return "\n".join(lines)
