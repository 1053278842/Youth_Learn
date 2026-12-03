# 接口一览

页面是 Thymeleaf 渲染，数据接口分三类：**页面（返回视图）**、**片段（返回 HTML 片段给 AJAX）**、
**JSON（返回数据给图表）**。除登录/注册/静态资源外都要登录。

## 页面

| 路径 | 模板 | 说明 |
| --- | --- | --- |
| `/login` | login | 登录页（`POST /login` 走 Spring Security） |
| `/register` | register | 注册页（`POST /User/Register`） |
| `/index` | index | 信息完善：账号 + 组织路径管理 |
| `/memberTable` | member-table | 成员表骨架（表格由 AJAX 片段填充） |
| `/MemberEachStage/goMemberCurrent` | member-current | **当期学习**（有数据，侧边栏用这个） |
| `/Stage/getAllStageByUid` | member-last | **往期学习**（有数据，侧边栏用这个） |
| `/OrgRanking/OneStage` | org-ranking-list | 当期排名 |
| `/orgRankingRange` | org-ranking-range-list | 范围排名 |
| `/emailEdit` | email-edit | 邮件模板 |
| `/orgMemberSearch` | org-member-search | 成员搜索 |
| `/profile` | profile | 个人信息（本次补的映射） |
| `/memberLast`、`/memberCurrent` | member-last / member-current | 历史遗留的空壳路由，**没有模型数据**，别用 |

## 片段 / JSON

| 方法 | 路径 | 返回 | 说明 |
| --- | --- | --- | --- |
| POST | `/Member/getMembersJson` | HTML 片段 | 成员表 `member-table::page_member_table`，参数 `userId`、`isAsc` |
| GET | `/Member/searchByFuzzyName` | JSON | 按姓名模糊搜索，参数 `fuzzy_name` |
| GET | `/MemberEachStage/getOneMemberEachStatus` | JSON | 某成员各期学习状态（曲线图），参数 `memberId` |
| GET | `/OrgRanking/RangeRanking` | JSON | 范围排名，参数 `startIndex`、`stageCountNums` |
| GET | `/OrgRanking/getEchartsLineData` | JSON | 多期折线 dataset，参数 `maxStageNums` |
| GET | `/Stage/getStageByLimitNum` | JSON | 最近 N 个期次，参数 `num` |
| GET | `/User/switchPath` | 文本 | 切换当前组织路径，参数 `id` |

## 写操作

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/User/Register` | 注册（自动 BCrypt + 建邮件模板） |
| GET/POST | `/User/addOrgPath` | 新增组织路径（会触发爬虫补成员，关闭后只记日志） |
| GET | `/User/delById` | 删除组织路径 |
| POST | `/Member/updateMemberById` | 改成员邮箱 |
| POST | `/Member/delMemberById` / `/Member/ResumeMemberById` | 逻辑删除 / 恢复成员 |
| POST | `/Member/addMemberManual` | 手工添加成员 |
| POST | `/Member/addMemberByPath` | 按路径抓取成员（爬虫） |
| POST | `/Member/sendRemindEmailToMember` | 给单个成员发提醒邮件（需真实 SMTP） |
| POST | `/MemberEachStage/addMemberEachStage` | 补学习记录（爬虫） |
| POST | `/Stage/updateStage` | 更新期次（爬虫，匿名可访问） |
| POST | `/user-email/updateEmailInfo` | 改邮件模板 |

## 免登录白名单

`SecurityConfiguration` 里放行了：`/register`、`/login`、`/Stage/updateStage`、`/Org/getTopOrgList`、
`/Org/getOrgsAllStage`、`/User/Register`、`/logout`、`/Org/checkOrgAvailable`、`/static/**`。
其余 `anyRequest().authenticated()`。