# 五个页面怎么用

> 图片走 jsDelivr CDN（GitHub 的 `raw.githubusercontent.com` 在国内常被解析成 `0.0.0.0`），
> 原图在 [`screenshots/`](screenshots) 目录里。

## 1. 登录

![登录](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/01-login.png)

`admin` 还是邮箱？——**填邮箱**。`UserAuthService.loadUserByUsername()` 里是按 `t_user.email` 查的，
填用户名会直接 500（原代码没有判空）。

## 2. 信息完善（首页）

![首页](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/02-home.png)

左边是账号信息，右边列出该账号管理的所有**组织路径**（一个班/支部一条），可以删、可以加。
点侧边栏顶部的组织名可以切换当前路径——所有统计都以「当前路径」为准。

## 3. 组织成员-管理

![成员表](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/03-member-table.png)

- 四张卡片：组织人数、平均次数、有效总期次、组织排名（最后一个原模板是写死的 5600）
- 表格按完成率排序，进度条 = 该成员参与期次 / 有效期次
- 「曲线」按钮打开该成员的学习曲线（散点 + 热力图），数据来自 `/MemberEachStage/getOneMemberEachStatus`
- 「Add Member」会调用爬虫补人，爬虫关闭时只会打日志
- 底部两张图：完成率饼图、完成率折柱图

## 4. 当期学习

![当期](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/05-member-current.png)

- 气泡散点图：横轴是时段（0-4 点、4-8 点……），纵轴是星期，点的大小 = 该时段学习人数
- 「已学习 / 未学习」两个标签页，未学习的人可以直接发提醒邮件
- **注意**：这一页只在「本周存在期次」时才有数据——`findNewestStage()` 找的是本周一~周日的期次，
  演示数据的第 8 期就是按「本周」生成的

## 5. 往期学习

![往期](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/04-member-last.png)

- 表格列出每一期的达成率和参与人数，点「详细成员」看单期名单
- 下面四张图：每期参与折柱图、周次玫瑰图、周次堆叠面积图、周次占比堆叠条形图
- 达成率条的形状由 `times / 有效期次` 决定，所以数据稀疏时会显得很满

## 6. 组织排名

![当期排名](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/06-org-ranking.png)

当期达成率 TOP 榜，带环比涨跌箭头（▲/▼ = 名次变化）。

![范围排名](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/07-range-ranking.png)

范围排名页给的是「最近 N 期」的汇总：排名表 + 多期折线 + 会动的排名柱状图（点「重启动画」）。

> 排名表只显示 **N−1** 个组织：`OrgRankingServiceImpl.findOrgRanking()` 的冒泡循环写的是
> `i < length - 1`，最后一个组织被丢掉了。这是原代码的行为，本次没有改。

## 7. 其它页面

| 页面 | 地址 | 说明 |
| --- | --- | --- |
| 邮件预设 | `/emailEdit` | 改提醒邮件的标题/正文/发件人 |
| 成员搜索 | `/orgMemberSearch` | 跨班级按姓名模糊搜索成员 |
| 个人信息 | `/profile` | 模板本就有，原项目缺映射，本次补了一行 `@RequestMapping("/profile")` |

![成员搜索](https://gcore.jsdelivr.net/gh/1053278842/Youth_Learn@master/docs/screenshots/09-member-search.png)