# Youth_Learn · 青年大学习达成率分析

**把「青年大学习」的排名数据，变成按成员 / 按期次 / 按组织的达成率报表。**

给团支书、团委用的分析系统：拉起一个班或几个班的学习记录，算每个人的完成率、每期的参与人数、
各组织之间的排名和走势。Spring Boot + MyBatis-Plus + Thymeleaf + ECharts/ApexCharts。

![Java](https://img.shields.io/badge/Java-8%2B-orange) ![Spring Boot](https://img.shields.io/badge/Spring%20Boot-2.6.3-6DB33F) ![MySQL](https://img.shields.io/badge/MySQL-5.7-blue) ![Docker](https://img.shields.io/badge/Docker-Aliyun%20ACR-2496ED)

![组织成员-管理](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/03-member-table.png)

↑ 成员表：每人的完成进度条、最后一次学习时间，下面接着完成率饼图和折柱图。

## 这是什么

「青年大学习」每周一期，组织者要在截止前盯住谁还没学。原项目通过 Python 脚本爬官网排名页，
把「谁、哪一期、什么时候学的」落到 MySQL，再用这套页面做统计：

1. 一个账号可以管 **多个班级/支部**（组织路径），随时切换；
2. 按 **成员 / 期次 / 组织** 三个维度算达成率，出名单、出图表；
3. 支持按期次看「当期谁还没学」，并给未学习的人发提醒邮件。

## 能干什么

- **一眼看出谁没学** —— 成员表按完成率排序，进度条 + 最后一次学习时间，红黄绿一目了然
- **按期次回看** —— 往期分析给出每期的参与人数与达成率，还能点进单期看名单
- **当期名单** —— 「已学习 / 未学习」两个标签页，未学习的可以直接发提醒邮件
- **组织排名** —— 多个班级之间按达成率排名，带环比涨跌箭头
- **多期走势** —— 折线图看每个班近 8 期的达成率曲线，还有会动的排名柱状图

## Quick Start

```bash
git clone https://github.com/1053278842/Youth_Learn.git
cd Youth_Learn
docker compose -f docker/docker-compose.yml up -d
# 等约 40 秒（首次要建表灌数据），打开：
#   http://localhost:8082/login     demo@youthlearn.local / youth123
```

主截图里的 5 个班级、50 名成员、8 期数据都是演示数据，脚本见 [`db/gen_seed.py`](db/gen_seed.py)。
镜像地址与可配项见 [docs/docker.md](docs/docker.md)。

## 用起来是什么样

| 步骤 | 做什么 | 页面 |
| --- | --- | --- |
| 1 | 登录（**用邮箱**，不是用户名） | `/login` |
| 2 | 看/切换当前管理的组织路径（班级） | `/index` |
| 3 | 成员表：完成率、最后一次学习时间、拉取成员 | `/memberTable` |
| 4 | 当期 / 往期：名单 + 散点、饼图、折柱图 | `/MemberEachStage/goMemberCurrent`、`/Stage/getAllStageByUid` |
| 5 | 组织排名（当期 TOP、多期范围） | `/OrgRanking/OneStage`、`/orgRankingRange` |

每一步的截图与说明：[docs/usage.md](docs/usage.md)。

## 怎么实现的

```mermaid
flowchart LR
    A["Python 爬虫<br/>static/python/*.py"] -->|"官网排名页 JSON"| B[("MySQL<br/>7 张表")]
    W["Spring Boot<br/>Thymeleaf 页面"] -->|"MyBatis-Plus / XML SQL"| B
    W --> C["ECharts / ApexCharts<br/>饼图·折线·热力"]
    B --> R["达成率 = 学习人数 / 组织人数"]
    R --> W
```

- **数据采集**：原项目用 `Runtime.exec("python", ...)` 调 5 个脚本抓 `dxx.ahyouth.org.cn`；官网已下线，
  本仓库默认关闭爬虫（`youth.spider.enabled=false`），改由 `db/seed.sql` 提供演示数据
- **统计**：核心是「成员 × 期次」的 `t_member_each_stage` 表，缺行即未学；达成率 = 学习人数 / 组织人数，
  排名用冒泡排序，趋势 = 上一期名次 − 本期名次
- **展示**：页面全部是 Thymeleaf 服务端渲染 + 局部 AJAX 片段（`member-table::page_member_table`），
  图表由 ECharts（排名/热力）和 ApexCharts（饼图/折柱）混合渲染

数据模型、算法细节见 [docs/architecture.md](docs/architecture.md)。

## 部署方式

| 方式 | 命令 | 适用 |
| --- | --- | --- |
| Docker Compose（推荐） | `docker compose -f docker/docker-compose.yml up -d` | 演示 / 只想看效果 |
| 源码运行 | `mvn package && java -jar target/Youth_Learn-0.0.1-SNAPSHOT.jar` | 已有 JDK 17 |
| 自备 MySQL | 改 `application.yml` 的数据源，跑 `db/schema.sql` + `db/seed.sql` | 接自己的库 |

## 文档

| 文档 | 内容 |
| --- | --- |
| [getting-started](docs/getting-started.md) | 环境要求、起数据库、构建、运行、账号 |
| [usage](docs/usage.md) | 5 个页面的用法与截图 |
| [architecture](docs/architecture.md) | 技术栈、目录结构、数据模型、统计与爬虫原理 |
| [database](docs/database.md) | 7 张表结构、字段含义、常用 SQL |
| [api](docs/api.md) | 控制器与接口一览 |
| [changes](docs/changes.md) | 为跑通所做的改动（爬虫开关、SQL 兼容、静态资源本地化…） |
| [troubleshooting](docs/troubleshooting.md) | 常见问题（登录、当期为空、邮件、时区…） |
| [docker](docs/docker.md) | 镜像地址、compose、环境变量 |
| [screenshots](docs/screenshots.md) | 10 张截图索引 |

## 说明

- 演示数据里的姓名、班级、学习记录都是编的；原始代码版权归[原作者](https://github.com/1053278842/Youth_Learn)
- 截图来自真实运行（JDK 17 + Spring Boot 2.6.3 + MySQL 5.7），不是设计稿
- 「组织排名」卡片里的 5600 是原模板的占位数字，没有绑定数据；排名页只展示前 N−1 个组织（原代码的循环边界）

<details>
<summary>English</summary>

A dashboard for tracking completion of the weekly "Youth Study" (青年大学习) program in Chinese universities.
It stores who studied which episode and when, then computes per-member, per-episode and per-organization
completion rates with charts (ECharts/ApexCharts). Spring Boot 2.6 + MyBatis-Plus + Thymeleaf + MySQL 5.7.

```bash
docker compose -f docker/docker-compose.yml up -d   # → http://localhost:8082/login
```

Login with `demo@youthlearn.local / youth123` (the username field takes an **email**).
The original Python scrapers are disabled by default; demo data ships in `db/seed.sql`.

</details>