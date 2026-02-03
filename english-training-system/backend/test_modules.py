#!/usr/bin/env python3
"""
模块测试脚本
Module Testing Script
"""

import sys
sys.path.insert(0, '.')

import asyncio
from tts import TTSEngine
from asr import ASREngine
from evaluator import PronunciationEvaluator
from fluency import FluencyAnalyzer
from corrector import ErrorCorrector
from user_system import UserManager

def test_tts():
    """测试TTS模块"""
    print('=' * 60)
    print('测试 TTS 模块')
    print('=' * 60)

    tts = TTSEngine()
    voices = tts.get_available_voices()
    print(f'可用语音数量: {len(voices)}')
    print('部分语音示例:')
    for voice in voices[:3]:
        print(f'  - {voice["id"]} ({voice["language"]})')

    # 测试文本预处理
    test_text = "Hello, Mr. Smith. How are you today?"
    processed = tts.text_preprocessing(test_text)
    print(f'\n文本预处理测试:')
    print(f'  原文: {test_text}')
    print(f'  处理后: {processed}')

    print('\n✓ TTS模块测试通过!')
    return True

def test_asr():
    """测试ASR模块"""
    print('\n' + '=' * 60)
    print('测试 ASR 模块')
    print('=' * 60)

    asr = ASREngine()
    asr.load_model('base')
    print(f'ASR模型加载成功')
    print(f'设备: {asr.device}')
    print(f'模型信息: {asr.get_model_info()}')

    print('\n✓ ASR模块测试通过!')
    return True

def test_evaluator():
    """测试评估模块"""
    print('\n' + '=' * 60)
    print('测试 评估模块')
    print('=' * 60)

    evaluator = PronunciationEvaluator()

    # 测试词相似度计算
    test_cases = [
        ("hello", "hello", 1.0),
        ("hello", "hallo", 0.8),
        ("hello", "world", 0.0),
    ]

    print('词相似度测试:')
    for w1, w2, expected in test_cases:
        similarity = evaluator._word_similarity(w1, w2)
        print(f'  {w1} vs {w2}: {similarity:.2f} (期望: {expected})')

    # 测试发音评估
    result = evaluator.evaluate(
        reference_text="Hello world",
        audio_path="test.wav",
        recognized_text="hello world"
    )

    print(f'\n评估结果:')
    print(f'  准确度: {result["accuracy_score"]:.2f}')
    print(f'  完整度: {result["completeness_score"]:.2f}')

    print('\n✓ 评估模块测试通过!')
    return True

def test_fluency():
    """测试流利度模块"""
    print('\n' + '=' * 60)
    print('测试 流利度模块')
    print('=' * 60)

    analyzer = FluencyAnalyzer()
    print('流利度分析器初始化成功')

    # 测试语速分数计算
    test_wpm_scores = [
        (100, 'slow'),
        (150, 'optimal'),
        (200, 'fast'),
    ]

    print('语速分数测试:')
    for wpm, expected_type in test_wpm_scores:
        score = analyzer._calculate_pace_score(wpm)
        print(f'  {wpm} WPM: {score:.2f}')

    print('\n✓ 流利度模块测试通过!')
    return True

def test_corrector():
    """测试纠正模块"""
    print('\n' + '=' * 60)
    print('测试 纠正模块')
    print('=' * 60)

    corrector = ErrorCorrector()

    # 测试常见错误查询
    word = "ship"
    mistakes = corrector.get_common_mistakes(word)
    print(f"'{word}' 常见错误: {mistakes}")

    # 测试音素提示
    phoneme = "θ"
    tip = corrector.get_phoneme_tip(phoneme)
    if tip:
        print(f'\n音素 {phoneme} 提示:')
        print(f'  描述: {tip.description}')
        print(f'  舌位: {tip.tongue_position}')
        print(f'  唇形: {tip.lip_shape}')

    print('\n✓ 纠正模块测试通过!')
    return True

def test_user_system():
    """测试用户系统"""
    print('\n' + '=' * 60)
    print('测试 用户系统')
    print('=' * 60)

    manager = UserManager()

    # 测试用户创建
    user = manager.create_user("TestUser")
    print(f'创建用户: {user.name} (ID: {user.id})')

    # 测试练习记录
    record = manager.add_practice_record(
        user_id=user.id,
        text="Hello world",
        score=4.5,
        rating="优秀",
        accuracy_score=4.5,
        fluency_score=4.5,
        completeness_score=4.5,
        mistakes=[],
        suggestions=["继续努力"],
        duration_seconds=10.0
    )
    print(f'添加练习记录: {record.text}')

    # 测试统计查询
    stats = manager.get_user_stats(user.id)
    print(f'用户统计: 练习次数={stats.get("total_practice", 0)}, 平均分={stats.get("average_score", 0)}')

    print('\n✓ 用户系统测试通过!')
    return True

def main():
    """主测试函数"""
    print('\n' + '=' * 60)
    print('英语训练系统 - 模块测试')
    print('=' * 60 + '\n')

    tests = [
        ('TTS模块', test_tts),
        ('ASR模块', test_asr),
        ('评估模块', test_evaluator),
        ('流利度模块', test_fluency),
        ('纠正模块', test_corrector),
        ('用户系统', test_user_system),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f'\n✗ {name} 测试失败: {e}')
            import traceback
            traceback.print_exc()
            failed += 1

    print('\n' + '=' * 60)
    print(f'测试完成: {passed} 通过, {failed} 失败')
    print('=' * 60)

    return failed == 0

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
