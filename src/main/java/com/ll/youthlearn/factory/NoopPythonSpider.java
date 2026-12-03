package com.ll.youthlearn.factory;

import com.ll.youthlearn.entity.Org;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

/**
 * 演示环境的爬虫替身：不执行任何 Python 脚本。
 *
 * 原实现（{@link PythonSpiderImpl}）通过 {@code Runtime.exec("python", ...)} 调用
 * static/python 下的脚本，抓取「青年大学习」官网（dxx.ahyouth.org.cn）的实时数据。
 * 该站点已下线且需要外网，离线/容器环境必然失败，因此默认关闭
 * （{@code youth.spider.enabled=false}），改为本实现返回空结果，页面用数据库里的演示数据。
 */
@Slf4j
@Component(value = "pythonSpider")
@ConditionalOnProperty(prefix = "youth.spider", name = "enabled", havingValue = "false", matchIfMissing = false)
public class NoopPythonSpider implements IPythonSpider {

    public NoopPythonSpider() {
        log.warn("爬虫已关闭（youth.spider.enabled=false），使用数据库中的演示数据");
    }

    @Override
    public void saveAllStage() {
        log.info("[spider-disabled] 跳过期次抓取");
    }

    @Override
    public void saveMemberOfOnePath(int id, String orgPath, int maxStage, int pathId) {
        log.info("[spider-disabled] 跳过成员抓取 pathId={}", pathId);
    }

    @Override
    public void saveMemberEachStage(int id, String orgPath, int maxStage, Integer pathId, Integer inNewStage) {
        log.info("[spider-disabled] 跳过学习记录抓取 pathId={}", pathId);
    }

    @Override
    public List<Org> getOrgJsonByName(Org[] orgs) {
        return new ArrayList<>();
    }

    @Override
    public boolean checkOrgPathAvailable(String orgPath) {
        // 关闭爬虫时无法校验组织是否存在，直接放行
        return true;
    }
}