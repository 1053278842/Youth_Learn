# 架构与原理

## 技术栈

| 层 | 技术 |
| --- | --- |
| 表现层 | Thymeleaf 模板 + 原生 JS + ECharts（排名/热力）+ ApexCharts（饼图/折柱） |
| 控制层 | Spring MVC（Spring Boot 2.6.3 内嵌 Tomcat 9） |
| 认证 | Spring Security 表单登录，账号按 `t_user.email` 查，BCrypt 存密码 |
| 业务层 | Service + `@Transactional`，MyBatis-Plus 3.3.1 与手写 XML SQL 混用 |
| 数据层 | MySQL 5.7，7 张表，HikariCP 连接池 |
| 采集 | Python 脚本（`src/main/resources/static/python/*.py`）+ `Runtime.exec` |

## 目录结构

```
Youth_Learn/
├── pom.xml
├── src/main/java/com/ll/youthlearn/
│   ├── config/        SecurityConfiguration（登录/放行）、StaticScheduleTask（定时爬取+邮件）、WebMvcConfig
│   ├── controller/    Main / Member / MemberEachStage / Org / OrgRanking / Stage / User / UserEmail
│   ├── entity/        User、OrgPath、Member、MemberEachStage、Stage、Org、OrgTop、UserEmail、OrgRanking
│   ├── mapper/        MyBatis-Plus BaseMapper + 4 个 XML
│   ├── service/       接口与实现（OrgRankingServiceImpl 里是排名算法）
│   ├── factory/       IPythonSpider + PythonSpiderImpl（真实爬虫）+ NoopPythonSpider（演示替身）
│   └── utils/         DateUtils（周一起始日）、PythonUtils、SpiderUtils、UrlRegularUtils
├── src/main/resources/
│   ├── application.yml
│   ├── mapper/*.xml   4 个手写 SQL
│   ├── static/        css / js / picture / python（爬虫脚本）
│   └── templates/     10 个 Thymeleaf 页面
├── db/                schema.sql、seed.sql、gen_seed.py、docker-compose.yml
├── docker/            Dockerfile、docker-compose.yml
└── docs/              本文档与截图
```

## 数据模型

```
t_user 1 ──< t_org_path（一个账号管多个组织路径）
  │                 │
  │                 └──< t_member（成员，path_id 指向 org_path）
  │                              │
  └──< t_member_each_stage >─────┘        t_stage（期次）
                 │                          │
                 └────── stage_id ──────────┘
t_user_email（提醒邮件模板）      t_org / t_org_top（注册页联动）
```

关键设计：**「有没有学」不存状态，只存记录**。`t_member_each_stage` 里有一行 = 某人某期学过；
没有行 = 没学。所以「未学习名单」是拿成员表左连接记录表再取空集算出来的。

## 1. 数据采集（原设计，默认关闭）

```
StaticScheduleTask @Scheduled(cron="0 0 0/4 ? * ?")
  └─ pythonSpider.saveAllStage()
       └─ Runtime.exec("python", GetAllStageToMySQL_Spider.py)
            └─ GET dxx.ahyouth.org.cn/api/peopleRankList → 写入 t_stage
  └─ 对每个 org_path：拼 URL（level1..levelN）→ 抓 JSON
       └─ 成员不在 t_member 里就直接 insert；学习记录批量 insert … on duplicate key update
```

- 期次表 `t_stage` 由官网 `peopleRankList` 返回，`stage` 字段就是接口用的 `table_name`；
- `t_member_each_stage.timestamp` 取官网返回的 `addtime`，为 null 时写 `1900-01-01`；
- 另有每日 14:00 的任务，按「当期开始不到 1 天」和「已过 5 天」两个条件给未学习的人发提醒邮件。

官网 `dxx.ahyouth.org.cn` 已不可用，所以本仓库默认 `youth.spider.enabled=false`：
`PythonSpiderImpl` 不注册，换成 `NoopPythonSpider`（只打日志），定时任务也不注册，
数据完全来自 `db/seed.sql`。要把爬虫打开就设回 true，并保证机器上有 `python` 和
`requests / pymysql`。

## 2. 达成率与排名

```java
// OrgRankingServiceImpl.findOrgRanking()
memberCountMap = 每个 path 的成员总数              // findCountOfGroupByPath
mList          = 指定期次范围内，每个 path 的记录数  // findPathAvgOfGroupCount
达成率 = mList.count / memberCountMap[pathId]
排名   = 按达成率冒泡排序（相等时 pathId 小的在前）
趋势   = 上一期名次 − 本期名次
```

- 「当期排名」= 取最近 1 期（`startIndex=0, endStage=1`）；
- 「范围排名」= 取最近 N 期的**平均值**再排序；
- 多期折线：`getEchartsLineRankingDate()` 把「期次 → 下标」和「pathId → 各期达成率数组」两个映射
  拼成 ECharts dataset，首行是表头。

## 3. 页面渲染

- 全部是 Thymeleaf 服务端渲染，`th:include` 复用 `fixed-module.html` 的 header/aside/footer；
- 成员表是「骨架 + AJAX 片段」：`/Member/getMembersJson` 返回 `member-table::page_member_table` 片段，
  前端 `$(data).html()` 塞进 `#page_member_table`；
- 图表全部在前端初始化：ECharts 画排名柱状图/热力图/散点，ApexCharts 画饼图、折柱图、堆叠图。

## 4. 已知的边界行为（保留原样）

| 现象 | 原因 |
| --- | --- |
| 排名页只显示 N−1 个组织 | 冒泡循环 `i < length - 1` |
| 「组织排名」卡片是 5600 | 模板里写死的占位数字，没有绑定 |
| 排名页「数据来源期次」为空 | `OrgRanking.stageName` 在 `findOrgRanking()` 里没有赋值 |
| 当期页「平均参与数 0(次)」 | 该卡片绑的是另一个 model 变量，本页没有传 |
| 登录填用户名会 500 | `loadUserByUsername()` 先 `user.setPaths(...)` 再判空 |