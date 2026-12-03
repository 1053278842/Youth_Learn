# 常见问题

## 登录一直失败 / 提交后 500

登录框填的是 **邮箱**（`t_user.email`），不是 `username`。演示账号 `demo@youthlearn.local` / `youth123`。
填用户名会让 `loadUserByUsername()` 在判空前就解引用，直接 500。

## 启动即报 Cannot connect to MySQL / Communications link failure

`application.yml` 默认连 `127.0.0.1:13307`。要么先 `cd db && docker compose up -d`，
要么把数据源改成自己的库（见 [getting-started](getting-started.md)）。

## 「当期学习」页面是空的

`StageServiceImpl.findNewestStage()` 找的是 **stage_date 落在本周一~本周日之间** 的期次
（原项目的逻辑：不在学期中就没有「当期」）。`db/seed.sql` 的第 8 期是按「本周」生成的，
所以用演示数据时这一页有内容；自己造的期次如果都是历史日期，这一页就会空。

## 排名页只有 4 个组织（有 5 个班）

原代码的冒泡循环边界写的是 `i < length - 1`，最后一个组织被丢掉。要改就把
`OrgRankingServiceImpl.findOrgRanking()` 的循环条件改成 `i < length`。

## 建表/查询报 `only_full_group_by`

原仓库在线上库上跑的 `sql_mode` 关了这个检查。本仓库已经把两条 SQL 的 `GROUP BY` 补全
（见 [changes](changes.md)），如果还报，检查是否有别的自定义 SQL。

## 爬虫相关接口报错 / 日志里没有任何抓取

默认 `youth.spider.enabled=false`，`PythonSpiderImpl` 不会被注册，换成了 `NoopPythonSpider`，
接口只打日志。要恢复抓取：设 `youth.spider.enabled=true`，并保证：
- 机器上有 `python`（脚本用 `python xxx.py` 调起）；
- 装了 `requests`、`pymysql`；
- 能访问 `dxx.ahyouth.org.cn`（**该站点已不可用，恢复意义不大**）。

## 邮件发不出去

`application.yml` 里是作者自己的 QQ 邮箱和占位密码 `xxx`。要真发信改成自己的 SMTP 授权码；
演示环境里所有发信入口都会抛异常，不影响页面浏览。

## 图表空白

页面图表是前端库渲染的，检查浏览器控制台：
- 首屏 `$ is not defined`：jQuery 在外链 CDN（已被移除），现在全部本地文件；
- `start is not defined`：范围排名页自己的 JS 变量名与全局冲突，图表仍会渲染。

## 端口 8082 被占用

改 `application.yml` 的 `server.port`，或 Docker 用 `-p 18082:8082`。

## 数据集想恢复成初始状态

```bash
docker compose -f docker/docker-compose.yml down -v && docker compose -f docker/docker-compose.yml up -d
```

删卷 = 下次启动重新执行 `schema.sql` + `seed.sql`（期次会重新按「本周」生成）。