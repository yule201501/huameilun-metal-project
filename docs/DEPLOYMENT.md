# 本地运行与后续部署

本次没有上线、绑定域名或创建外部站点。以下是供后续部署使用的约定。

## 构建与产物

2026-11-27相册版本：已有数据库须在新版后端启动前执行 `deploy/sql/04_product_gallery.sql`（一次），新增 `gallery_json`，不删除已有内容；本地可在项目根目录运行 `python scripts/import-product-references.py --migrate-only` 自动备份并检查版本。新空库自动按SQL编号初始化。正式环境用对应环境的备份和迁移流程，不运行本地导入脚本。回滚旧应用时可保留新增列，不删除相册数据。参考图的素材恢复/导入见 PRODUCT-IMAGES.md。

| 目录 | 命令 | 产物与运行方式 |
| --- | --- | --- |
| backend | mvn -B -DskipTests package | ruoyi-admin/target/ruoyi-admin.jar，Java 17 |
| frontend/site | npm ci；npm run build | .output，Node 24：node .output/server/index.mjs |
| frontend/admin | npm ci；npm run build:prod | dist，静态托管 /admin/，SPA 路由回退 |

前端不配置线上默认 API。官网服务端读取 NUXT_API_BASE（默认 http://127.0.0.1:8081）；管理开发代理读取 HML_API_TARGET；媒体都回到同一后端。NUXT_PUBLIC_SITE_URL 在部署时必须改为正式 HTTPS 域名；审核内容及隐私信息后才启用 NUXT_PUBLIC_INDEXABLE=true。

## 同域网关准备

可以用一台 VPS 部署 Java、Node、MySQL、Redis 和 Caddy/Nginx。建议初始配置从 2核4GB 评估，构建尽量在本地或 CI 完成。服务器品牌、地区和价格本期未选定。

网关约定：`/api/*` 去掉 `/api` 后转发 Java；`/profile/cms/*` 转发 Java；`/admin/*` 托管管理端 dist 并回退 /admin/index.html；其他路径交给 Node SSR。可参照 deploy/Caddyfile.example，需按实际路径、域名调整。后端应用、数据库与 Redis 保持私网；仅网关公开 80/443。CORS 使用 HML_CORS_ORIGINS 显式列举官网/管理端 origin。

环境变量由服务管理器注入，不能把 `.env.local` 提交到版本库。HML_TOKEN_SECRET、数据库、Redis 密钥每个环境独立；生产管理员密码独立生成且首次使用后更改。保留验证码，不沿用若依默认 admin123。

## 数据与更新

`deploy/sql/00–03` 是**新空数据库的一次性初始化脚本**，含若依建表语句；Docker 仅首次创建数据卷时导入。已有库严禁重跑初始化 SQL。`cms_schema_version` 记录基础版本001，后续变更使用新的增量迁移，并在发版前完成数据库备份与迁移核对。

本地卷为 huameilun-dev_mysql-data 与 huameilun-dev_redis-data；上传目录为本项目 runtime/uploads。停止本地容器使用 `docker compose --env-file .env.local -f deploy/compose.dev.yml stop`，**不要用 down -v 作为常规更新步骤**。替换应用包不会替换数据库或上传目录。

上线前准备：确认真实经营主体/联系方式与隐私保存期，补齐产品参数与品牌素材，建立最小权限员工账号，配置 HTTPS、数据库及上传目录备份，验证恢复。再根据实际业务量完善匿名接口防垃圾策略、通知渠道和监控。回滚需保留上一版 jar、.output、dist，并确认数据库迁移向后兼容；不盲目覆盖当前业务数据。

## 客户产品图片补充（2026-12-01）

本地服务运行后，在项目根目录执行 python scripts/import-client-products.py。需要 Pillow 与客户原始图片目录；脚本先备份本地产品/分类表，再应用 deploy/sql/05_client_product_categories.sql 并通过后台API上传和保存。新环境初始化已由SQL目录包含新增分类，产品图片仍需执行导入。原始图片校验发生变化时需重新审阅映射。此次备份：runtime/backups/client-products-20261201-182855.sql。导入只作用本地 huameilun-dev，未发布线上。


## 七语言更新（2026-12-04）

需同时更新官网SSR产物frontend/site/.output、后台frontend/admin/dist、后端backend/ruoyi-admin/target/ruoyi-admin.jar，不能只更新语言菜单。无新建表迁移；在既有分类与媒体就绪后，从项目根目录执行 python scripts/import-localized-content.py 导入新增语言文稿，已存在记录不覆盖。语言清单为frontend/shared/locales.json，后端校验为CmsLocales；详情代理和sitemap已覆盖七语言。备份、回退及维护方法见 docs/MULTILINGUAL.md。此次只更新本地环境，未部署线上。
