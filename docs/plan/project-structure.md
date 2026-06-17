# 项目完整目录结构规划

## 当前结构 (POC阶段)

```
meeting_qoder/
├── docs/                          # 文档目录
│   ├── plan/                      # 规划文档
│   │   ├── architecture-and-roadmap.md    # 架构设计与演进路线
│   │   ├── project-timeline.md            # 项目时间线与里程碑
│   │   ├── tech-comparison.md             # 技术选型对比
│   │   └── project-structure.md           # 本文档
│   ├── quickstart.md              # 快速开始指南
│   └── api.md                     # API文档 (MVP阶段补充)
│
├── poc/                           # POC代码
│   ├── __init__.py
│   ├── config.py                  # 配置管理
│   ├── transcribe.py              # 音频转写模块
│   ├── summarize.py               # 摘要生成模块
│   ├── pipeline.py                # 端到端流程
│   └── output/                    # 输出目录 (gitignore)
│       ├── transcript.txt
│       └── summary.md
│
├── tests/                         # 测试代码
│   ├── __init__.py
│   ├── test_poc.py                # POC单元测试
│   ├── test_transcribe.py         # 转写模块测试 (待补充)
│   ├── test_summarize.py          # 摘要模块测试 (待补充)
│   └── conftest.py                # pytest配置 (待补充)
│
├── scripts/                       # 脚本工具
│   ├── setup.sh                   # 项目初始化脚本
│   ├── run_tests.sh               # 测试运行脚本
│   └── deploy.sh                  # 部署脚本 (待补充)
│
├── docker-compose.yml             # Docker编排文件
├── Dockerfile                     # Docker镜像构建文件
├── requirements.txt               # Python依赖
├── .env.example                   # 环境变量示例
├── .env                           # 环境变量 (gitignore)
├── .gitignore                     # Git忽略配置
├── LICENSE                        # 开源许可证
└── README.md                      # 项目说明
```

---

## MVP阶段目标结构

```
meeting_qoder/
├── docs/
│   ├── plan/
│   ├── api/                       # API文档
│   │   ├── openapi.json
│   │   └── endpoints.md
│   ├── deployment/                # 部署文档
│   │   ├── docker.md
│   │   └── production.md
│   └── user-guide/                # 用户手册
│       ├── getting-started.md
│       └── faq.md
│
├── src/                           # 源代码 (从poc迁移)
│   ├── __init__.py
│   │
│   ├── core/                      # 核心模块
│   │   ├── __init__.py
│   │   ├── config.py              # 配置管理 (增强)
│   │   ├── database.py            # 数据库连接
│   │   ├── redis.py               # Redis连接
│   │   └── security.py            # 安全认证
│   │
│   ├── auth/                      # 认证模块
│   │   ├── __init__.py
│   │   ├── models.py              # 用户模型
│   │   ├── schemas.py             # Pydantic schema
│   │   ├── routes.py              # 路由
│   │   ├── services.py            # 业务逻辑
│   │   └── jwt_handler.py         # JWT处理
│   │
│   ├── meetings/                  # 会议管理模块
│   │   ├── __init__.py
│   │   ├── models.py              # 会议数据模型
│   │   ├── schemas.py
│   │   ├── routes.py              # API路由
│   │   ├── services.py            # 业务逻辑
│   │   ├── repository.py          # 数据访问层
│   │   └── storage.py             # 文件存储
│   │
│   ├── transcription/             # 转写模块 (从poc重构)
│   │   ├── __init__.py
│   │   ├── models.py              # 转写结果模型
│   │   ├── schemas.py
│   │   ├── engine.py              # ASR引擎抽象
│   │   ├── whisper_engine.py      # Whisper实现
│   │   ├── funasr_engine.py       # FunASR实现 (可选)
│   │   ├── processor.py           # 音频预处理
│   │   └── postprocessor.py       # 后处理
│   │
│   ├── summary/                   # 摘要模块 (从poc重构)
│   │   ├── __init__.py
│   │   ├── models.py              # 摘要模型
│   │   ├── schemas.py
│   │   ├── generator.py           # 摘要生成器
│   │   ├── prompts.py             # Prompt模板
│   │   └── llm_client.py          # LLM客户端抽象
│   │
│   ├── tasks/                     # 任务调度模块
│   │   ├── __init__.py
│   │   ├── celery_app.py          # Celery配置
│   │   ├── transcription_tasks.py # 转写任务
│   │   ├── summary_tasks.py       # 摘要任务
│   │   └── utils.py               # 任务工具
│   │
│   ├── api/                       # API层
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI应用
│   │   ├── routes/                # 路由汇总
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── meetings.py
│   │   │   ├── transcription.py
│   │   │   └── summary.py
│   │   ├── middleware/            # 中间件
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   └── logging.py
│   │   └── dependencies.py        # 依赖注入
│   │
│   └── utils/                     # 工具函数
│       ├── __init__.py
│       ├── audio.py               # 音频处理工具
│       ├── text.py                # 文本处理工具
│       ├── validators.py          # 验证器
│       └── exceptions.py          # 自定义异常
│
├── web/                           # 前端应用
│   ├── static/                    # 静态资源
│   │   ├── css/
│   │   │   ├── styles.css
│   │   │   └── tailwind.css
│   │   ├── js/
│   │   │   ├── app.js
│   │   │   ├── upload.js
│   │   │   └── results.js
│   │   └── images/
│   │
│   ├── templates/                 # HTML模板
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── login.html
│   │   ├── upload.html
│   │   ├── meeting_detail.html
│   │   └── results.html
│   │
│   └── components/                # Web Components (可选)
│       └── audio-player.html
│
├── tests/                         # 测试代码 (扩展)
│   ├── __init__.py
│   ├── conftest.py                # pytest配置
│   ├── fixtures/                  # 测试fixtures
│   │   ├── audio_fixtures.py
│   │   └── db_fixtures.py
│   │
│   ├── unit/                      # 单元测试
│   │   ├── test_auth.py
│   │   ├── test_meetings.py
│   │   ├── test_transcription.py
│   │   └── test_summary.py
│   │
│   ├── integration/               # 集成测试
│   │   ├── test_api.py
│   │   └── test_tasks.py
│   │
│   └── e2e/                       # 端到端测试
│       └── test_workflow.py
│
├── migrations/                    # 数据库迁移
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
├── scripts/                       # 脚本工具 (扩展)
│   ├── dev/                       # 开发脚本
│   │   ├── setup_dev.sh
│   │   ├── run_dev.sh
│   │   └── seed_data.py
│   │
│   ├── deploy/                    # 部署脚本
│   │   ├── build.sh
│   │   ├── deploy.sh
│   │   └── rollback.sh
│   │
│   └── maintenance/               # 维护脚本
│       ├── backup.sh
│       ├── cleanup.sh
│       └── migrate.py
│
├── docker/                        # Docker相关
│   ├── Dockerfile.dev             # 开发环境
│   ├── Dockerfile.prod            # 生产环境
│   ├── docker-compose.yml         # 基础服务
│   ├── docker-compose.dev.yml     # 开发环境
│   └── docker-compose.prod.yml    # 生产环境
│
├── configs/                       # 配置文件
│   ├── nginx.conf                 # Nginx配置
│   ├── celery.conf                # Celery配置
│   └── logging.conf               # 日志配置
│
├── requirements/                  # 分环境依赖
│   ├── base.txt                   # 基础依赖
│   ├── dev.txt                    # 开发依赖
│   └── prod.txt                   # 生产依赖
│
├── alembic.ini                    # Alembic配置
├── pyproject.toml                 # 项目配置
├── pytest.ini                     # pytest配置
├── .env.example
├── .env
├── .gitignore
├── .dockerignore
├── Makefile                       # Make命令
└── README.md
```

---

## Baseline阶段新增

```
meeting_qoder/
├── ... (MVP结构保留)
│
├── realtime/                      # 实时转写模块 (新增)
│   ├── __init__.py
│   ├── websocket.py               # WebSocket处理
│   ├── streaming_asr.py           # 流式ASR
│   ├── buffer_manager.py          # 缓冲区管理
│   └── diarization.py             # 说话人分离
│
├── search/                        # 搜索模块 (新增)
│   ├── __init__.py
│   ├── elasticsearch.py           # ES客户端
│   ├── indexer.py                 # 索引器
│   └── query.py                   # 查询处理器
│
├── analytics/                     # 分析模块 (新增)
│   ├── __init__.py
│   ├── sentiment.py               # 情感分析
│   ├── topics.py                  # 话题聚类
│   └── statistics.py              # 统计分析
│
├── exports/                       # 导出模块 (新增)
│   ├── __init__.py
│   ├── pdf_exporter.py            # PDF导出
│   ├── word_exporter.py           # Word导出
│   └── srt_exporter.py            # SRT导出
│
├── monitoring/                    # 监控 (新增)
│   ├── prometheus.py              # Prometheus指标
│   ├── sentry_config.py           # Sentry配置
│   └── health_check.py            # 健康检查
│
├── web/                           # 前端升级
│   ├── src/                       # Vue/React源码
│   │   ├── components/
│   │   ├── views/
│   │   ├── stores/                # 状态管理
│   │   ├── router/                # 路由
│   │   ├── api/                   # API调用
│   │   └── assets/                # 资源文件
│   │
│   ├── package.json
│   ├── vite.config.js
│   └── tsconfig.json
│
└── k8s/                           # Kubernetes配置 (新增)
    ├── namespace.yaml
    ├── deployments/
    ├── services/
    ├── ingress.yaml
    └── configmaps/
```

---

## Production阶段新增

```
meeting_qoder/
├── ... (Baseline结构保留)
│
├── services/                      # 微服务拆分
│   ├── auth-service/
│   ├── meeting-service/
│   ├── transcription-service/
│   ├── summary-service/
│   ├── notification-service/
│   └── analytics-service/
│
├── api-gateway/                   # API网关
│   ├── kong.yml
│   └── plugins/
│
├── sdk/                           # SDK
│   ├── python/
│   │   ├── setup.py
│   │   └── meeting_qoder_sdk/
│   │
│   └── javascript/
│       ├── package.json
│       └── src/
│
├── docs/                          # 文档完善
│   ├── developer/                 # 开发者文档
│   ├── api-reference/             # API参考
│   └── architecture/              # 架构文档
│
└── charts/                        # Helm Charts
    └── meeting-qoder/
        ├── Chart.yaml
        ├── values.yaml
        └── templates/
```

---

## 关键文件说明

### 核心配置文件

#### `src/core/config.py` - 统一配置管理
```python
"""
集中管理所有配置项
- 环境变量读取
- 配置验证
- 多环境支持 (dev/staging/prod)
"""
```

#### `src/api/main.py` - FastAPI应用入口
```python
"""
FastAPI应用工厂
- 注册路由
- 配置中间件
- 生命周期事件
- CORS设置
"""
```

### 数据模型

#### `src/meetings/models.py` - 会议数据模型
```python
"""
SQLAlchemy ORM模型
- Meeting: 会议基本信息
- Participant: 参会者
- Transcript: 转写记录
- Summary: 摘要记录
"""
```

### API路由

#### `src/api/routes/meetings.py` - 会议API
```python
"""
RESTful API端点
POST   /api/v1/meetings           # 创建会议 (上传音频)
GET    /api/v1/meetings           # 会议列表
GET    /api/v1/meetings/{id}      # 获取会议详情
DELETE /api/v1/meetings/{id}      # 删除会议
GET    /api/v1/meetings/{id}/transcript  # 获取转写
GET    /api/v1/meetings/{id}/summary     # 获取摘要
```

### 任务队列

#### `src/tasks/transcription_tasks.py` - 转写任务
```python
"""
Celery异步任务
- transcribe_audio_task: 执行音频转写
- retry_failed_task: 失败重试
- cleanup_temp_files: 清理临时文件
"""
```

---

## 文件组织原则

### 1. 按功能模块划分
```
每个模块包含:
- models.py      数据模型
- schemas.py     Pydantic schema
- routes.py      API路由
- services.py    业务逻辑
- repository.py  数据访问
```

### 2. 分层架构
```
API层 (routes) → 服务层 (services) → 数据层 (repository) → 数据库
```

### 3. 单一职责
```
每个文件只负责一个功能领域
避免超大文件 (>500行考虑拆分)
```

### 4. 依赖方向
```
外层依赖内层
内层不依赖外层
通过接口解耦
```

---

## 迁移策略

### POC → MVP

1. **代码迁移**
   ```bash
   poc/transcribe.py → src/transcription/engine.py
   poc/summarize.py → src/summary/generator.py
   poc/config.py → src/core/config.py
   ```

2. **重构要点**
   - 提取接口和抽象类
   - 增加类型注解
   - 补充docstring
   - 添加错误处理

3. **新增内容**
   - 用户认证
   - 数据库模型
   - API路由
   - 异步任务

### MVP → Baseline

1. **性能优化**
   - 引入缓存
   - 数据库索引
   - 异步处理优化

2. **功能增强**
   - 实时WebSocket
   - 搜索功能
   - 导出功能

3. **监控告警**
   - 接入Prometheus
   - 配置Sentry
   - 日志聚合

---

## 版本控制策略

### Git分支管理

```
main (生产分支)
├── develop (开发分支)
│   ├── feature/auth (功能分支)
│   ├── feature/transcription
│   ├── feature/realtime
│   └── bugfix/xxx (修复分支)
└── release/v1.0 (发布分支)
```

### Tag规范

```
v0.1.0  - POC完成
v0.2.0  - MVP完成
v1.0.0  - Baseline发布
v2.0.0  - Production就绪
```

---

**文档版本**: v1.0  
**最后更新**: 2026-06-14  
**维护者**: Qoder
