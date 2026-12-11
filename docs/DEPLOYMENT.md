# 部署

状态（2026-12-05）：**尚未上线**。目标服务器为腾讯云新加坡节点 43.163.3.67。生产编排已按下文整理，并在本机完成配置级校验（见 ACCEPTANCE.md「部署配置本地校验」）；服务器上的安装、构建、证书签发和线上验证均未执行。

## 生产拓扑与路由

单机 Docker Compose（`deploy/compose.prod.yml`，项目名 `huameilun`），只有网关对外开放：

```text
浏览器 ──80/443──▶ gateway（Caddy 2，自动 HTTPS）
                    ├─ /prod-api/*  去前缀 ─▶ backend:8081（若依 Java）
                    │                           ├─ mysql:3306   卷 huameilun_mysql
                    │                           ├─ redis:6379    卷 huameilun_redis
                    │                           └─ 上传目录      卷 huameilun_uploads
                    ├─ /admin/*     去前缀 ─▶ 网关镜像内 /srv/admin（管理端静态文件）
                    └─ 其余路径     ────────▶ site:3000（Nuxt SSR）
                                                  └─ /api/public/*、/profile/cms/*.png 转发 backend
```

| 路径 | 去向 | 说明 |
| --- | --- | --- |
| `/prod-api/*` | Java（去掉前缀） | 后台全部接口及其 `/profile` 媒体；`/test/*`、`/register`、`/druid/*` 在网关直接 404 |
| `/admin/*` | 管理端静态文件 | 回退 `/admin/index.html`，带 `X-Robots-Tag: noindex`；`/admin` 308 跳到 `/admin/` |
| `/api/*` | Nuxt | 仅白名单公开接口，其余 404 |
| `/profile/cms/<uuid>.png` | Nuxt → Java | CMS 图片 |
| 其余 | Nuxt SSR | 七语言页面、sitemap、robots |

后台在生产使用独立前缀 `/prod-api`（`frontend/admin/.env.production`），不沿用开发代理的 `/api`：官网用 `useFetch('/api/public/…')` 读取 Nuxt 代理解包后的数据，后台同一接口读取若依的 `{code,msg,data}` 包装，同源同路径无法同时满足两种响应格式。本地开发不受影响，仍是 `/api` 加 Vite 代理。

## 构建位置与产物

**镜像在服务器上构建。** 服务器在新加坡，Docker Hub、Maven Central、npm 与 GitHub 均可直连；2026-12-05 实测本机 Docker Desktop 无法连接 Docker Hub，且本机 `node_modules` 为 Windows 平台依赖，不适合作为镜像来源。

| 镜像 | 构建上下文 | 内容 |
| --- | --- | --- |
| huameilun-backend | backend/ | Maven 编译出的 ruoyi-admin.jar，JRE 17 |
| huameilun-site | frontend/（site 阶段） | Nuxt `.output`，Node 24 |
| huameilun-gateway | frontend/（gateway 阶段） | Caddy 2 + 管理端 dist |

发布前在本机做的检查（各自目录）：`mvn -B -DskipTests package`、`npm run build`（官网）、`npm run build:prod`（管理端）、`npm run typecheck`，以及后端启动后的 `python scripts/check-api.py`。Nuxt 的 `.output` 不能当静态站点上传。

## 服务器前置条件

- 系统：Ubuntu 22.04/24.04 或 Debian 12；其他发行版自行安装 Docker Engine 与 compose v2 插件。
- 配置：2 核 4G 起步，系统盘 40G 以上。管理端构建需要约 1.5G Node 堆（见 ACCEPTANCE.md），Maven 构建估计约 1G，因此**逐个构建**；4G 机器建议配置 2G swap，避免更新时构建与运行中的服务争用内存。
- 安全组：放通 TCP 80、443（可选 UDP 443 供 HTTP/3）；22 建议限运维 IP。2026-12-05 实测 22 可达，80/443 不可达，上线前需在腾讯云控制台放通。
- 域名：A 记录指向 43.163.3.67。证书由网关通过 ACME 自动签发，要求域名已生效且 80/443 可达；只有 IP 没有域名时无法签发公信证书。
- 备案：新加坡节点不需要 ICP 备案。
- 代码：`https://github.com/yule201501/huameilun-metal-project`。远端默认分支仍是只有初始提交的 `master`，克隆必须加 `-b main`。仓库目前公开，可直接克隆；如改为私有，需在服务器配置只读部署密钥。

## 首次上线

### 1. 本地准备与内容导出（Windows，项目根目录）

生产库只靠 `deploy/sql` 初始化时仅有 20 条中英文种子产品；产品图、资讯、技术分享和其余五种语言都保存在本地库和本地上传目录里，需先在本地备齐再迁入生产。

1. 启动本地服务（`./scripts/start-local.ps1`），确认 `cms_content` 条数与各内容文档一致。2026-12-05 本机库仅有种子数据、`runtime/uploads` 不存在，需先依次执行 `python scripts/import-client-products.py`、`import-product-references.py`、`import-factory-news.py`、`import-technical-sharing.py`、`import-localized-content.py`，前提见各内容文档。
2. 本地验证通过后导出内容与图片（只导出 CMS 表，不含账号、日志、询盘）：

```powershell
New-Item -ItemType Directory -Force runtime\export | Out-Null
docker compose --env-file .env.local -f deploy/compose.dev.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --no-tablespaces --single-transaction --no-create-info --skip-triggers --replace --default-character-set=utf8mb4 -uhuameilun huameilun cms_category cms_content > /tmp/cms-content.sql'
docker cp huameilun-dev-mysql-1:/tmp/cms-content.sql runtime\export\cms-content.sql
docker compose --env-file .env.local -f deploy/compose.dev.yml exec -T mysql rm /tmp/cms-content.sql
tar -czf runtime\export\uploads.tgz -C runtime uploads
```

3. 提交并推送全部待发布改动：`git push origin main`。服务器只部署远端 `main` 上的代码。
4. 上传导出文件（`root@` 按实际登录用户替换）：

```powershell
ssh root@43.163.3.67 mkdir -p /opt/huameilun/import
scp runtime\export\cms-content.sql runtime\export\uploads.tgz root@43.163.3.67:/opt/huameilun/import/
```

### 2. 服务器初始化（一次性）

```bash
ssh root@43.163.3.67
cat /etc/os-release; nproc; free -h; df -h /                 # 记录系统、CPU、内存、磁盘
curl -fsSL https://get.docker.com | sh                        # Docker Engine + compose 插件
systemctl enable --now docker
apt-get install -y git                                        # Debian/Ubuntu
docker version && docker compose version
mkdir -p /opt/huameilun/app /opt/huameilun/import /opt/huameilun/backups
git clone -b main https://github.com/yule201501/huameilun-metal-project.git /opt/huameilun/app
cd /opt/huameilun/app/deploy
cp .env.example .env
for k in 1 2 3 4; do openssl rand -hex 32; done               # 依次填入四个密码/密钥
vi .env                                                       # 另填 DOMAIN、TLS_EMAIL；HML_INDEXABLE 先保持 false
chmod 600 .env
docker compose -f compose.prod.yml config --quiet && echo "配置完整"
```

四项密钥每个环境独立生成，不复用本地 `.env.local`。`deploy/.env` 已被 `.gitignore` 忽略，不得提交。非 root 用户需加入 `docker` 组或使用 `sudo`。

### 3. 构建并启动

域名解析和 80/443 放通后再执行，否则网关会反复重试证书签发。

```bash
cd /opt/huameilun/app/deploy
docker compose -f compose.prod.yml build backend
docker compose -f compose.prod.yml build site
docker compose -f compose.prod.yml build gateway
docker compose -f compose.prod.yml up -d
docker compose -f compose.prod.yml ps                          # mysql 为 healthy，五个服务 Up
docker compose -f compose.prod.yml logs --tail=100 gateway backend site
```

MySQL 仅在数据卷为空时按文件名顺序执行 `deploy/sql/00–06`，之后不再执行。

### 4. 设置管理员密码

初始化 SQL 里的 admin 仍是若依默认密码，对外开放前必须更换。哈希由网关镜像内的 Caddy 生成，与若依登录使用的 Spring BCrypt 校验兼容。

```bash
cd /opt/huameilun/app/deploy
PW="Hml!$(openssl rand -hex 7)"
HASH=$(printf '%s\n' "$PW" | docker compose -f compose.prod.yml exec -T gateway caddy hash-password)
printf 'UPDATE sys_user SET password="%s",pwd_update_date=NOW() WHERE user_id=1;\nSELECT ROW_COUNT();\n' "$HASH" \
  | docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -uhuameilun huameilun'   # 应显示 updated_rows=1
echo "$PW"    # 存入密码管理器；不要写进仓库或聊天记录
```

随后在 `https://<域名>/admin/` 用 `admin` 和新密码登录（验证码保持开启）。员工账号在后台另行创建，不要沿用默认初始密码 `123456`。

### 5. 导入内容与图片

```bash
cd /opt/huameilun/app/deploy
docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --single-transaction --no-tablespaces --default-character-set=utf8mb4 -uhuameilun huameilun' | gzip > /opt/huameilun/backups/db-before-content-$(date +%F-%H%M).sql.gz
docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql --default-character-set=utf8mb4 -uhuameilun huameilun' < /opt/huameilun/import/cms-content.sql
tar -xzf /opt/huameilun/import/uploads.tgz -C /opt/huameilun/import          # 得到 import/uploads/
docker run --rm -v huameilun_uploads:/data -v /opt/huameilun/import/uploads:/src:ro alpine:3.20 sh -c 'cp -a /src/. /data/ && chown -R 10001:10001 /data'
docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql --default-character-set=utf8mb4 -uhuameilun huameilun -e "SELECT kind, locale, COUNT(*) n FROM cms_content GROUP BY kind, locale ORDER BY kind, locale"'
```

导出文件使用 `REPLACE`，会覆盖生产库中的同名种子行；条数应与本地一致。图片目录必须 `chown` 给后端运行用户（uid 10001），否则后续在前后台上传图片会因无写权限失败。本地没有 `runtime/uploads` 时跳过图片两行。

### 6. 上线验证

```bash
D=<域名>
curl -sI "https://$D/zh-CN" | head -3
curl -s "https://$D/api/public/categories" | head -c 200; echo
curl -s "https://$D/prod-api/captchaImage" | head -c 120; echo
curl -s -o /dev/null -w '%{http_code}\n' "https://$D/admin/"
curl -s "https://$D/robots.txt"
```

浏览器逐项确认：

- 证书有效，`http://` 以 301 跳转到 `https://`；七语言首页、产品详情直接打开与刷新正常，阿拉伯语为 RTL，手机视口无横向溢出。
- 内容与本地一致：产品图、资讯、技术分享及各语言详情页均能打开，`/profile/cms/<uuid>.png` 返回 200。
- 后台可登录（验证码），产品与询盘列表正常；在官网提交一条询盘后，后台可见并能更新处理状态。
- 后台新上传一张封面并保存、重新打开，公开页可见。
- `HML_INDEXABLE=false` 时 `robots.txt` 为 `Disallow: /`，页面 meta robots 为 noindex。

### 7. 正式放开收录

内容、品牌拼写和隐私说明经客户审核后，在 `deploy/.env` 设置 `HML_INDEXABLE=true` 并执行 `docker compose -f compose.prod.yml up -d`（仅重建 site），再核对 `robots.txt`、meta robots 和 sitemap 中的 https 域名。

## 日常更新

```bash
cd /opt/huameilun/app && git pull origin main
cd deploy
docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --single-transaction --no-tablespaces --default-character-set=utf8mb4 -uhuameilun huameilun' | gzip > /opt/huameilun/backups/db-$(date +%F-%H%M).sql.gz
# 如本次新增 deploy/sql/07_*.sql：先阅读并在库上手工执行（已有数据卷不会自动执行）
docker compose -f compose.prod.yml build <本次涉及的服务，逐个>
docker compose -f compose.prod.yml up -d
```

改动与服务对应：`backend/` → backend；`frontend/site/` → site；`frontend/admin/` 或 `frontend/shared/` → gateway（`shared/locales.json` 变更同时构建 site）。`deploy/Caddyfile` 是挂载文件，改后 `docker compose -f compose.prod.yml restart gateway`；`.env` 改后 `up -d`。先 build 后 up，旧站在构建期间继续运行；`up -d` 只重建有变化的容器，数据卷与上传目录不受影响。

## 回滚

保留上一版提交号：`git checkout <上一发布提交>` 后重新构建受影响的服务并 `up -d`。回滚应用不回滚数据；若新版本执行了不向后兼容的数据库变更，用上线前备份恢复。不要用 `docker compose down -v` 作为更新或回滚手段，`-v` 会删除数据库与上传卷。

## 备份与恢复

```bash
cd /opt/huameilun/app/deploy
docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --single-transaction --no-tablespaces --default-character-set=utf8mb4 -uhuameilun huameilun' | gzip > /opt/huameilun/backups/db-$(date +%F-%H%M).sql.gz
docker run --rm -v huameilun_uploads:/data:ro -v /opt/huameilun/backups:/backup alpine:3.20 tar czf /backup/uploads-$(date +%F).tgz -C /data .
```

两条命令可放入 cron 每日执行，并把 `/opt/huameilun/backups` 同步到服务器之外。恢复：

```bash
gunzip -c /opt/huameilun/backups/db-<日期>.sql.gz | docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -uhuameilun huameilun'
docker run --rm -v huameilun_uploads:/data -v /opt/huameilun/backups:/backup:ro alpine:3.20 sh -c 'cd /data && tar xzf /backup/uploads-<日期>.tgz && chown -R 10001:10001 /data'
```

恢复流程尚未演练；上线后用一次备份在测试环境验证，再记入 ACCEPTANCE.md。

## 数据库初始化与迁移规则

`deploy/sql/00–03` 是**新空数据库的一次性初始化脚本**，含若依建表语句；Docker 仅首次创建数据卷时导入。已有库严禁重跑初始化 SQL。`cms_schema_version` 记录基础版本 001，后续变更使用新的增量迁移，并在发版前完成数据库备份与迁移核对。已有库新增列时回滚旧应用可保留新增列，不删除数据。

本地卷为 huameilun-dev_mysql-data 与 huameilun-dev_redis-data；上传目录为本项目 runtime/uploads。停止本地容器使用 `docker compose --env-file .env.local -f deploy/compose.dev.yml stop`，不要用 `down -v` 作为常规更新步骤。替换应用包不会替换数据库或上传目录。

## 历次本地操作记录

以下为原记录，操作只作用于本地 huameilun-dev，均未发布线上。

### 2026-11-27 相册版本

已有数据库须在新版后端启动前执行 `deploy/sql/04_product_gallery.sql`（一次），新增 `gallery_json`，不删除已有内容；本地可在项目根目录运行 `python scripts/import-product-references.py --migrate-only` 自动备份并检查版本。新空库自动按SQL编号初始化。正式环境用对应环境的备份和迁移流程，不运行本地导入脚本。回滚旧应用时可保留新增列，不删除相册数据。参考图的素材恢复/导入见 PRODUCT-IMAGES.md。

### 客户产品图片补充（2026-12-01）

本地服务运行后，在项目根目录执行 python scripts/import-client-products.py。需要 Pillow 与客户原始图片目录；脚本先备份本地产品/分类表，再应用 deploy/sql/05_client_product_categories.sql 并通过后台API上传和保存。新环境初始化已由SQL目录包含新增分类，产品图片仍需执行导入。原始图片校验发生变化时需重新审阅映射。此次备份：runtime/backups/client-products-20261201-182855.sql。导入只作用本地 huameilun-dev，未发布线上。

### 七语言更新（2026-12-04）

需同时更新官网SSR产物frontend/site/.output、后台frontend/admin/dist、后端backend/ruoyi-admin/target/ruoyi-admin.jar，不能只更新语言菜单。无新建表迁移；在既有分类与媒体就绪后，从项目根目录执行 python scripts/import-localized-content.py 导入新增语言文稿，已存在记录不覆盖。语言清单为frontend/shared/locales.json，后端校验为CmsLocales；详情代理和sitemap已覆盖七语言。备份、回退及维护方法见 docs/MULTILINGUAL.md。此次只更新本地环境，未部署线上。

## 俄语版（ru_main 分支）

状态（2026-12-11）：代码、翻译、本地验证和导入包导出脚本已完成；**服务器与域名未定，未部署**。以下只列与上文不同的地方，其余步骤相同。俄语站是独立环境：独立的服务器、域名、目录、数据库、上传目录和四项密钥，不从 .com 站复制 `.env`、数据库或导入包。

### 1. 本地准备（Windows，项目根目录，`ru_main` 分支）

```powershell
./scripts/start-local.ps1                                       # 已启动则跳过
cd backend; mvn -B -DskipTests package; cd ../..                # 后端 jar 须是本分支的代码
python scripts/check-api.py
python scripts/check-russian.py
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export-russian-content.ps1
```

导出结果在 `runtime/export/`：`cms-content.sql`（产品分类 17 条 + 俄语内容 23 条，不含账号、日志、询盘和其他语言）与 `uploads.tgz`（图片目录）。脚本在导出前后核对条数，发现其他语言的记录会报错。SQL 在数据库容器内直接写成文件，西里尔字母不经过 PowerShell 管道。

2026-12-11 实测：`cms-content.sql` 53 KB、`uploads.tgz` 62.5 MB。另用临时数据库走了一遍“按 `deploy/sql` 建库 → 导入”的路径：建库后是 10 条俄语占位产品与 17 个分类，导入后是 17 个产品、3 篇资讯、3 篇技术文章，全部为俄语。

### 2. 推送分支

`git push origin ru_main`（需用户授权）。服务器只部署远端 `ru_main` 上的代码。

### 3. 服务器初始化与启动

按「首次上线」第 2–5 节执行，只有这些不同：

- 克隆用 `git clone -b ru_main …`。
- 使用独立目录（例如 `/opt/huameilun-ru`），与 .com 站点的目录分开：`deploy.sh` 按自己所在位置推导 `app/`、`import/`、`state/`、`backups/`。
- `.env` 的 `DOMAIN` 填俄语站域名，`TLS_EMAIL` 照填，`HML_INDEXABLE` 先保持 `false`。
- `deploy/conf.d/` 为空，没有旧域名跳转。

### 4. 上线验证

```bash
D=<俄语站域名>
for p in / /about /contact /privacy /products /news /cases /sitemap.xml; do curl -sI "https://$D$p" | head -1; done
for p in /en /zh-CN /ru/products; do curl -s -o /dev/null -w "%{http_code} $p\n" "https://$D$p"; done
curl -s "https://$D/api/public/contents?kind=product&locale=ru" | head -c 200
```

预期：前一组全部 200，第二组全部 404，第三条返回 17 条俄语产品。再在服务器上核对内容条数（应为 17 / 3 / 3，语言只有 `ru`）：

```bash
docker compose -f compose.prod.yml exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -N -uhuameilun huameilun -e "SELECT kind, locale, COUNT(*) FROM cms_content GROUP BY kind, locale"'
```

然后打开后台「产品管理」确认显示俄语内容。俄语联系页从 2026-12-11 起只显示联系方式与地图，没有询盘表单；如需确认询盘链路，向公开接口提交一条测试询盘，到「询盘管理」查看后删除该测试记录：

```bash
curl -s -X POST "https://$D/api/public/inquiries" -H 'Content-Type: application/json' --data '{"requestId":"'"$(cat /proc/sys/kernel/random/uuid)"'","locale":"ru","name":"Проверка","email":"qa@example.invalid","company":"","product":"","message":"Проверка сохранения запроса.","consent":true,"website":""}'
```

预期返回 `{"receipt":"…"}`。

俄罗斯本地访问需另行确认：联系页嵌入的谷歌地图在俄罗斯网络下能否加载没有测试；加载失败时页面显示文字说明和“在谷歌地图中打开 / 路线导航”链接。

### 5. 日常更新与回滚

与 .com 站点相同：备份数据库 → 拉取 `ru_main` → 逐个重建镜像 → 验证；回滚时换回上一版镜像标签。`deploy/sql` 只在全新数据库上自动执行，已有库的变更按「数据库初始化与迁移规则」手工执行。
