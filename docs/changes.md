# 相对原仓库的改动

原仓库 clone 下来可以编译，但**跑不出页面**：数据源指向作者早已下线的公网库、
Python 爬虫依赖已关闭的官网、两条排名 SQL 在 MySQL 5.7 默认 `sql_mode` 下直接报错。
下面是为跑通所做的改动，**业务逻辑没有重写**。

## 1. 配置

| 文件 | 原来 | 现在 |
| --- | --- | --- |
| `application.yml` | 数据源指向 `110.42.155.172`，密码 `xxx` | 本地 `127.0.0.1:13307/youth_learn`（见 `db/docker-compose.yml`） |
| `application.yml` | 无爬虫开关 | 新增 `youth.spider.enabled`，默认 **false** |
| `application.yml` | 邮件 `debug: true` | 关掉，避免日志刷屏（演示不发信） |

## 2. 爬虫开关（离线可跑）

```java
// 新增 factory/NoopPythonSpider.java
@Component("pythonSpider")
@ConditionalOnProperty(prefix = "youth.spider", name = "enabled", havingValue = "false")
public class NoopPythonSpider implements IPythonSpider { /* 只打日志 */ }

// PythonSpiderImpl / StaticScheduleTask 加上
@ConditionalOnProperty(prefix = "youth.spider", name = "enabled", havingValue = "true", matchIfMissing = true)
```

- `PythonSpiderImpl` 会用 `Runtime.exec("python", ...)` 调 `static/python` 下的 5 个脚本，
  它们请求的 `dxx.ahyouth.org.cn` 已经不可用；
- 关闭后：`/User/addOrgPath`、`/Member/addMemberByPath`、`/Stage/updateStage` 都只是打日志，
  数据全部来自 `db/seed.sql`；
- 想把爬虫打开：`youth.spider.enabled=true` + 机器上装 `python` 与 `requests`/`pymysql`。

## 3. SQL 兼容 MySQL 5.7 默认 sql_mode

两条 SQL 的 `GROUP BY` 少了列，在 `only_full_group_by`（5.7 起的默认）下直接
`SQLSyntaxErrorException`，页面 500：

| 文件 | 查询 | 改动 |
| --- | --- | --- |
| `MemberMapper.xml` | `findPathAvgOfGroupCount`（当期/范围排名的数据源） | 内外两层 `GROUP BY` 补上 `path` |
| `OrgRankingMapper.xml` | `selectTotalNumberOfLearnersGroupedByStage`（多期折线） | `GROUP BY` 补 `path` / `name` / `id` |

## 4. 页面小修

| 位置 | 问题 | 处理 |
| --- | --- | --- |
| `index.html:125` | `th:each="path:${...}"` 但下一行用了 `${pathStat.count}` | 改成 `th:each="path,pathStat:${...}"`（原来首屏 500） |
| `MainController` | 模板有 `profile.html`，但没有 `/profile` 映射（404） | 补一行 `@RequestMapping("/profile")` |
| `member-table.html:27` | 引 `cdn.jsdelivr.net` 的 bootstrap-icons，国内经常挂 | 把 CSS + 两个 woff 文件下载到 `static/css`、`static/font`，改成本地引用 |

## 5. 新增的文件

```
db/schema.sql             # 7 张表的建表语句
db/seed.sql               # 演示数据（由 gen_seed.py 生成）
db/gen_seed.py            # 演示数据生成器（期次日期相对「今天」）
db/docker-compose.yml     # 本地起 MySQL 5.7（13307）并自动初始化
docker/Dockerfile         # 运行镜像（eclipse-temurin:17-jre + jar）
docker/docker-compose.yml # 用镜像一键起 mysql + web
docs/*.md                 # 本套文档
docs/screenshots/*.png    # 10 张页面截图
.dockerignore
```

## 6. 刻意保留的问题

这些是原项目的行为，改起来会动业务语义，所以只记录不修：

1. **排名只显示 N−1 个组织**——`OrgRankingServiceImpl.findOrgRanking()` 的冒泡循环边界是 `length-1`；
2. **「组织排名」卡片写死 5600**——模板占位数字，没有绑定；
3. **排名页「数据来源期次」为空**——`OrgRanking.stageName` 未赋值；
4. **当期页「平均参与数 0(次)」**——绑定了本页没传的 model 变量；
5. **登录填用户名 500**——`loadUserByUsername()` 先解引用再判空；
6. **`/memberLast`、`/memberCurrent` 是空壳路由**——侧边栏实际用的是
   `/Stage/getAllStageByUid`、`/MemberEachStage/goMemberCurrent`，两个空壳保留未删。