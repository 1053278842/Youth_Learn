# 从零跑起来

镜像启动见 [docker.md](docker.md)。这里是没有 Docker 时的完整步骤。

## 环境要求

| 组件 | 版本 | 说明 |
| --- | --- | --- |
| JDK | 8 / 11 / 17 | 本次复现用 **JDK 17.0.11**，编译目标 1.8 |
| Maven | 3.6+ | 本次用 3.8.5 |
| MySQL | 5.7 / 8.0 | 5.7 最省事；8.0 注意 `only_full_group_by`（已在 SQL 里修好） |
| Docker | 可选 | 只为起 MySQL；本机已有 MySQL 可跳过 |

## 1. 起数据库

```bash
cd db
docker compose up -d          # 宿主机 13307 端口，账号 root / youthlearn
```

容器首次启动会自动执行 `schema.sql` + `seed.sql`，所以起来就有 5 个班级 / 50 名成员 / 8 期数据。

不用 Docker 就自己建库再导入：

```sql
CREATE DATABASE youth_learn DEFAULT CHARACTER SET utf8mb4;
```

```bash
mysql -uroot -p < db/schema.sql
mysql -uroot -p < db/seed.sql
```

连接配置在 [`src/main/resources/application.yml`](../src/main/resources/application.yml)：

```yaml
spring:
  datasource:
    url: jdbc:mysql://127.0.0.1:13307/youth_learn?useUnicode=true&characterEncoding=utf8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
    username: root
    password: youthlearn
```

> 库名必须是 `youth_learn`：`MemberMapper.xml` 里有 `` `youth_learn`.`t_member` `` 这种带库名的子查询。

## 2. 构建

```bash
mvn clean package -DskipTests
```

产物：`target/Youth_Learn-0.0.1-SNAPSHOT.jar`（约 37 MB，内嵌 Tomcat）。

内网 `settings.xml` 指向不可用私服时，加镜像配置：

```bash
mvn -s my-settings.xml -gs my-settings.xml clean package -DskipTests
```

## 3. 运行

```bash
java -jar target/Youth_Learn-0.0.1-SNAPSHOT.jar
# 或 mvn spring-boot:run
```

启动成功会看到 `Tomcat started on port(s): 8082`，日志里还有
`爬虫已关闭（youth.spider.enabled=false），使用数据库中的演示数据`。

端口在 `application.yml` 的 `server.port`，默认 **8082**。

## 4. 登录

| 项 | 值 |
| --- | --- |
| 地址 | `http://localhost:8082/login` |
| 账号 | `demo@youthlearn.local`（**登录框要填邮箱**，不是 username） |
| 密码 | `youth123` |

密码在库里是 BCrypt 密文；`/User/Register` 注册的新账号会自动加密并建一份邮件模板。

## 5. 验证

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8082/login          # 期望 200
docker exec youthlearn-mysql mysql -uroot -pyouthlearn \
  -e "select count(*) from youth_learn.t_stage;"                              # 期望 8
```

页面能不能出数据，按 [usage](usage.md) 走一遍。