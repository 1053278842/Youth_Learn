# -*- coding: utf-8 -*-
"""生成 Youth_Learn 的演示数据（db/seed.sql）。

原项目的数据靠 Python 爬虫从「青年大学习」官网抓取，离线跑不起来；
这里用固定种子造一份结构完全一致的数据。

关键点：**期次日期是相对「今天」的**（最近 8 周，每周一期，最后一期落在本周）。
因为 `StageServiceImpl.findNewestStage()` 只在「本周一~本周日」之间找期次，
写死历史日期会让「当期学习」页面永远是空的。

用法：python gen_seed.py > seed.sql
"""
import random
import sys

USER_ID = 1
# 账号：email 登录，密码 youth123（BCrypt）
USER = dict(username="刘龙", email="demo@youthlearn.local",
            password="$2a$10$5AzkTArXiYCd7ZqPuT4Bs.NjX4EMcRyD7.lYjegwnRbo/oXK32YjC")

COLLEGE = ["直属高校", "合肥学院", "人工智能与大数据学院"]
# 5 个班级，达成率从高到低，让排名页有区分度和趋势
CLASSES = [
    ("2018级软件工程1班", 0.95),
    ("2019级软件工程1班", 0.85),
    ("2020级软件工程1班", 0.72),
    ("2021级软件工程1班", 0.58),
    ("2022级软件工程1班", 0.45),
]
MEMBERS_PER_CLASS = 10
STAGE_COUNT = 8

NAMES = ["张伟", "王芳", "李娜", "刘洋", "陈静", "杨帆", "赵磊", "黄敏", "周涛", "吴宁",
         "徐亮", "孙悦", "马超", "朱琳", "胡军", "郭晶", "何平", "高雅", "林峰", "罗兰",
         "郑凯", "梁静", "谢东", "唐宁", "许强", "邓超", "冯雪", "曹阳", "彭博", "董洁",
         "袁泉", "蒋雯", "蔡明", "余波", "潘婷", "杜甫", "戴维", "夏雨", "钟离", "汪洋",
         "田甜", "任飞", "姜涛", "范冰", "方圆", "石磊", "姚明", "谭松", "廖凡", "邹雨"]


def q(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"


def stage_day(k):
    """第 k 期（1..8）对应的周一：第 8 期 = 本周，往前每周一期。"""
    return "DATE_SUB(CURDATE(), INTERVAL %d DAY)" % (7 * (STAGE_COUNT - k))


def main():
    random.seed(20220425)
    out = []
    w = out.append

    w("-- ============================================================")
    w("--  Youth_Learn 演示数据（1 个账号 / 5 个班级 / 50 名成员 / 8 期）")
    w("--  账号：demo@youthlearn.local  密码：youth123")
    w("--  期次日期相对「今天」生成（最近 8 周），保证「当期学习」页有数据")
    w("--  由 db/gen_seed.py 生成")
    w("-- ============================================================")
    w("")
    w("USE `youth_learn`;")
    w("SET NAMES utf8mb4;")
    w("")
    w("-- 账号")
    w("INSERT INTO `t_user` (`id`, `username`, `email`, `password`, `role`) VALUES")
    w("  (%d, %s, %s, %s, 'user');" % (USER_ID, q(USER["username"]), q(USER["email"]), q(USER["password"])))
    w("")

    # 组织路径
    w("-- 组织路径：一个账号管理 5 个班级")
    rows = []
    for idx, (cls, _rate) in enumerate(CLASSES, start=1):
        rows.append("  (%d, %d, %s, %d)" % (idx, USER_ID, q("|".join(COLLEGE + [cls])), MEMBERS_PER_CLASS))
    w("INSERT INTO `t_org_path` (`id`, `user_id`, `org_path`, `max_member_number`) VALUES")
    w(",\n".join(rows) + ";")
    w("")

    # 成员
    w("-- 成员：每个班 %d 人" % MEMBERS_PER_CLASS)
    member_rows = []
    members = []  # (id, path_id, rate)
    mid = 0
    ni = 0
    for path_id, (cls, rate) in enumerate(CLASSES, start=1):
        json_path = "[" + ",".join(q(x) for x in COLLEGE + [cls]) + "]"
        for _ in range(MEMBERS_PER_CLASS):
            mid += 1
            name = NAMES[ni % len(NAMES)]
            ni += 1
            email = "member%02d@youthlearn.local" % mid
            member_rows.append(
                "  (%d, %s, %s, %s, %d, %d, 0)"
                % (mid, q(name), q(email), q(json_path), path_id, USER_ID))
            members.append((mid, path_id, rate))
    w("INSERT INTO `t_member` (`id`, `name`, `email`, `path`, `path_id`, `parent_user_id`, `isDelete`) VALUES")
    w(",\n".join(member_rows) + ";")
    w("")

    # 期次
    w("-- 期次：最近 %d 周，每周一期，最后一期落在本周" % STAGE_COUNT)
    stage_rows = []
    for k in range(1, STAGE_COUNT + 1):
        d = stage_day(k)
        name = "CONCAT(YEAR(%s),'年第%d期')" % (d, k)
        stage = "DATE_FORMAT(%s,'%%Y-%%m-%%d')" % d
        stage_rows.append("  (%d, %s, %s, TIMESTAMP(%s))" % (k, name, stage, d))
    w("INSERT INTO `t_stage` (`id`, `name`, `stage`, `stage_date`) VALUES")
    w(",\n".join(stage_rows) + ";")
    w("")

    # 学习记录
    w("-- 每人每期学习记录：按班级达成率抽样，时间落在该期所在周内（决定热力图的时段分布）")
    batch = []
    for k in range(1, STAGE_COUNT + 1):
        d = stage_day(k)
        for (mmid, path_id, rate) in members:
            rnd = random.Random("%d-%d-%d" % (k, mmid, path_id))
            if rnd.random() >= rate:
                continue
            day_off = rnd.randrange(0, 6)      # 周一 ~ 周六
            hour = 8 + rnd.randrange(13)       # 08:00 ~ 20:00
            minute = rnd.randrange(60)
            ts = "TIMESTAMP(%s) + INTERVAL %d DAY + INTERVAL %d MINUTE" % (d, day_off, hour * 60 + minute)
            batch.append("  (%d, %d, %d, %s)" % (mmid, k, USER_ID, ts))
    for i in range(0, len(batch), 100):
        w("INSERT INTO `t_member_each_stage` (`member_id`, `stage_id`, `user_id`, `timestamp`) VALUES")
        w(",\n".join(batch[i:i + 100]) + ";")
        w("")

    w("-- 成员的「最后一次学习时间」= 其最晚一条学习记录")
    w("UPDATE `t_member` m SET m.`timestamp` = (")
    w("  SELECT MAX(s.`timestamp`) FROM `t_member_each_stage` s WHERE s.`member_id` = m.`id`")
    w(");")
    w("")

    # 邮件配置
    w("-- 提醒邮件配置")
    w("INSERT INTO `t_user_email` (`id`, `user_id`, `name`, `email`, `content`, `auto_remind`, `auto_remind_start`, `title`) VALUES")
    w("  (1, %d, '刘龙', 'demo@youthlearn.local', "
      "'同志，本周的「青年大学习」还没完成，记得本周内学完哦。', 0, 0, '青年大学习提醒');" % USER_ID)
    w("")
    w("-- 顶层组织与组织（注册页联动用）")
    w("INSERT INTO `t_org_top` (`id`, `name`) VALUES (1, '直属高校');")
    w("INSERT INTO `t_org` (`id`, `name`, `path`, `parent_id`) VALUES")
    w("  (1, '合肥学院', '直属高校|合肥学院', NULL),")
    w("  (2, '人工智能与大数据学院', '直属高校|合肥学院|人工智能与大数据学院', 1);")
    w("")

    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()