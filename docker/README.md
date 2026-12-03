# Docker 镜像（阿里云 ACR）

镜像地址、环境变量、compose 用法统一写在 [../docs/docker.md](../docs/docker.md)。

本目录内容：

```
docker/
├── Dockerfile           # eclipse-temurin:17-jre + Youth_Learn jar
├── Dockerfile.mysql     # mysql:5.7 + db/schema.sql + db/seed.sql
└── docker-compose.yml   # 一键起 mysql + web（8082）
```

最短路径：

```bash
mvn clean package -DskipTests            # 先出 jar
docker compose -f docker/docker-compose.yml up -d
# http://localhost:8082/login    demo@youthlearn.local / youth123
```

> 两个 Dockerfile 的 `COPY` 路径都相对**仓库根目录**，所以构建命令要在根目录执行：
> `docker build -f docker/Dockerfile -t <tag> .`