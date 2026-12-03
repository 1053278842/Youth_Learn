# Docker 镜像（阿里云 ACR）

两个镜像已发布在阿里云个人版仓库（命名空间 `liunidie`，上海地域）：

| 镜像 | 内容 | 大小 |
| --- | --- | --- |
| `liunidie/youth-learn-web:1.0.0` | JDK 17 运行环境 + 可执行 jar | ≈333 MB |
| `liunidie/youth-learn-mysql:1.0.0` | MySQL 5.7 + `schema.sql` + `seed.sql`（首次启动自动建表灌数据） | ≈501 MB |

完整地址：

```
crpi-jjrtzj5uuz1ioat1.cn-shanghai.personal.cr.aliyuncs.com/liunidie/youth-learn-web:1.0.0
crpi-jjrtzj5uuz1ioat1.cn-shanghai.personal.cr.aliyuncs.com/liunidie/youth-learn-mysql:1.0.0
```

## 最快启动：docker compose

```bash
git clone https://github.com/1053278842/Youth_Learn.git
cd Youth_Learn
docker compose -f docker/docker-compose.yml up -d
```

浏览器打开 <http://localhost:8082/login>，账号 `demo@youthlearn.local` / `youth123`。
首次启动会等 MySQL 初始化完（约 20~40 秒）再拉起应用。

常用命令：

```bash
docker compose -f docker/docker-compose.yml ps
docker compose -f docker/docker-compose.yml logs -f web
docker compose -f docker/docker-compose.yml down      # 停止，数据保留
docker compose -f docker/docker-compose.yml down -v   # 连数据一起删，下次重新灌演示数据
```

## 或者手动 docker run

```bash
REG=crpi-jjrtzj5uuz1ioat1.cn-shanghai.personal.cr.aliyuncs.com/liunidie

docker network create youthlearn

docker run -d --name youthlearn-mysql --network youthlearn \
  -e MYSQL_ROOT_PASSWORD=youthlearn \
  -v youthlearn-mysql-data:/var/lib/mysql \
  $REG/youth-learn-mysql:1.0.0

docker run -d --name youthlearn-web --network youthlearn \
  -e "SPRING_DATASOURCE_URL=jdbc:mysql://youthlearn-mysql:3306/youth_learn?useUnicode=true&characterEncoding=utf8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true" \
  -e SPRING_DATASOURCE_USERNAME=root \
  -e SPRING_DATASOURCE_PASSWORD=youthlearn \
  -p 8082:8082 \
  $REG/youth-learn-web:1.0.0
```

## 环境变量（web 镜像）

镜像里没有改任何配置文件——全部用 Spring Boot 的 relaxed binding 从环境变量覆盖：

| 变量 | 对应配置 | 说明 |
| --- | --- | --- |
| `SPRING_DATASOURCE_URL` | `spring.datasource.url` | 默认指向 `127.0.0.1:13307`，容器里必须改成 mysql 服务名 |
| `SPRING_DATASOURCE_USERNAME` | `.username` | |
| `SPRING_DATASOURCE_PASSWORD` | `.password` | |
| `YOUTH_SPIDER_ENABLED` | `youth.spider.enabled` | 默认 `false`；设 `true` 且装了 python 才会跑爬虫 |
| `JAVA_OPTS` | — | 默认 `-Duser.timezone=Asia/Shanghai -Dfile.encoding=UTF-8 -Xms256m -Xmx512m` |
| `TZ` | — | `Asia/Shanghai` |

> 库名必须是 `youth_learn`：`MemberMapper.xml` 里有 `` `youth_learn`.`t_member` `` 这种带库名的子查询。

## 自己重新构建 / 推送

```bash
mvn clean package -DskipTests          # 先出 jar

REG=crpi-jjrtzj5uuz1ioat1.cn-shanghai.personal.cr.aliyuncs.com/liunidie
docker build -f docker/Dockerfile        -t $REG/youth-learn-web:1.0.0   .
docker build -f docker/Dockerfile.mysql  -t $REG/youth-learn-mysql:1.0.0 .

docker login crpi-jjrtzj5uuz1ioat1.cn-shanghai.personal.cr.aliyuncs.com
docker push $REG/youth-learn-web:1.0.0
docker push $REG/youth-learn-mysql:1.0.0
```

## 使用注意

- **数据持久化**：MySQL 数据在 `/var/lib/mysql` 卷里；删卷 = 重新导入演示数据（期次会按「本周」重新生成）；
- **端口**：容器内固定 8082，宿主机映射随意（`-p 18082:8082` 也行）；
- **爬虫**：镜像里没有 python，也连不上官网，所以默认关闭；页面所有数据来自 `db/seed.sql`；
- **邮件**：镜像里 SMTP 仍是作者的占位配置，发信会失败，不影响浏览；
- 仅适合演示 / 内网，正式环境请在前面加反向代理并改掉默认密码。