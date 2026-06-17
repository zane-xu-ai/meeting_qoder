# 快速开始指南

## POC阶段使用指南

### 1. 环境准备

#### 1.1 安装Python环境

```bash
# 创建conda环境
conda create -n meeting_qoder python=3.10
conda activate meeting_qoder

# 进入项目目录
cd /path/to/meeting_qoder
```

#### 1.2 安装依赖

```bash
pip install -r requirements.txt
```

#### 1.3 安装FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
从 [FFmpeg官网](https://ffmpeg.org/download.html) 下载并安装

---

### 2. 运行POC

#### 2.1 准备测试音频

你可以使用以下方式获取测试音频:

1. **录制自己的会议音频**
2. **使用示例音频** (需要添加到 `poc/test_audio.mp3`)

#### 2.2 启动Ollama (本地LLM)

```bash
# 安装Ollama (macOS)
brew install ollama

# 启动Ollama服务
ollama serve

# 拉取模型 (新终端)
ollama pull qwen2:7b
```

或者使用其他模型:
```bash
ollama pull llama3:8b
ollama pull mistral:7b
```

#### 2.3 运行完整流程

```bash
# 运行端到端处理
python -m poc.pipeline --audio path/to/your/audio.mp3

# 指定摘要类型
python -m poc.pipeline --audio audio.mp3 --summary-type brief

# 指定语言 (提高准确率)
python -m poc.pipeline --audio audio.mp3 --language zh

# 使用更小的模型 (速度更快，但准确率略低)
python -m poc.pipeline --audio audio.mp3 --model tiny
```

#### 2.4 分步执行

```bash
# Step 1: 仅转写
python -m poc.transcribe --audio audio.mp3 --output transcript.txt

# Step 2: 生成摘要
python -m poc.summarize --transcript transcript.txt --type full
```

---

### 3. 查看结果

处理完成后，在 `poc/output/` 目录下会生成:

- `transcript.txt` - 带时间戳的转写文本
- `summary.md` - 会议摘要

```bash
# 查看转写结果
cat poc/output/transcript.txt

# 查看摘要
cat poc/output/summary.md
```

---

### 4. 使用Docker (可选)

如果你想在Docker环境中运行:

```bash
# 构建镜像
docker build -t meeting_qoder:poc .

# 运行容器
docker run -v $(pwd)/poc/output:/app/poc/output \
           -v /path/to/audio:/app/audio \
           meeting_qoder:poc \
           python -m poc.pipeline --audio /app/audio/test.mp3
```

或使用Docker Compose启动基础服务:

```bash
# 启动Redis和PostgreSQL (为MVP准备)
docker-compose up -d redis postgres

# 查看所有服务
docker-compose ps
```

---

### 5. 运行测试

```bash
# 运行单元测试
pytest tests/test_poc.py -v

# 运行测试并生成覆盖率报告
pytest tests/test_poc.py --cov=poc --cov-report=html
```

---

### 6. 性能优化建议

#### 如果CPU转写太慢:

1. **使用更小的模型**
   ```bash
   python -m poc.pipeline --audio audio.mp3 --model tiny
   ```

2. **分割长音频**
   ```python
   # 使用pydub分割音频
   from pydub import AudioSegment
   audio = AudioSegment.from_mp3("long.mp3")
   # 每10分钟分割一次
   chunk_length_ms = 10 * 60 * 1000
   chunks = [audio[i:i+chunk_length_ms] for i in range(0, len(audio), chunk_length_ms)]
   ```

3. **使用GPU (如果有)**
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

#### 如果LLM响应慢:

1. **使用更小的模型**
   ```bash
   ollama pull qwen2:1.5b
   ```

2. **切换到云端API** (需要配置OpenAI API Key)
   ```bash
   export LLM_PROVIDER=openai
   export OPENAI_API_KEY=your-key
   ```

---

### 7. 常见问题

#### Q: Whisper下载模型很慢怎么办?

A: 可以手动下载模型文件:
```bash
# 从HuggingFace下载
wget https://huggingface.co/openai/whisper-base/resolve/main/pytorch_model.bin
# 放到 ~/.cache/whisper/ 目录
```

#### Q: 中文识别效果不好?

A: 尝试指定语言参数:
```bash
python -m poc.pipeline --audio audio.mp3 --language zh
```

或者使用针对中文优化的模型 (如FunASR，在MVP阶段集成)。

#### Q: Ollama启动失败?

A: 检查端口是否被占用:
```bash
lsof -i :11434
```

或者直接使用OpenAI API (需要配置API Key)。

#### Q: 内存不足?

A: 
1. 使用更小的Whisper模型 (tiny/base)
2. 分割长音频文件
3. 关闭其他占用内存的应用

---

### 8. 下一步

完成POC验证后，可以继续:

1. 📖 阅读 [架构设计与演进路线](plan/architecture-and-roadmap.md)
2. 🚀 开始MVP开发
3. 🐳 部署到远程服务器

---

### 9. 技术支持

遇到问题?

1. 查看项目README
2. 检查issues
3. 联系项目维护者
