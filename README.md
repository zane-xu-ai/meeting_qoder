# Meeting Qoder - 智能会议助手

一个基于AI的会议语音转写和摘要系统，提供高质量的会议记录自动化处理。

## 🎯 项目简介

Meeting Qoder 能够自动将会议录音转换为文字记录，并生成结构化的会议纪要，包括：
- 📝 完整的会议转写文本（带时间戳）
- 📋 智能生成的会议摘要
- ✅ 自动提取的行动项
- 🌍 多语言支持

## ✨ 核心功能

### 当前版本 (POC)
- ✅ 音频文件上传与处理
- ✅ Whisper语音转写
- ✅ LLM智能摘要生成
- ✅ 命令行工具

### 规划中
- 🚧 实时语音转写 (MVP+)
- 🚧 Web界面 (Baseline)
- 🚧 说话人分离 (Baseline)
- 🚧 团队协作 (Production)

## 🚀 快速开始

### 1. 环境要求

- Python 3.10+
- FFmpeg
- Ollama (本地LLM) 或 OpenAI API Key

### 2. 安装

```bash
# 克隆项目
git clone <repository-url>
cd meeting_qoder

# 创建conda环境
conda create -n meeting_qoder python=3.10
conda activate meeting_qoder

# 安装依赖
pip install -r requirements.txt

# 安装FFmpeg (macOS)
brew install ffmpeg
```

### 3. 运行POC

```bash
# 启动Ollama服务
ollama serve
ollama pull qwen2:7b

# 运行完整流程
python -m poc.pipeline --audio path/to/meeting.mp3

# 查看结果
cat poc/output/transcript.txt
cat poc/output/summary.md
```

详细使用说明请查看 [快速开始指南](docs/quickstart.md)

## 📁 项目结构

```
meeting_qoder/
├── docs/                    # 文档
│   ├── plan/               # 规划文档
│   │   └── architecture-and-roadmap.md
│   └── quickstart.md       # 快速开始指南
├── poc/                     # POC代码
│   ├── config.py           # 配置管理
│   ├── transcribe.py       # 音频转写
│   ├── summarize.py        # 摘要生成
│   └── pipeline.py         # 端到端流程
├── tests/                   # 测试代码
│   └── test_poc.py
├── docker-compose.yml       # Docker配置
├── Dockerfile
├── requirements.txt         # Python依赖
└── README.md
```

## 📖 文档

- [架构设计与演进路线](docs/plan/architecture-and-roadmap.md) - 详细的技术选型和版本规划
- [快速开始指南](docs/quickstart.md) - POC使用教程
- [API文档](docs/api.md) - API接口说明 (MVP阶段)

## 🛠️ 技术栈

### 核心技术
- **语音识别**: OpenAI Whisper
- **大语言模型**: Ollama (Qwen2/Llama3) / OpenAI GPT
- **Web框架**: FastAPI
- **任务队列**: Celery + Redis
- **数据库**: PostgreSQL
- **对象存储**: MinIO/S3

### 部署
- Docker & Docker Compose
- 远程CPU服务器 (POC/MVP)
- Kubernetes (Production规划)

## 📊 版本规划

| 阶段 | 目标 | 核心功能 | 预计周期 |
|------|------|----------|----------|
| **POC** | 概念验证 | 离线转写+摘要 | 1-2周 |
| **MVP** | 最小可用产品 | API + 基础Web界面 | 3-4周 |
| **Baseline** | 基线版本 | 实时转写 + 完善功能 | 4-6周 |
| **Production** | 生产就绪 | 企业级特性 | 6-8周 |

详见 [架构设计文档](docs/plan/architecture-and-roadmap.md)

## 🧪 测试

```bash
# 运行单元测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ --cov=poc --cov-report=html
```

## 🐳 Docker部署

```bash
# 启动基础服务 (Redis, PostgreSQL, MinIO)
docker-compose up -d

# 构建应用镜像
docker build -t meeting_qoder:poc .

# 运行容器
docker run -v $(pwd)/poc/output:/app/poc/output \
           meeting_qoder:poc \
           python -m poc.pipeline --audio /app/audio/test.mp3
```

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🔗 相关链接

- [OpenAI Whisper](https://github.com/openai/whisper)
- [FastAPI](https://fastapi.tiangolo.com/)
- [LangChain](https://python.langchain.com/)
- [Ollama](https://ollama.ai/)

---

**当前版本**: v0.1.0 (POC)  
**最后更新**: 2026-06-14
