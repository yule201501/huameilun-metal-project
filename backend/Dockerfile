# 华美伦后端：多阶段构建（Maven 编译 → JRE 17 运行）
# 环境变量由 deploy/compose.prod.yml 注入（HML_* 体系），无需额外 profile。
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY . .
RUN mvn -B -pl ruoyi-admin -am package -Dmaven.test.skip=true

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app
# logback.xml 使用相对路径 ../runtime/logs（容器内解析为 /runtime/logs），
# 必须预先创建并授权，否则 Spring 日志初始化失败导致容器无限重启（前客户踩过的坑）。
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app app \
 && mkdir -p /app/data/uploads /runtime/logs \
 && chown -R app:app /app /runtime
COPY --from=build --chown=app:app /build/ruoyi-admin/target/ruoyi-admin.jar /app/app.jar
USER app
EXPOSE 8081
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=65 -Dfile.encoding=UTF-8 -Duser.timezone=Asia/Shanghai"
ENTRYPOINT ["java","-jar","/app/app.jar"]
