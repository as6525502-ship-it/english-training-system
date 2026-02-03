#!/bin/bash

# 英语训练系统启动脚本
# English Training System Startup Script

echo "=========================================="
echo "  🎓 英语发音训练系统"
echo "=========================================="
echo ""

# 检查Python版本
echo "📌 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3，请先安装Python 3.8+"
    echo "   下载地址: https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Python版本: $PYTHON_VERSION"

# 检查依赖
echo ""
echo "📌 检查依赖包..."
REQUIRED_PACKAGES=("fastapi" "uvicorn" "streamlit" "edge-tts" "librosa" "torch" "whisper")
MISSING_PACKAGES=""

for package in "${REQUIRED_PACKAGES[@]}"; do
    if python3 -c "import $package" 2>/dev/null; then
        echo "  ✅ $package"
    else
        echo "  ❌ $package (缺失)"
        MISSING_PACKAGES="$MISSING_PACKAGES $package"
    fi
done

if [ -n "$MISSING_PACKAGES" ]; then
    echo ""
    echo "📦 正在安装缺失的依赖包..."
    pip3 install$MISSING_PACKAGES 2>&1 | tail -5
fi

# 创建必要目录
echo ""
echo "📌 创建目录..."
mkdir -p audio uploads data logs
echo "✅ 目录创建完成"

# 启动后端服务
echo ""
echo "🚀 启动后端服务 (端口8000)..."
cd backend
nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "✅ 后端服务已启动 (PID: $BACKEND_PID)"

cd ..

# 等待后端启动
sleep 3

# 启动前端服务
echo ""
echo "🚀 启动前端服务 (端口8501)..."
nohup streamlit run frontend/app.py --server.port 8501 --server.address 0.0.0.0 > logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✅ 前端服务已启动 (PID: $FRONTEND_PID)"

# 等待前端启动
sleep 5

# 验证服务
echo ""
echo "🔍 验证服务状态..."
BACKEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/ 2>/dev/null)
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8501/ 2>/dev/null)

if [ "$BACKEND_STATUS" = "200" ]; then
    echo "  ✅ 后端API: http://localhost:8000 (运行中)"
else
    echo "  ❌ 后端API: 未响应"
fi

if [ "$FRONTEND_STATUS" = "200" ]; then
    echo "  ✅ 前端界面: http://localhost:8501 (运行中)"
else
    echo "  ❌ 前端界面: 未响应"
fi

echo ""
echo "=========================================="
echo "  🎉 启动完成！"
echo "=========================================="
echo ""
echo "📖 使用说明:"
echo "  1. 打开浏览器访问: http://localhost:8501"
echo "  2. 在输入框中输入英文句子"
echo "  3. 点击'生成发音'听标准读音"
echo "  4. 点击'开始录音'朗读句子"
echo "  5. 查看发音评分和改进建议"
echo ""
echo "📝 日志文件:"
echo "  - 后端日志: logs/backend.log"
echo "  - 前端日志: logs/frontend.log"
echo ""
echo "🛑 停止服务:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "=========================================="

# 自动打开浏览器（如果可用）
if command -v xdg-open &> /dev/null; then
    echo "🌐 正在打开浏览器..."
    xdg-open http://localhost:8501
elif command -v open &> /dev/null; then
    echo "🌐 正在打开浏览器..."
    open http://localhost:8501
fi
