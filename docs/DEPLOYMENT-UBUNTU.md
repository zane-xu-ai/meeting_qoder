# Ubuntu 24.04 宿主机环境配置指南

本文档说明在 Ubuntu 24.04 宿主机上部署 meeting_qoder 项目所需的软件安装和配置。

## 📋 架构说明

### 软件安装位置原则

**核心原则**: 所有应用服务运行在 Docker 容器中,宿主机仅安装必要的基础设施和工具。

| 组件 | 安装位置 | 说明 |
|------|---------|------|
| **Docker & Docker Compose** | 宿主机 | 容器化运行时环境 |
| **FFmpeg** | 宿主机 | 音频处理依赖(可选,也可在Docker中) |
| **Git** | 宿主机 | 代码版本管理 |
| **Redis** | Docker容器 | 消息队列和缓存 |
| **PostgreSQL** | Docker容器 | 主数据库 |
| **MinIO** | Docker容器 | 对象存储 |
| **Ollama** | Docker容器 | 本地LLM服务 |
| **Python应用** | Docker容器 | meeting_qoder主程序 |
| **Python环境** | Docker容器 | Python 3.11运行时 |

---

## 🔧 第一部分: 宿主机必需软件

### 1. 系统更新

```bash
# 更新系统包
sudo apt update && sudo apt upgrade -y

# 安装基础工具
sudo apt install -y curl wget git vim net-tools
```

### 2. 安装 Docker

```bash
# 卸载旧版本(如果存在)
sudo apt remove docker docker-engine docker.io containerd runc

# 安装依赖
sudo apt install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# 添加 Docker 官方 GPG 密钥
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# 添加 Docker 仓库
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 安装 Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 验证安装
docker --version
docker compose version

# 启动 Docker 并设置开机自启
sudo systemctl enable docker
sudo systemctl start docker

# 将当前用户添加到 docker 组(避免每次使用sudo)
sudo usermod -aG docker $USER

# ⚠️ 重要: 重新登录或执行以下命令使组变更生效
newgrp docker
```

### 3. 安装 FFmpeg (可选)

**方案A: 安装在宿主机** (推荐用于开发调试)
```bash
sudo apt install -y ffmpeg
ffmpeg -version
```

**方案B: 仅在 Docker 中使用** (生产环境推荐)
- 无需在宿主机安装,Dockerfile 中已包含 FFmpeg 安装

> **建议**: POC/MVP阶段可以安装在宿主机方便调试,Production阶段建议仅在Docker中使用。

### 4. 配置 Docker 网络

```bash
# 创建自定义网络(可选,docker-compose会自动创建)
docker network create meeting_qoder_network

# 查看网络
docker network ls
```

### 5. 配置防火墙 (UFW)

```bash
# 启用防火墙
sudo ufw enable

# 允许 SSH
sudo ufw allow ssh

# 允许 Docker 相关端口(根据需要开放)
sudo ufw allow 6379/tcp    # Redis
sudo ufw allow 5432/tcp    # PostgreSQL
sudo ufw allow 9000/tcp    # MinIO API
sudo ufw allow 9001/tcp    # MinIO Console
sudo ufw allow 11434/tcp   # Ollama
sudo ufw allow 8000/tcp    # FastAPI (MVP阶段)

# 重载防火墙
sudo ufw reload

# 查看规则
sudo ufw status
```

---

## 🐳 第二部分: Docker 容器服务

所有业务服务都通过 `docker-compose.yml` 管理,运行在容器中。

### 1. 启动基础服务

```bash
# 进入项目目录
cd /path/to/meeting_qoder

# 复制环境变量文件
cp .env.example .env

# 编辑配置文件(根据实际需求修改)
vim .env

# 启动所有服务(Redis, PostgreSQL, MinIO, Ollama)
docker compose up -d

# 查看运行状态
docker compose ps

# 查看日志
docker compose logs -f
```

### 2. 初始化 Ollama 模型

```bash
# 进入 Ollama 容器
docker exec -it meeting_qoder-ollama-1 bash

# 在容器内拉取模型
ollama pull qwen2:7b

# 退出容器
exit

# 或者直接在宿主机执行
docker exec meeting_qoder-ollama-1 ollama pull qwen2:7b
```

### 3. 验证服务健康状态

```bash
# 检查所有容器状态
docker compose ps

# 测试 Redis
docker exec meeting_qoder-redis-1 redis-cli ping
# 应返回: PONG

# 测试 PostgreSQL
docker exec meeting_qoder-postgres-1 pg_isready -U admin
# 应返回: accepting connections

# 测试 MinIO
curl http://localhost:9000/minio/health/live
# 应返回: OK

# 测试 Ollama
curl http://localhost:11434/api/tags
# 应返回模型列表JSON
```

---

## ⚙️ 第三部分: 宿主机系统配置

### 1. 内核参数优化

```bash
# 编辑 sysctl 配置
sudo vim /etc/sysctl.conf

# 添加以下内容
cat << EOF | sudo tee -a /etc/sysctl.conf

# Docker 和网络优化
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
net.core.netdev_max_backlog = 5000

# 虚拟内存优化(适合数据库)
vm.swappiness = 10
vm.dirty_ratio = 15
vm.dirty_background_ratio = 5

# 文件句柄限制
fs.file-max = 100000
EOF

# 应用配置
sudo sysctl -p
```

### 2. 文件描述符限制

```bash
# 编辑 limits 配置
sudo vim /etc/security/limits.conf

# 添加以下内容
cat << EOF | sudo tee -a /etc/security/limits.conf

# Docker 和用户限制
* soft nofile 65536
* hard nofile 65536
* soft nproc 65536
* hard nproc 65536
EOF

# 编辑 systemd 配置
sudo vim /etc/systemd/system.conf

# 修改以下行(取消注释)
DefaultLimitNOFILE=65536
DefaultLimitNPROC=65536

# 重载 systemd
sudo systemctl daemon-reload
```

### 3. 磁盘空间管理

```bash
# 创建数据目录(可选,用于持久化)
sudo mkdir -p /opt/meeting_qoder/data
sudo chown -R $USER:$USER /opt/meeting_qoder/data

# 配置 Docker 数据根目录(如果默认分区空间不足)
sudo vim /etc/docker/daemon.json

# 添加以下内容
{
  "data-root": "/opt/meeting_qoder/data/docker",
  "storage-driver": "overlay2",
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}

# 重启 Docker
sudo systemctl restart docker
```

### 4. 时区和时间同步

```bash
# 设置时区
sudo timedatectl set-timezone Asia/Shanghai

# 安装 NTP
sudo apt install -y chrony

# 启动 NTP
sudo systemctl enable chrony
sudo systemctl start chrony

# 验证时间
timedatectl status
```

---

## 📦 第四部分: 项目部署

### 1. 克隆项目

```bash
# 克隆代码仓库
git clone <repository-url> /opt/meeting_qoder
cd /opt/meeting_qoder

# 或使用现有代码
cd /path/to/meeting_qoder
```

### 2. 配置环境变量

```bash
# 复制示例配置
cp .env.example .env

# 编辑配置
vim .env
```

**.env 配置示例:**
```bash
# Whisper配置
WHISPER_MODEL_SIZE=base
WHISPER_LANGUAGE=zh

# LLM配置
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2:7b
OLLAMA_BASE_URL=http://ollama:11434

# 数据库配置
DATABASE_URL=postgresql://admin:password123@postgres:5432/meeting_qoder

# Redis配置
REDIS_URL=redis://redis:6379/0

# MinIO配置
MINIO_ENDPOINT=http://minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
```

> **注意**: Docker Compose 环境中,服务名(如 `postgres`, `redis`)作为主机名使用,而不是 `localhost`。

### 3. 构建和运行应用

```bash
# 构建 Docker 镜像
docker build -t meeting_qoder:poc .

# 方式1: 使用 docker-compose 运行完整栈
docker compose up -d

# 方式2: 单独运行应用容器(连接已有服务)
docker run -d \
  --name meeting_qoder_app \
  --network meeting_qoder_network \
  -v $(pwd)/poc/output:/app/poc/output \
  -v $(pwd)/audio:/app/audio \
  --env-file .env \
  meeting_qoder:poc \
  python -m poc.pipeline --audio /app/audio/test.mp3
```

### 4. 数据持久化

Docker Compose 已配置命名卷(named volumes),数据会自动持久化:

- `redis_data` - Redis 数据
- `postgres_data` - PostgreSQL 数据
- `minio_data` - MinIO 对象存储
- `ollama_data` - Ollama 模型文件

查看卷信息:
```bash
docker volume ls
docker volume inspect postgres_data
```

---

## 🔍 第五部分: 监控和维护

### 1. 日志管理

```bash
# 查看所有服务日志
docker compose logs -f

# 查看特定服务日志
docker compose logs -f postgres
docker compose logs -f ollama

# 查看应用容器日志
docker logs -f meeting_qoder_app

# 清理旧日志
docker compose down -v  # ⚠️ 会删除卷数据,谨慎使用
```

### 2. 资源监控

```bash
# 查看容器资源使用
docker stats

# 查看系统资源
htop
df -h
free -h
```

### 3. 备份策略

```bash
# 备份 PostgreSQL 数据库
docker exec meeting_qoder-postgres-1 pg_dump -U admin meeting_qoder > backup_$(date +%Y%m%d).sql

# 备份 MinIO 数据
docker run --rm \
  -v minio_data:/source \
  -v $(pwd)/backups:/backup \
  alpine tar czf /backup/minio_backup_$(date +%Y%m%d).tar.gz -C /source .

# 恢复 PostgreSQL
cat backup_20260617.sql | docker exec -i meeting_qoder-postgres-1 psql -U admin meeting_qoder
```

### 4. 更新和升级

```bash
# 更新 Docker 镜像
docker compose pull
docker compose up -d

# 清理未使用的资源
docker system prune -a
docker volume prune

# 更新系统包
sudo apt update && sudo apt upgrade -y
```

---

## 🚨 故障排查

### 常见问题

#### 1. Docker 权限问题
```bash
# 错误: permission denied while trying to connect to the Docker daemon socket
# 解决: 确保用户已加入 docker 组
sudo usermod -aG docker $USER
newgrp docker
```

#### 2. 端口冲突
```bash
# 检查端口占用
sudo lsof -i :5432
sudo lsof -i :6379

# 修改 docker-compose.yml 中的端口映射
# 例如: "5433:5432" 将宿主机5433映射到容器5432
```

#### 3. 磁盘空间不足
```bash
# 清理 Docker 资源
docker system prune -a --volumes

# 检查大文件
du -sh /var/lib/docker/*
```

#### 4. Ollama 模型加载失败
```bash
# 检查模型是否下载
docker exec meeting_qoder-ollama-1 ollama list

# 重新下载模型
docker exec meeting_qoder-ollama-1 ollama pull qwen2:7b

# 检查内存
docker stats meeting_qoder-ollama-1
```

#### 5. 数据库连接失败
```bash
# 检查 PostgreSQL 是否就绪
docker compose logs postgres | grep "ready"

# 测试连接
docker exec -it meeting_qoder-postgres-1 psql -U admin -d meeting_qoder
```

---

## 📊 性能调优建议

### CPU 服务器优化

由于使用远程 CPU 服务器,建议:

1. **Whisper 模型选择**: 使用 `base` 或 `small` 模型,避免 `large` 模型
2. **Ollama 模型**: 使用 7B 及以下参数量的模型
3. **并发控制**: 限制同时处理的音频文件数量
4. **内存分配**: 为 Docker 容器设置合理的内存限制

```yaml
# docker-compose.yml 中添加资源限制
services:
  ollama:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
```

---

## ✅ 检查清单

部署前确认:

- [ ] Ubuntu 24.04 系统已更新
- [ ] Docker 和 Docker Compose 已安装
- [ ] FFmpeg 已安装(或确认在 Docker 中使用)
- [ ] 防火墙规则已配置
- [ ] 系统内核参数已优化
- [ ] 文件描述符限制已调整
- [ ] 时区已设置为 Asia/Shanghai
- [ ] 项目代码已克隆
- [ ] .env 配置文件已创建并修改
- [ ] Docker 服务已启动 (`docker compose up -d`)
- [ ] Ollama 模型已下载
- [ ] 所有服务健康检查通过
- [ ] 备份策略已配置

---

## 📚 参考资源

- [Docker 官方文档](https://docs.docker.com/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
- [Ubuntu 24.04 文档](https://ubuntu.com/server/docs)
- [Ollama 文档](https://ollama.ai/docs)
- [PostgreSQL 文档](https://www.postgresql.org/docs/)

---

**最后更新**: 2026-06-17  
**适用版本**: meeting_qoder v0.1.0 (POC)
