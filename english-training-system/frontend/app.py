"""
英语训练系统前端
English Training System Frontend
"""

import streamlit as st
import requests
import os
import tempfile
from pathlib import Path
from datetime import datetime
import sys

# 添加backend目录到路径
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

# 页面配置
st.set_page_config(
    page_title="英语发音训练系统",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 样式
st.markdown("""
<style>
    .main {
        background-color: #f5f5f5;
    }
    .stButton > button {
        width: 100%;
        height: 50px;
        font-size: 18px;
        border-radius: 10px;
    }
    .score-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 36px;
        font-weight: bold;
        color: #FF4B4B;
    }
    .metric-label {
        font-size: 14px;
        color: #666;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


# API配置
API_BASE_URL = "http://localhost:8000"


class APIClient:
    """API客户端"""

    @staticmethod
    def get_voices():
        """获取可用语音"""
        try:
            response = requests.get(f"{API_BASE_URL}/api/voices")
            if response.status_code == 200:
                return response.json().get("voices", [])
            return []
        except:
            return []

    @staticmethod
    def get_languages():
        """获取支持的语言"""
        try:
            response = requests.get(f"{API_BASE_URL}/api/languages")
            if response.status_code == 200:
                return response.json()
            return {"tts_languages": [], "asr_languages": []}
        except:
            return {"tts_languages": [], "asr_languages": []}

    @staticmethod
    def text_to_speech(text, language="en-US", voice=None):
        """文字转语音"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/tts",
                json={
                    "text": text,
                    "language": language,
                    "voice": voice
                }
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            st.error(f"TTS请求失败: {e}")
            return None

    @staticmethod
    def speech_to_text(audio_file, language="en"):
        """语音转文字"""
        try:
            files = {"audio": audio_file}
            data = {"language": language}
            response = requests.post(
                f"{API_BASE_URL}/api/asr",
                files=files,
                data=data
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            st.error(f"ASR请求失败: {e}")
            return None

    @staticmethod
    def evaluate_pronunciation(reference_text, audio_file):
        """发音评估"""
        try:
            files = {"audio": audio_file}
            data = {"reference_text": reference_text}
            response = requests.post(
                f"{API_BASE_URL}/api/evaluate",
                files=files,
                data=data
            )
            if response.status_code == 200:
                return response.json()
            error_detail = response.json().get("detail", "未知错误")
            st.error(f"评估失败: {error_detail}")
            return None
        except Exception as e:
            st.error(f"评估请求失败: {e}")
            return None


def main():
    """主函数"""
    st.title("🎓 英语发音训练系统")
    st.markdown("---")

    # 侧边栏
    with st.sidebar:
        st.header("设置")
        language = st.selectbox(
            "练习语言",
            ["英语", "中文"],
            index=0
        )

        st.markdown("---")
        st.header("帮助")
        st.info("""
        1. 在输入框中输入要练习的英文句子
        2. 点击"生成发音"听标准发音
        3. 点击"开始录音"朗读句子
        4. 等待系统评估您的发音
        5. 查看评分和改进建议
        """)

        st.markdown("---")
        st.header("快捷练习")
        sample_texts = [
            "Hello, how are you today?",
            "I am learning English.",
            "Practice makes perfect.",
            "The quick brown fox jumps over the lazy dog.",
        ]
        selected_text = st.selectbox("选择练习句子", sample_texts)

    # 主内容区
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("📝 练习材料")

        # 文本输入
        if 'text_input' not in st.session_state:
            st.session_state.text_input = selected_text

        text_input = st.text_area(
            "输入英文句子：",
            value=st.session_state.text_input,
            height=100,
            help="输入您想要练习的英文句子"
        )

        # 更新快捷选择
        if text_input != st.session_state.text_input:
            st.session_state.text_input = text_input

        # 按钮
        button_col1, button_col2 = st.columns(2)

        with button_col1:
            tts_button = st.button("🔊 生成发音", type="secondary")

        with button_col2:
            st.markdown("")  # 间距
            if st.button("🎤 开始录音", type="primary"):
                st.session_state.recording = True

        # 录音状态
        if 'recording' not in st.session_state:
            st.session_state.recording = False

        if st.session_state.recording:
            st.markdown("""
            <div class="recording-indicator">
                🔴 录音中... 请朗读上面的句子
            </div>
            <style>
                .recording-indicator {
                    background-color: #ff4444;
                    color: white;
                    padding: 15px;
                    border-radius: 10px;
                    text-align: center;
                    font-size: 18px;
                    animation: pulse 1.5s infinite;
                }
                @keyframes pulse {
                    0% { opacity: 1; }
                    50% { opacity: 0.7; }
                    100% { opacity: 1; }
                }
            </style>
            """, unsafe_allow_html=True)

            # 录音完成按钮
            if st.button("⏹️ 停止录音并评估"):
                st.session_state.recording = False
                st.session_state.recording_complete = True

        # 显示音频播放
        if 'audio_url' in st.session_state and st.session_state.audio_url:
            st.markdown("### 🔊 标准发音")
            st.audio(st.session_state.audio_url)

    with col2:
        st.subheader("📊 评估结果")

        if 'recording_complete' in st.session_state and st.session_state.recording_complete:
            st.session_state.recording_complete = False

            # 显示录音文件选择（实际使用中应该是麦克风直接录制）
            uploaded_file = st.file_uploader(
                "上传录音文件",
                type=['wav', 'mp3', 'm4a', 'ogg'],
                help="上传您朗读的录音文件"
            )

            if uploaded_file is not None:
                with st.spinner("正在评估发音..."):
                    # 评估
                    result = APIClient.evaluate_pronunciation(text_input, uploaded_file)

                    if result:
                        st.session_state.last_result = result
                        st.session_state.show_result = True

        # 显示评估结果
        if 'show_result' in st.session_state and st.session_state.show_result:
            result = st.session_state.last_result

            st.markdown("---")
            st.markdown("### 🎯 发音评分")

            # 总体评分
            overall_score = result.get("overall_score", 0)
            rating = result.get("overall_rating", "")

            # 评分卡片
            score_col1, score_col2, score_col3, score_col4 = st.columns(4)

            with score_col1:
                st.markdown(f"""
                <div class="score-card">
                    <div class="metric-value">{overall_score:.1f}</div>
                    <div class="metric-label">总体评分</div>
                </div>
                """, unsafe_allow_html=True)

            with score_col2:
                st.markdown(f"""
                <div class="score-card">
                    <div class="metric-value">{result.get('accuracy_score', 0):.1f}</div>
                    <div class="metric-label">准确度</div>
                </div>
                """, unsafe_allow_html=True)

            with score_col3:
                st.markdown(f"""
                <div class="score-card">
                    <div class="metric-value">{result.get('fluency_score', 0):.1f}</div>
                    <div class="metric-label">流利度</div>
                </div>
                """, unsafe_allow_html=True)

            with score_col4:
                st.markdown(f"""
                <div class="score-card">
                    <div class="metric-value">{result.get('completeness_score', 0):.1f}</div>
                    <div class="metric-label">完整度</div>
                </div>
                """, unsafe_allow_html=True)

            # 等级显示
            st.markdown(f"""
            <div style="text-align: center; margin: 20px 0;">
                <span style="font-size: 24px; font-weight: bold; color: {get_rating_color(rating)};">
                    等级: {rating}
                </span>
            </div>
            """, unsafe_allow_html=True)

            # 词级别详情
            words = result.get("words", [])
            if words:
                st.markdown("### 📝 词级别评估")
                words_data = []
                for word in words:
                    words_data.append({
                        "参考词": word.get("reference", ""),
                        "您的发音": word.get("recognized", ""),
                        "相似度": f"{word.get('similarity', 0):.0%}",
                        "状态": "✅ 正确" if word.get("correct", False) else "❌ 需要改进"
                    })

                st.table(words_data)

            # 改进建议
            suggestions = result.get("suggestions", [])
            if suggestions:
                st.markdown("### 💡 改进建议")
                for suggestion in suggestions:
                    st.markdown(f"- {suggestion}")

            # 按钮
            if st.button("🔄 重新练习", type="secondary"):
                st.session_state.show_result = False
                if 'last_result' in st.session_state:
                    del st.session_state.last_result
                st.rerun()

    # 处理TTS请求
    if tts_button and text_input:
        with st.spinner("正在生成发音..."):
            lang_code = "en-US" if language == "英语" else "zh-CN"
            result = APIClient.text_to_speech(text_input, lang_code)

            if result and "audio_url" in result:
                audio_url = f"{API_BASE_URL}{result['audio_url']}"
                st.session_state.audio_url = audio_url
                st.rerun()


def get_rating_color(rating: str) -> str:
    """获取等级颜色"""
    colors = {
        "优秀": "#28a745",
        "良好": "#17a2b8",
        "一般": "#ffc107",
        "较差": "#fd7e14",
        "不合格": "#dc3545",
    }
    return colors.get(rating, "#6c757d")


if __name__ == "__main__":
    main()
