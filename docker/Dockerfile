# Youth_Learn 运行镜像：JDK 17 + 可执行 jar
# 构建（在仓库根目录执行，先 mvn package）：
#   docker build -f docker/Dockerfile -t youth-learn-web:1.0.0 .
FROM eclipse-temurin:17-jre

LABEL org.opencontainers.image.title="youth-learn-web" \
      org.opencontainers.image.description="青年大学习达成率分析系统 (Spring Boot + Thymeleaf)" \
      org.opencontainers.image.source="https://github.com/1053278842/Youth_Learn"

ENV TZ=Asia/Shanghai \
    LANG=C.UTF-8 \
    JAVA_OPTS="-Duser.timezone=Asia/Shanghai -Dfile.encoding=UTF-8 -Xms256m -Xmx512m"

WORKDIR /app
COPY target/Youth_Learn-0.0.1-SNAPSHOT.jar /app/app.jar

EXPOSE 8082

# 数据源、爬虫开关都用 Spring Boot 的 relaxed binding 从环境变量注入，
# 例如 SPRING_DATASOURCE_URL / SPRING_DATASOURCE_PASSWORD / YOUTH_SPIDER_ENABLED
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar /app/app.jar"]