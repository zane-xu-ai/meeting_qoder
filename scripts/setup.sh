#!/bin/bash
# 项目初始化脚本

set -e  # 遇到错误立即退出

echo "======================================"
echo "Meeting Qoder - 项目初始化"
echo "======================================"
echo ""

# 检查Python版本
echo "1. 检查Python版本..."
if ! command -v python &> /dev/null; then
    echo "❌ 未找到Python，请先安装Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python --version | awk '{print $2}')
echo "✅ Python版本: $PYTHON_VERSION"
echo ""

# 检查conda
echo "2. 检查Conda环境..."
if ! command -v conda &> /dev/null; then
    echo "⚠️  未找到Conda，将使用当前Python环境"
else
    echo "✅ Conda已安装"

    # 创建虚拟环境
    read -p "是否创建新的conda环境? (y/n): " CREATE_ENV
    if [ "$CREATE_ENV" = "y" ]; then
        read -p "请输入环境名称 (默认: meeting_qoder): " ENV_NAME
        ENV_NAME=${ENV_NAME:-meeting_qoder}

        echo "创建conda环境: $ENV_NAME"
        conda create -n $ENV_NAME python=3.10 -y
        conda activate $ENV_NAME
        echo "✅ 环境创建成功: $ENV_NAME"
    fi
fi
echo ""

# 安装依赖
echo "3. 安装Python依赖..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ 依赖安装完成"
else
    echo "❌ 未找到requirements.txt"
    exit 1
fi
echo ""

# 检查FFmpeg
echo "4. 检查FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg未安装"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "在macOS上运行: brew install ffmpeg"
        read -p "是否现在安装? (y/n): " INSTALL_FFMPEG
        if [ "$INSTALL_FFMPEG" = "y" ]; then
            brew install ffmpeg
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "在Linux上运行: sudo apt-get install ffmpeg"
    fi
else
    FFMPEG_VERSION=$(ffmpeg -version | head -n 1)
    echo "✅ $FFMPEG_VERSION"
fi
echo ""

# 检查Ollama
echo "5. 检查Ollama..."
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama未安装"
    echo "如需使用本地LLM，请安装Ollama: https://ollama.ai"
    echo "或者配置OpenAI API Key使用云端服务"
else
    echo "✅ Ollama已安装"

    # 拉取默认模型
    read -p "是否拉取默认LLM模型 (qwen2:7b)? (y/n): " PULL_MODEL
    if [ "$PULL_MODEL" = "y" ]; then
        echo "正在拉取模型..."
        ollama pull qwen2:7b
    fi
fi
echo ""

# 创建必要目录
echo "6. 创建项目目录..."
mkdir -p poc/output
mkdir -p tests/__pycache__
echo "✅ 目录创建完成"
echo ""

# 复制环境变量文件
echo "7. 配置环境变量..."
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    cp .env.example .env
    echo "✅ 已创建.env文件，请根据需要修改配置"
else
    echo "✅ .env文件已存在"
fi
echo ""

# 运行测试
echo "8. 运行测试..."
if command -v pytest &> /dev/null; then
    pytest tests/test_poc.py -v --tb=short || echo "⚠️  部分测试失败，请检查配置"
else
    echo "⚠️  pytest未安装，跳过测试"
fi
echo ""

echo "======================================"
echo "✅ 项目初始化完成!"
echo "======================================"
echo ""
echo "下一步:"
echo "1. 准备一个测试音频文件 (.mp3/.wav/.m4a)"
echo "2. 确保Ollama正在运行 (ollama serve)"
echo "3. 运行: python -m poc.pipeline --audio path/to/audio.mp3"
echo ""
echo "详细文档: docs/quickstart.md"
echo ""
