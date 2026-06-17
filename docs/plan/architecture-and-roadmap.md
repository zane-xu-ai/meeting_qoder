# 会议语音转写与摘要系统 - 架构设计与演进路线

## 1. 项目概述

### 1.1 产品愿景
构建一个智能会议助手，提供高质量的会议语音转写、实时字幕、智能摘要和会议纪要生成功能。

### 1.2 核心价值
- **提升效率**: 自动记录会议内容，减少人工整理时间
- **知识沉淀**: 将会议内容结构化存储，便于检索和回顾
- **多语言支持**: 支持中英文等多语言会议的转写
- **智能化**: 基于大模型的智能摘要和关键信息提取

---

## 2. 技术选型

### 2.1 核心技术栈

#### 语音转写 (ASR)
| 方案 | 优势 | 劣势 | 适用场景 |
|------|------|------|----------|
| **Whisper** (OpenAI) | 开源免费、多语言、准确率高 | CPU推理较慢 | POC/MVP阶段推荐 |
| **FunASR** (阿里) | 中文优化好、流式支持 | 部署复杂度高 | 生产环境备选 |
| **SpeechRecognition** | 简单易用 | 依赖外部API | 快速原型 |
| **Azure/AWS ASR** | 企业级服务、实时性好 | 成本高 | 商业版本 |

**选型决策**: 
- **POC阶段**: Whisper (CPU推理，接受速度限制)
- **MVP阶段**: Whisper + GPU加速 或 FunASR
- **生产阶段**: 根据成本和服务质量选择云服务或自部署

#### 大语言模型 (LLM)
| 方案 | 优势 | 劣势 |
|------|------|------|
| **Ollama** (本地) | 数据隐私、无API成本 | 需要较强硬件 |
| **OpenAI GPT** | 效果好、稳定 | API成本、数据出境 |
| **通义千问** | 中文好、国内可用 | API成本 |
| **Claude** | 长文本处理强 | API成本 |

**选型决策**:
- **开发测试**: Ollama (Llama3/Qwen2) 本地运行
- **生产环境**: 根据数据合规要求选择云端API或私有化部署

#### 应用框架
```
FastAPI          # Web框架 - 高性能、异步支持
LangChain        # LLM编排框架 - 便于扩展
SQLAlchemy       # ORM - 数据库操作
Redis            # 缓存 + 消息队列
Celery           # 异步任务处理
Docker           # 容器化部署
```

### 2.2 数据存储

```
PostgreSQL       # 主数据库 - 用户、会议元数据
MinIO/S3         # 对象存储 - 音频文件
ChromaDB         # 向量数据库 - 语义搜索 (可选)
```

---

## 3. 系统架构设计

### 3.1 整体架构图

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (未来)                    │
│                  Web / Mobile App                     │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP/WebSocket
┌──────────────────────▼──────────────────────────────┐
│                   API Gateway                         │
│              FastAPI Application                      │
├─────────────────────────────────────────────────────┤
│  Auth Module  │  Meeting Module  │  Summary Module  │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                 Task Queue (Celery)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐      │
│  │ ASR Task │  │Summary   │  │Translation   │      │
│  │          │  │Task      │  │Task          │      │
│  └──────────┘  └──────────┘  └──────────────┘      │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                  Storage Layer                        │
│  PostgreSQL  │  MinIO/S3  │  Redis  │  ChromaDB     │
└─────────────────────────────────────────────────────┘
```

### 3.2 模块划分

#### 核心模块
1. **用户认证模块** (`auth/`)
   - JWT认证
   - 权限管理

2. **会议管理模块** (`meetings/`)
   - 会议CRUD
   - 音频上传/录制
   - 状态管理

3. **语音转写模块** (`transcription/`)
   - 音频预处理
   - ASR引擎集成
   - 转写结果后处理

4. **摘要生成模块** (`summary/`)
   - 文本分段
   - Prompt工程
   - 摘要生成
   - 关键信息提取

5. **任务调度模块** (`tasks/`)
   - Celery Worker
   - 任务状态追踪
   - 重试机制

---

## 4. 版本演进路线

### Phase 0: POC (Proof of Concept) - 概念验证

**目标**: 验证核心技术可行性

**时间周期**: 1-2周

**功能范围**:
```
✓ 命令行工具
✓ 上传单个音频文件
✓ Whisper转写
✓ 简单的LLM摘要
✓ 输出文本结果
```

**技术验证点**:
- [ ] Whisper在CPU上的性能表现
- [ ] 转写准确率评估
- [ ] LLM摘要效果
- [ ] 整体流程耗时

**交付物**:
- `poc/transcribe.py` - 转写脚本
- `poc/summarize.py` - 摘要脚本
- 性能测试报告

**成功标准**:
- 10分钟音频转写+摘要 < 5分钟 (CPU)
- 转写准确率 > 80%
- 摘要可读性良好

---

### Phase 1: MVP (Minimum Viable Product) - 最小可行产品

**目标**: 构建可用的基础产品

**时间周期**: 3-4周

**功能清单**:

#### 核心功能
- [ ] **音频上传接口**
  - RESTful API
  - 支持常见格式 (mp3, wav, m4a)
  - 文件大小限制
  
- [ ] **异步转写任务**
  - Celery后台任务
  - 任务进度查询
  - 失败重试
  
- [ ] **转写结果展示**
  - 带时间戳的文本
  - 说话人分离 (基础版)
  
- [ ] **智能摘要**
  - 会议纪要生成
  - 关键点提取
  - 行动项识别

- [ ] **基础Web界面**
  - 文件上传页面
  - 结果展示页面

**技术实现**:
```python
# 核心API端点
POST   /api/v1/meetings/upload      # 上传音频
GET    /api/v1/meetings/{id}        # 获取会议详情
GET    /api/v1/tasks/{task_id}      # 查询任务状态
GET    /api/v1/meetings/{id}/transcript  # 获取转写
GET    /api/v1/meetings/{id}/summary     # 获取摘要
```

**部署架构**:
```
单服务器 Docker Compose
├── FastAPI App
├── Celery Worker
├── Redis
├── PostgreSQL
└── MinIO (可选，可用本地存储替代)
```

**交付物**:
- 完整的Docker部署配置
- API文档 (Swagger/OpenAPI)
- 基础前端界面
- 单元测试覆盖核心逻辑

**成功标准**:
- 端到端流程可正常运行
- API响应时间合理
- 系统稳定性 > 95%
- 用户可独立完成上传-转写-查看摘要全流程

---

### Phase 2: Baseline - 基线版本

**目标**: 完善功能，提升用户体验

**时间周期**: 4-6周

**新增功能**:

#### 功能增强
- [ ] **实时转写 (流式)**
  - WebSocket连接
  - 麦克风实时采集
  - 逐字显示
  
- [ ] **说话人分离**
  - 区分不同发言人
  - 说话人标记
  
- [ ] **多语言支持**
  - 自动语言检测
  - 中英混合识别
  
- [ ] **摘要模板**
  - 不同会议类型模板
  - 自定义摘要格式
  
- [ ] **搜索功能**
  - 全文搜索
  - 按日期/标签筛选

#### 用户体验
- [ ] **完善的Web界面**
  - 会议列表
  - 播放器集成
  - 高亮显示转写文本
  
- [ ] **导出功能**
  - PDF导出
  - Word导出
  - SRT字幕导出

#### 技术优化
- [ ] **性能优化**
  - GPU加速 (如有条件)
  - 缓存策略
  - 数据库索引
  
- [ ] **监控告警**
  - 日志收集
  - 错误追踪
  - 性能监控

**技术实现**:
```python
# 实时转写WebSocket
WS     /ws/meetings/{id}/stream     # 实时音频流
WS     /ws/meetings/{id}/transcript # 实时转写流
```

**部署架构**:
```
Docker Compose (增强版)
├── Nginx (反向代理)
├── FastAPI App (多实例)
├── Celery Worker (多实例)
├── Redis Sentinel
├── PostgreSQL (主从)
└── Prometheus + Grafana (监控)
```

**交付物**:
- 实时转写功能
- 完善的Web应用
- 监控 dashboard
- 完整的文档体系

---

### Phase 3: Production Ready - 生产就绪版本

**目标**: 企业级功能，商业化准备

**时间周期**: 6-8周

**高级功能**:
- [ ] **团队协作**
  - 多人共享会议
  - 权限管理
  - 评论标注
  
- [ ] **智能分析**
  - 情感分析
  - 话题聚类
  - 趋势分析
  
- [ ] **集成能力**
  - Zoom/Teams集成
  - 日历同步
  - Slack/钉钉通知
  
- [ ] **API开放**
  - API Key管理
  - 开发者文档
  - SDK提供

**技术升级**:
- [ ] **微服务架构**
  - 服务拆分
  - 服务发现
  - API网关
  
- [ ] **高可用**
  - 负载均衡
  - 自动扩缩容
  - 故障转移
  
- [ ] **安全加固**
  - 数据加密
  - 审计日志
  - 合规认证

**部署架构**:
```
Kubernetes Cluster
├── Ingress Controller
├── API Gateway
├── Auth Service
├── Meeting Service
├── Transcription Service
├── Summary Service
├── Notification Service
├── Redis Cluster
├── PostgreSQL Cluster
└── ELK Stack (日志)
```

---

### Phase 4: Advanced Features - 高级特性

**目标**: 差异化竞争优势

**规划功能**:
- AI会议助手 (对话式交互)
- 自动生成待办事项并跟踪
- 跨会议知识图谱
- 个性化推荐
- 视频会议集成
- 移动端App

---

## 5. POC实施指南

### 5.1 环境准备

#### 本地开发环境
```bash
# 1. 创建conda环境
conda create -n meeting_qoder python=3.10
conda activate meeting_qoder

# 2. 安装依赖
pip install openai-whisper transformers torch
pip install langchain openai
pip install fastapi uvicorn celery redis
pip install sqlalchemy psycopg2-binary
pip install python-multipart aiofiles

# 3. 安装FFmpeg (音频处理)
brew install ffmpeg  # macOS
# 或
apt-get install ffmpeg  # Linux
```

#### Docker环境 (远程服务器)
```yaml
# docker-compose.yml (见后续文件)
```

### 5.2 POC代码结构

```
meeting_qoder/
├── poc/
│   ├── __init__.py
│   ├── transcribe.py      # Whisper转写
│   ├── summarize.py       # LLM摘要
│   ├── config.py          # 配置管理
│   └── test_audio.mp3     # 测试音频
├── tests/
│   └── test_poc.py        # POC测试
├── requirements.txt
└── README.md
```

### 5.3 核心代码示例

#### 转写模块 (`poc/transcribe.py`)
```python
import whisper
from pathlib import Path

def transcribe_audio(audio_path: str, model_size: str = "base") -> dict:
    """转写音频文件"""
    model = whisper.load_model(model_size)
    result = model.transcribe(audio_path)
    return {
        "text": result["text"],
        "segments": result["segments"],
        "language": result["language"]
    }
```

#### 摘要模块 (`poc/summarize.py`)
```python
from langchain.llms import Ollama
from langchain.prompts import PromptTemplate

def generate_summary(transcript: str) -> str:
    """生成会议摘要"""
    llm = Ollama(model="qwen2")
    
    prompt = PromptTemplate.from_template("""
    请对以下会议记录进行总结：
    
    {transcript}
    
    请提供：
    1. 会议主题
    2. 关键讨论点
    3. 决策事项
    4. 行动计划
    """)
    
    return llm.invoke(prompt.format(transcript=transcript))
```

### 5.4 POC验证步骤

```bash
# Step 1: 测试Whisper转写
python poc/transcribe.py --audio test.mp3

# Step 2: 测试摘要生成
python poc/summarize.py --transcript transcript.txt

# Step 3: 端到端测试
python poc/run_pipeline.py --audio test.mp3

# Step 4: 性能测试
python poc/benchmark.py --audio test.mp3 --iterations 3
```

---

## 6. 关键技术决策

### 6.1 为什么选择Whisper?

**优势**:
- 开源免费，无vendor lock-in
- 多语言支持优秀
- 社区活跃，持续优化
- 可离线运行，数据隐私好

**应对劣势**:
- CPU慢 → 使用base/small模型，后续上GPU
- 无说话人分离 → 集成pyannote或其他VAD方案

### 6.2 为什么选择FastAPI?

- 异步支持，性能好
- 自动生成API文档
- 类型安全，开发效率高
- 生态丰富，易于扩展

### 6.3 为什么选择Celery?

- 成熟的Python任务队列
- 支持定时任务和重试
- 易于水平扩展
- 与FastAPI集成良好

---

## 7. 风险评估与应对

### 7.1 技术风险

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| CPU转写速度慢 | 高 | 高 | 使用小模型/GPU加速/异步处理 |
| 转写准确率不达标 | 高 | 中 | 微调模型/后处理优化 |
| LLM摘要质量不稳定 | 中 | 中 | Prompt优化/Few-shot学习 |
| 内存溢出 | 中 | 中 | 音频分片/流式处理 |

### 7.2 业务风险

| 风险 | 应对 |
|------|------|
| 数据隐私合规 | 本地部署/加密存储 |
| 成本控制 | 缓存复用/模型优化 |
| 用户接受度 | 快速迭代/用户反馈 |

---

## 8. 下一步行动

### 立即开始 (Week 1)
1. ✅ 创建项目结构和本文档
2. ⏳ 搭建Docker开发环境
3. ⏳ 实现POC转写脚本
4. ⏳ 实现POC摘要脚本
5. ⏳ 编写单元测试

### 短期计划 (Week 2-4)
1. 完成MVP核心功能开发
2. 实现API接口
3. 开发基础Web界面
4. Docker Compose部署

### 中期计划 (Month 2-3)
1. 实现实时转写
2. 完善用户体验
3. 性能优化
4. 上线内测

---

## 9. 附录

### 9.1 参考资源

- [Whisper官方文档](https://github.com/openai/whisper)
- [FastAPI文档](https://fastapi.tiangolo.com/)
- [LangChain文档](https://python.langchain.com/)
- [FunASR文档](https://github.com/alibaba-damo-academy/FunASR)

### 9.2 性能基准参考

```
Whisper base模型 (CPU Intel i7):
- 1分钟音频: ~30秒
- 10分钟音频: ~5分钟

Whisper base模型 (GPU RTX 3090):
- 1分钟音频: ~2秒
- 10分钟音频: ~20秒
```

---

**文档版本**: v1.0  
**最后更新**: 2026-06-14  
**维护者**: Qoder
