-- ============================================================
--  Youth_Learn 数据库结构（MySQL 5.7 / 8.0）
--  库名必须是 youth_learn：代码里有 `youth_learn`.`t_member` 这种带库名的子查询
-- ============================================================

CREATE DATABASE IF NOT EXISTS `youth_learn`
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE `youth_learn`;

-- 账号（登录用 email，不是 username）
CREATE TABLE IF NOT EXISTS `t_user` (
    `id`       INT          NOT NULL AUTO_INCREMENT,
    `username` VARCHAR(64)  NOT NULL COMMENT '显示名',
    `email`    VARCHAR(128) NOT NULL COMMENT '登录账号',
    `password` VARCHAR(128) NOT NULL COMMENT 'BCrypt 密文',
    `role`     VARCHAR(32)  NOT NULL DEFAULT 'user',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_email` (`email`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='账号';

-- 账号管理的组织路径（一个账号可管多个班级/支部，用于范围排名与切换）
CREATE TABLE IF NOT EXISTS `t_org_path` (
    `id`                INT          NOT NULL AUTO_INCREMENT,
    `user_id`           INT          NOT NULL,
    `org_path`          VARCHAR(512) NOT NULL COMMENT 'a|b|c 形式的组织全路径',
    `max_member_number` INT          NOT NULL DEFAULT 0 COMMENT '该组织人数缓存',
    PRIMARY KEY (`id`),
    KEY `idx_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='账号-组织路径';

-- 组织成员
CREATE TABLE IF NOT EXISTS `t_member` (
    `id`             INT          NOT NULL AUTO_INCREMENT,
    `name`           VARCHAR(64)  NOT NULL,
    `email`          VARCHAR(128)          DEFAULT NULL,
    `timestamp`      DATETIME              DEFAULT NULL COMMENT '成员入库时间',
    `path`           VARCHAR(512)          DEFAULT NULL COMMENT "['a','b','c'] 形式（排名页取最后一段做简称）",
    `path_id`        INT                   DEFAULT NULL COMMENT 't_org_path.id',
    `parent_user_id` INT                   DEFAULT NULL COMMENT '归属账号 t_user.id',
    `isDelete`       INT          NOT NULL DEFAULT 0 COMMENT '0 正常 / 非 0 逻辑删除',
    PRIMARY KEY (`id`),
    KEY `idx_user_path` (`parent_user_id`, `path_id`),
    KEY `idx_name` (`name`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='成员';

-- 期次（青年大学习每一期）
CREATE TABLE IF NOT EXISTS `t_stage` (
    `id`         INT         NOT NULL AUTO_INCREMENT,
    `name`       VARCHAR(64) NOT NULL COMMENT '展示名，如 2022年第8期',
    `stage`      VARCHAR(64) NOT NULL COMMENT '接口/期次标识，如 2022-04-25',
    `stage_date` DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_stage` (`stage`),
    KEY `idx_stage_date` (`stage_date`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='期次';

-- 每人每期的学习记录（一行 = 某人某期学过；没有行 = 没学）
CREATE TABLE IF NOT EXISTS `t_member_each_stage` (
    `id`        INT      NOT NULL AUTO_INCREMENT,
    `member_id` INT      NOT NULL,
    `stage_id`  INT      NOT NULL,
    `user_id`   INT      NOT NULL COMMENT '归属账号',
    `timestamp` DATETIME          DEFAULT NULL COMMENT '学习时间（决定热力图的时段）',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_member_stage` (`member_id`, `stage_id`) COMMENT '批量插入用 on duplicate key',
    KEY `idx_stage_user` (`stage_id`, `user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='每人每期学习记录';

-- 组织（注册页联动查询用）
CREATE TABLE IF NOT EXISTS `t_org` (
    `id`        INT          NOT NULL AUTO_INCREMENT,
    `name`      VARCHAR(64)  NOT NULL,
    `path`      VARCHAR(512)          DEFAULT NULL,
    `parent_id` INT                   DEFAULT NULL,
    PRIMARY KEY (`id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='组织';

-- 顶层组织（注册页联动第一级）
CREATE TABLE IF NOT EXISTS `t_org_top` (
    `id`   INT         NOT NULL AUTO_INCREMENT,
    `name` VARCHAR(64) NOT NULL,
    PRIMARY KEY (`id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='顶层组织';

-- 提醒邮件配置（每账号一份模板）
CREATE TABLE IF NOT EXISTS `t_user_email` (
    `id`                INT          NOT NULL AUTO_INCREMENT,
    `user_id`           INT          NOT NULL,
    `name`              VARCHAR(64)           DEFAULT NULL COMMENT '发件人显示名',
    `email`             VARCHAR(128)          DEFAULT NULL,
    `content`           TEXT,
    `auto_remind`       INT          NOT NULL DEFAULT 0 COMMENT '五天后自动提醒开关',
    `auto_remind_start` INT          NOT NULL DEFAULT 0 COMMENT '期初自动提醒开关',
    `title`             VARCHAR(255)          DEFAULT NULL,
    PRIMARY KEY (`id`),
    KEY `idx_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT ='提醒邮件配置';