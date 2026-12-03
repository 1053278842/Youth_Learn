# 页面截图

10 张图都是**真实运行的系统**截的（JDK 17 + Spring Boot 2.6.3 + MySQL 5.7），不是设计稿。
账号 `demo@youthlearn.local`，演示数据 5 个班级 / 50 名成员 / 8 期。

> 图片走 jsDelivr CDN：`raw.githubusercontent.com` 在国内常被解析成 `0.0.0.0`，用相对路径会裂图。
> 原图就在本目录（`docs/screenshots/*.png`），可直接下载。

| # | 截图 | 说明 |
| --- | --- | --- |
| 01 | [登录](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/01-login.png) | 账号填邮箱 |
| 02 | [信息完善](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/02-home.png) | 账号信息 + 5 个组织路径 |
| 03 | [组织成员-管理](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/03-member-table.png) | **核心页**：成员完成率表 + 饼图/折柱图 |
| 04 | [往期学习](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/04-member-last.png) | 8 期达成率 + 4 张周次图表 |
| 05 | [当期学习](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/05-member-current.png) | 学习时段气泡图 + 已学名单 |
| 06 | [组织排名-当期](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/06-org-ranking.png) | TOP 榜 + 涨跌箭头 |
| 07 | [组织排名-范围](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/07-range-ranking.png) | 多期折线 + 动画排名柱状图 |
| 08 | [邮件预设](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/08-email-edit.png) | 提醒邮件模板 |
| 09 | [成员搜索](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/09-member-search.png) | 按姓名模糊搜索 |
| 10 | [个人信息](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/10-profile.png) | 原模板缺映射，本次补上 |

## 核心页大图

![成员表](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/03-member-table.png)

## 怎么复现这些图

见 [usage](usage.md)：起服务 → 用 `demo@youthlearn.local / youth123` 登录 → 按侧边栏点。
演示数据已写进 `db/seed.sql`，期次是相对「本周」生成的，所以「当期学习」页也有内容。