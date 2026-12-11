# 华美伦官网基础架构

本项目包含 Vue 3 / Nuxt 官网、官方若依 Vue 3 管理端，以及若依 Java 服务。当前分支（`ru_main`）是**俄语版**：官网只有俄语，地址不带语言前缀，计划单独部署到俄罗斯（服务器与域名未定，尚未部署）。说明见 [docs/RUSSIAN.md](docs/RUSSIAN.md)；中英文及其他语言的版本在 `main` 分支。

## 工程结构

```text
frontend/site/       Nuxt 4 + Vue 3，SSR 官网
frontend/admin/      RuoYi-Vue3 + Element Plus 管理端
backend/            官方 RuoYi-Vue Java 多模块工程
  ruoyi-admin/src/main/java/com/ruoyi/web/cms/  官网业务模块
deploy/sql/         新数据库初始化（若依、业务表、菜单）
deploy/compose.dev.yml 独立 MySQL / Redis 本地环境
deploy/compose.prod.yml 生产编排（Caddy 网关 + Nuxt + Java + MySQL + Redis），上线步骤见 docs/DEPLOYMENT.md
scripts/            启动、密码初始化与集成验证
docs/               架构、部署、内容契约、验收记录
runtime/            本地上传、日志、凭证与验证结果，不入 Git
```

## 环境与启动

需要 PowerShell 7、Java 17、Maven 3.8+、Docker Desktop，以及 **Node 24.15+（推荐 24 LTS）或 Node 22.22.3+**。旧版 Node 22.20 不满足本项目 Nuxt 依赖要求。各前端有独立 `package-lock.json`，请在对应目录运行 npm。

本机已完成依赖与数据初始化，后续在根目录执行 `./scripts/start-local.ps1` 即可启动三个开发服务；执行 `./scripts/stop-local.ps1 -WithInfrastructure` 停止本项目服务并保留数据。脚本会检查忽略文件 `runtime/node-path.txt` 中的 Node 路径；缓存失效或版本不兼容时，自动检查本机 Codex 运行时缓存路径及 PATH 中的 Node，使用首个符合版本要求的程序。也可通过 `-NodePath 'C:/path/to/node.exe'` 指定。迁移到新电脑时按下列步骤首次初始化。

首次运行，在项目根目录打开 PowerShell：

```powershell
./scripts/init-local.ps1
docker compose --env-file .env.local -f deploy/compose.dev.yml up -d
docker compose --env-file .env.local -f deploy/compose.dev.yml ps
Set-Location backend
mvn -B -DskipTests package
Set-Location ..
# 等待 mysql 显示 healthy，再生成独立的管理密码
./scripts/init-admin.ps1
./scripts/start-backend.ps1
```

另开终端启动官网：

```powershell
Set-Location frontend/site
npm ci
npm run dev
```

另开终端启动后台：

```powershell
Set-Location frontend/admin
npm ci
npm run dev
```

| 入口 | 地址 |
| --- | --- |
| 俄语官网 | http://127.0.0.1:3000/ |
| 管理后台 | http://127.0.0.1:5173/admin/ |
| Java API | http://127.0.0.1:8081 |

账号为 `admin`，随机密码写入忽略文件 `runtime/admin-credentials.txt`。登录验证码保持开启。该密码初始化器只供新本地库使用，不重复覆盖已有账号密码。密码哈希工具读取默认 Maven 缓存，如自定义缓存目录，请调整 `scripts/init-admin.ps1` 中的 jar 路径。

再次启动无需初始化密码或重导 SQL，直接启动容器及三个应用即可。MySQL 13306 与 Redis 16379 只绑定本机，不影响原有 3306 / 6379 服务。

## 验证

```powershell
# 各自前端目录
npm run typecheck  # 仅官网
npm run build     # 官网
npm run build:prod # 管理端
# 根目录；后端已启动，且仅连接本项目的独立本地测试库
python scripts/check-api.py
```

集成验证会临时创建产品/资讯/案例、询盘及无权限测试账号，执行后删除这些特定测试记录，不连接线上。浏览器验证脚本与执行证据见 `docs/ACCEPTANCE.md`。

## 当前内容与范围

- 十七个产品类别（家用 10 个、商用 7 个），连同 3 篇资讯、3 篇技术文章共 23 条俄语内容；译文为初稿，未经母语审校；不冒充已确认型号或规格。
- 产品、资讯、案例支持草稿/发布、语言、标题、摘要、纯文本正文、封面、图片相册与来源、业务发布时间与删除；本分支只接受俄语。
- 已整理19张客户手册参考图，用于户外橱柜、展架、标识牌、垃圾桶结构参考，以及商橱布局、酒柜嵌入式应用参考，共6类23个图片条目，说明与来源已译成俄语（手册文件名保留原文）；分类、页码及恢复方式见 [产品图片清单](docs/PRODUCT-IMAGES.md)。
- 询盘真实入库，后台查看、处理状态及内部备注；未接邮件或短信通知。
- 资讯、案例默认空，不生成虚构客户项目。
- 首页、关于页与导航文案由源码维护；联系方式、最终 Logo、英文商标、产品参数和实拍素材待补充。
- 首页 `/` 直接是俄语页，各页面地址不带语言前缀；SSR、canonical、动态 sitemap；开发默认 noindex。

架构及边界见 `docs/DECISIONS.md`，字段与权限见 `docs/CONTENT.md`，部署准备见 `docs/DEPLOYMENT.md`。不要将 Nuxt 的 `.output` 当作普通静态站点上传。
