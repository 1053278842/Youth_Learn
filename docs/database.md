# 数据库表结构

库名 `youth_learn`，7 张表。建表语句见 [`../db/schema.sql`](../db/schema.sql)。

| 表 | 作用 | 关键字段 |
| --- | --- | --- |
| `t_user` | 账号 | `email`（**登录用**）、`password`（BCrypt）、`role` |
| `t_org_path` | 账号管理的组织路径 | `user_id`、`org_path`（`a\|b\|c`）、`max_member_number` |
| `t_member` | 成员 | `name`、`email`、`path`（`['a','b']` JSON 串）、`path_id`、`parent_user_id`、`isDelete` |
| `t_stage` | 期次 | `name`（展示名）、`stage`（接口标识）、`stage_date` |
| `t_member_each_stage` | 每人每期学习记录 | `member_id`、`stage_id`、`user_id`、`timestamp`（学习时间） |
| `t_org` / `t_org_top` | 注册页的组织联动数据 | `name`、`path`、`parent_id` |
| `t_user_email` | 提醒邮件模板 | `user_id`、`title`、`content`、`auto_remind*` |

## 两个「路径」格式，别混

| 字段 | 格式 | 谁在用 |
| --- | --- | --- |
| `t_org_path.org_path` | `直属高校\|合肥学院\|人工智能与大数据学院\|2018级软件工程1班` | 侧边栏展示、爬虫拼 URL 参数 |
| `t_member.path` | `['直属高校','合肥学院','人工智能与大数据学院','2018级软件工程1班']` | 排名页 `ExtractLastOrgNameFromArrayStr()` 取最后一段当简称 |

写数据时两个都要维护：`org_path` 用竖线分隔，`member.path` 用带引号的 JSON 数组字符串。

## t_member_each_stage 的三个要点

1. **唯一键 `(member_id, stage_id)`**：批量插入用的是 `on duplicate key update`，没有唯一键会插重；
2. **没有行 = 未学习**：查「未学习名单」是 `t_member` 左连接本表再取 `NULL`；
3. **`timestamp` 决定热力图**：当期页按时段 × 星期聚合，所以时间戳要落在合理的工作时段，
   写成 `1900-01-01`（爬虫的兜底值）会让热力图全部堆在 0 点。

## 常用 SQL

```sql
-- 某成员参与了几期（成员表里的 times）
select count(*) from t_member_each_stage where member_id = 1;

-- 某期各组织的学习人数（排名的基础数据）
select m.path_id, count(*) learners
from t_member_each_stage s join t_member m on m.id = s.member_id
where s.stage_id = 8 and m.parent_user_id = 1 and m.isDelete = 0
group by m.path_id;

-- 某期未学习的人（当期页「未学习」标签）
select * from t_member m
where m.parent_user_id = 1 and m.path_id = 1 and m.isDelete = 0
  and m.id not in (select member_id from t_member_each_stage where stage_id = 8);
```

## 演示数据怎么来的

`db/gen_seed.py` 生成：1 个账号、5 个班级（达成率 95% / 85% / 72% / 58% / 45%）、每班 10 人、
最近 8 周 8 期、共 285 条学习记录。

**期次日期是相对「今天」的**（第 8 期 = 本周），因为 `StageServiceImpl.findNewestStage()` 只在
「本周一~本周日」之间找期次；写死历史日期会让「当期学习」页永远空着。
重新生成：`python db/gen_seed.py > db/seed.sql`。