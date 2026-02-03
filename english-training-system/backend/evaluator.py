"""
发音评估引擎
Pronunciation Evaluation Engine
"""

import os
import re
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List, Tuple
import sys

sys.path.insert(0, str(Path(__file__).parent))
from config import get_settings


class PronunciationEvaluator:
    """发音评估引擎"""

    def __init__(self):
        """初始化评估引擎"""
        self.settings = get_settings()

        # 音素相似度阈值
        self.similarity_threshold = self.settings.evaluation.similarity_threshold

        # 英文音素映射（简化版）
        self.phoneme_map = {
            # 元音
            'i:': ['ee', 'ea', 'e', 'i'],
            'ɪ': ['i', 'y'],
            'i': ['i', 'y'],
            'e': ['e', 'a'],
            'æ': ['a'],
            'ɒ': ['o', 'a'],
            'ɔ:': ['aw', 'or', 'al'],
            'ɔ': ['o', 'aw'],
            'ʊ': ['oo', 'u'],
            'u:': ['oo', 'u', 'ew'],
            'u': ['oo', 'u'],
            'ʌ': ['u', 'o'],
            'ə': ['a', 'e', 'er'],
            'ɑ:': ['ar', 'a'],
            'ɑ': ['a', 'o'],
            # 辅音
            'p': ['p', 'b'],
            'b': ['b', 'p'],
            't': ['t', 'd'],
            'd': ['d', 't'],
            'k': ['k', 'c', 'qu'],
            'g': ['g'],
            'f': ['f', 'ph'],
            'v': ['v'],
            'θ': ['th'],
            'ð': ['th'],
            's': ['s', 'c'],
            'z': ['z', 's'],
            'ʃ': ['sh', 'ch'],
            'ʒ': ['s', 'g'],
            'h': ['h'],
            'tʃ': ['ch', 't'],
            'dʒ': ['j', 'g'],
            'm': ['m'],
            'n': ['n', 'kn'],
            'ŋ': ['ng', 'n'],
            'l': ['l', 'll'],
            'r': ['r', 'wr'],
            'j': ['y', 'i'],
            'w': ['w', 'wh'],
        }

    def evaluate(
        self,
        reference_text: str,
        audio_path: str,
        recognized_text: str
    ) -> Dict:
        """
        评估发音

        Args:
            reference_text: 参考文本（期望读出的内容）
            audio_path: 用户音频文件路径
            recognized_text: ASR识别出的文本

        Returns:
            评估结果
        """
        # 预处理文本
        ref_words = self._preprocess_text(reference_text)
        rec_words = self._preprocess_text(recognized_text)

        # 词级别对比
        word_results = self._compare_words(ref_words, rec_words)

        # 计算准确度分数
        accuracy_score = self._calculate_accuracy_score(word_results)

        # 计算完整度分数
        completeness_score = self._calculate_completeness_score(ref_words, rec_words)

        # 识别错误
        mistakes = self._identify_mistakes(word_results, ref_words, rec_words)

        return {
            "accuracy_score": accuracy_score,
            "completeness_score": completeness_score,
            "word_count": len(ref_words),
            "correct_count": sum(1 for w in word_results if w.get("correct", False)),
            "mistake_count": len(mistakes),
            "words": word_results,
            "mistakes": mistakes,
            "reference_text": reference_text,
            "recognized_text": recognized_text,
        }

    def _preprocess_text(self, text: str) -> List[str]:
        """
        预处理文本

        Args:
            text: 原始文本

        Returns:
            处理后的词列表
        """
        # 转小写
        text = text.lower()

        # 移除标点符号
        text = re.sub(r'[^\w\s]', '', text)

        # 分词
        words = text.split()

        # 移除空字符串
        words = [w for w in words if w.strip()]

        return words

    def _compare_words(
        self,
        ref_words: List[str],
        rec_words: List[str]
    ) -> List[Dict]:
        """
        词级别对比

        Args:
            ref_words: 参考词列表
            rec_words: 识别词列表

        Returns:
            每个词的对比结果
        """
        results = []

        # 使用动态时间规整（DTW）进行词对齐
        aligned_pairs = self._align_words_dtw(ref_words, rec_words)

        for ref_word, rec_word in aligned_pairs:
            result = {
                "reference": ref_word,
                "recognized": rec_word,
                "correct": False,
                "similarity": 0.0,
                "error_type": None,
            }

            if ref_word is None or rec_word is None:
                # 缺失的词
                result["error_type"] = "missing" if rec_word is None else "extra"
                result["similarity"] = 0.0
            else:
                # 计算相似度
                similarity = self._word_similarity(ref_word, rec_word)
                result["similarity"] = similarity
                result["correct"] = similarity >= 0.7

                if not result["correct"]:
                    result["error_type"] = self._classify_error(ref_word, rec_word)

            results.append(result)

        return results

    def _align_words_dtw(
        self,
        ref_words: List[str],
        rec_words: List[str]
    ) -> List[Tuple[Optional[str], Optional[str]]]:
        """
        使用DTW进行词对齐

        Args:
            ref_words: 参考词列表
            rec_words: 识别词列表

        Returns:
            对齐的词对列表
        """
        if not ref_words:
            return [(None, w) for w in rec_words]

        if not rec_words:
            return [(w, None) for w in ref_words]

        # 构建相似度矩阵
        n, m = len(ref_words), len(rec_words)
        dtw_matrix = np.full((n + 1, m + 1), np.inf)
        dtw_matrix[0, 0] = 0

        # 填充DTW矩阵
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cost = 1 - self._word_similarity(ref_words[i - 1], rec_words[j - 1])
                dtw_matrix[i, j] = cost + min(
                    dtw_matrix[i - 1, j],      # 插入
                    dtw_matrix[i, j - 1],      # 删除
                    dtw_matrix[i - 1, j - 1]   # 匹配
                )

        # 回溯找到对齐路径
        aligned_pairs = []
        i, j = n, m

        while i > 0 or j > 0:
            if i > 0 and j > 0:
                cost = 1 - self._word_similarity(ref_words[i - 1], rec_words[j - 1])
                prev = min(
                    dtw_matrix[i - 1, j],
                    dtw_matrix[i, j - 1],
                    dtw_matrix[i - 1, j - 1]
                )

                if prev == dtw_matrix[i - 1, j - 1] and cost < 0.5:
                    aligned_pairs.append((ref_words[i - 1], rec_words[j - 1]))
                    i -= 1
                    j -= 1
                elif prev == dtw_matrix[i - 1, j]:
                    aligned_pairs.append((ref_words[i - 1], None))
                    i -= 1
                else:
                    aligned_pairs.append((None, rec_words[j - 1]))
                    j -= 1
            elif i > 0:
                aligned_pairs.append((ref_words[i - 1], None))
                i -= 1
            else:
                aligned_pairs.append((None, rec_words[j - 1]))
                j -= 1

        aligned_pairs.reverse()
        return aligned_pairs

    def _word_similarity(self, word1: str, word2: str) -> float:
        """
        计算两个词的相似度

        Args:
            word1: 第一个词
            word2: 第二个词

        Returns:
            相似度分数（0-1）
        """
        if not word1 or not word2:
            return 0.0

        if word1 == word2:
            return 1.0

        # 使用编辑距离计算相似度
        distance = self._levenshtein_distance(word1.lower(), word2.lower())
        max_length = max(len(word1), len(word2))

        similarity = 1 - (distance / max_length)
        return max(0.0, similarity)

    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """
        计算编辑距离

        Args:
            s1: 第一个字符串
            s2: 第二个字符串

        Returns:
            编辑距离
        """
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)

        for i, c1 in enumerate(s1):
            current_row = [i + 1]

            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)

                current_row.append(min(insertions, deletions, substitutions))

            previous_row = current_row

        return previous_row[-1]

    def _classify_error(self, ref_word: str, rec_word: str) -> str:
        """
        分类错误类型

        Args:
            ref_word: 参考词
            rec_word: 识别词

        Returns:
            错误类型
        """
        ref_lower = ref_word.lower()
        rec_lower = rec_word.lower()

        # 检查是否是发音相似的词
        if self._is_phonetic_mistake(ref_lower, rec_lower):
            return "phonetic"

        # 检查是否是拼写错误
        similarity = self._word_similarity(ref_lower, rec_lower)
        if similarity > 0.5:
            return "spelling"

        # 检查是否是完全不同的词
        return "different"

    def _is_phonetic_mistake(self, ref: str, rec: str) -> bool:
        """
        检查是否是发音相似的错误

        Args:
            ref: 参考词
            rec: 识别词

        Returns:
            是否是发音相似的错误
        """
        # 检查常见发音相似对
        similar_pairs = [
            ('ship', 'sheep'),
            ('sit', 'seat'),
            ('bit', 'beat'),
            ('full', 'fool'),
            ('pull', 'pool'),
            ('bad', 'bed'),
            ('sad', 'sed'),
            ('cat', 'cut'),
            ('hat', 'hut'),
            ('man', 'men'),
            ('pan', 'pen'),
            ('bag', 'beg'),
            ('work', 'walk'),
            ('bird', 'bed'),
            ('her', 'hair'),
            ('here', 'hair'),
            ('there', 'their'),
            ('their', 'there'),
            ('to', 'two'),
            ('too', 'two'),
            ('your', "you're"),
            ('yours', "you're"),
        ]

        return (ref, rec) in similar_pairs or (rec, ref) in similar_pairs

    def _calculate_accuracy_score(
        self,
        word_results: List[Dict]
    ) -> float:
        """
        计算准确度分数

        Args:
            word_results: 词级别对比结果

        Returns:
            准确度分数（0-1）
        """
        if not word_results:
            return 0.0

        # 只考虑非缺失的词
        valid_words = [w for w in word_results if w["reference"] is not None]
        if not valid_words:
            return 0.0

        # 计算平均相似度
        total_similarity = sum(w["similarity"] for w in valid_words)
        accuracy = total_similarity / len(valid_words)

        return accuracy

    def _calculate_completeness_score(
        self,
        ref_words: List[str],
        rec_words: List[str]
    ) -> float:
        """
        计算完整度分数

        Args:
            ref_words: 参考词列表
            rec_words: 识别词列表

        Returns:
            完整度分数（0-1）
        """
        if not ref_words:
            return 1.0

        # 计算参考词在识别结果中的覆盖率
        ref_set = set(ref_words)
        rec_set = set(rec_words)

        # 简单的交集计算
        overlap = len(ref_set & rec_set)
        completeness = overlap / len(ref_set)

        # 根据识别词数量调整（防止漏词和多词）
        if len(rec_words) < len(ref_words) * 0.5:
            completeness *= 0.5

        return min(1.0, completeness)

    def _identify_mistakes(
        self,
        word_results: List[Dict],
        ref_words: List[str],
        rec_words: List[str]
    ) -> List[Dict]:
        """
        识别错误

        Args:
            word_results: 词级别对比结果
            ref_words: 参考词列表
            rec_words: 识别词列表

        Returns:
            错误列表
        """
        mistakes = []

        for result in word_results:
            if not result.get("correct", True):
                mistake = {
                    "word": result["reference"],
                    "recognized": result["recognized"],
                    "error_type": result["error_type"],
                    "similarity": result["similarity"],
                    "suggestion": self._get_correction_suggestion(result),
                }
                mistakes.append(mistake)

        return mistakes

    def _get_correction_suggestion(self, word_result: Dict) -> str:
        """
        获取纠正建议

        Args:
            word_result: 词级别对比结果

        Returns:
            纠正建议
        """
        ref = word_result.get("reference", "")
        rec = word_result.get("recognized", "")
        error_type = word_result.get("error_type", "")

        if error_type == "phonetic":
            return f"注意区分 '{ref}' 和 '{rec}' 的发音差异"
        elif error_type == "spelling":
            return f"正确发音: /{self._get_phonetic_pronunciation(ref)}/"
        else:
            return f"请正确朗读: {ref}"

    def _get_phonetic_pronunciation(self, word: str) -> str:
        """
        获取单词的音标（简化版）

        Args:
            word: 单词

        Returns:
            音标字符串
        """
        # 这里可以接入更完善的音标查询API
        # 简化版返回原词
        return word

    def get_detailed_report(self, evaluation_result: Dict) -> str:
        """
        生成详细的评估报告

        Args:
            evaluation_result: 评估结果

        Returns:
            报告文本
        """
        lines = []

        lines.append("=" * 50)
        lines.append("发音评估报告")
        lines.append("=" * 50)
        lines.append("")

        # 总体评分
        lines.append(f"总体评分: {evaluation_result.get('overall_score', 0):.1f}/5.0")
        lines.append(f"准确度: {evaluation_result.get('accuracy_score', 0):.1%}")
        lines.append(f"流利度: {evaluation_result.get('fluency_score', 0):.1%}")
        lines.append(f"完整度: {evaluation_result.get('completeness_score', 0):.1%}")
        lines.append("")

        # 错误列表
        mistakes = evaluation_result.get("mistakes", [])
        if mistakes:
            lines.append("需要改进的地方:")
            for i, mistake in enumerate(mistakes, 1):
                lines.append(f"  {i}. {mistake['word']} - {mistake['suggestion']}")
            lines.append("")
        else:
            lines.append("太棒了！没有发现明显错误。")

        # 参考文本
        lines.append("")
        lines.append(f"参考文本: {evaluation_result.get('reference_text', '')}")
        lines.append(f"识别文本: {evaluation_result.get('recognized_text', '')}")

        return "\n".join(lines)
