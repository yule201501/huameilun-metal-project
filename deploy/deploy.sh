#!/usr/bin/env bash
# 华美伦首次上线脚本（在服务器上执行）。流程与手工命令见 docs/DEPLOYMENT.md。
# 用法（包已解压到 /opt/huameilun，目录内有 app/ 与 import/）：
#   DOMAIN=你的域名 TLS_EMAIL=你的邮箱 bash /opt/huameilun/deploy.sh
# 可重复执行：已完成的步骤（生成 .env、设置管理员密码、导入内容）会跳过。
set -euo pipefail

BASE="$(cd "$(dirname "$0")" && pwd)"
DEPLOY="$BASE/app/deploy"
STATE="$BASE/state"
BACKUPS="$BASE/backups"
IMPORT="$BASE/import"
mkdir -p "$STATE" "$BACKUPS"

command -v docker >/dev/null || { echo "未安装 Docker"; exit 1; }
docker compose version >/dev/null || { echo "缺少 docker compose v2 插件"; exit 1; }
[ -f "$DEPLOY/compose.prod.yml" ] || { echo "找不到 $DEPLOY/compose.prod.yml"; exit 1; }
: "${DOMAIN:?请设置 DOMAIN=你的域名}"
: "${TLS_EMAIL:?请设置 TLS_EMAIL=你的邮箱}"

cd "$DEPLOY"
compose() { docker compose -f compose.prod.yml "$@"; }
mysql() { compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql --default-character-set=utf8mb4 -uhuameilun huameilun' "$@"; }

echo "== 1/5 环境变量"
if [ ! -f .env ]; then
  secret() { openssl rand -hex 32; }
  cat >.env <<EOF
HML_DB_ROOT_PASSWORD=$(secret)
HML_DB_PASSWORD=$(secret)
HML_REDIS_PASSWORD=$(secret)
HML_TOKEN_SECRET=$(secret)
DOMAIN=$DOMAIN
TLS_EMAIL=$TLS_EMAIL
HML_INDEXABLE=false
EOF
  chmod 600 .env
  echo "已生成 .env"
fi
grep -q "^DOMAIN=$DOMAIN$" .env || { echo ".env 中的 DOMAIN 与传入的 DOMAIN 不一致"; exit 1; }
compose config --quiet
echo "配置完整"

echo "== 2/5 构建镜像（逐个）"
for s in backend site gateway; do compose build "$s"; done

echo "== 3/5 启动"
compose up -d
for i in $(seq 1 60); do
  [ "$(compose ps --format '{{.Health}}' mysql 2>/dev/null)" = healthy ] && break
  sleep 5
done
compose ps

echo "== 4/5 管理员密码"
if [ -f "$STATE/admin-password.txt" ]; then
  echo "已设置过，跳过（$STATE/admin-password.txt）"
else
  PW="Hml!$(openssl rand -hex 7)"
  HASH=$(printf '%s\n' "$PW" | compose exec -T gateway caddy hash-password)
  printf 'UPDATE sys_user SET password="%s",pwd_update_date=NOW() WHERE user_id=1;\n' "$HASH" | mysql
  umask 077; printf 'username=admin\npassword=%s\n' "$PW" >"$STATE/admin-password.txt"
  echo "管理员密码：$STATE/admin-password.txt（仅 root 可读，请转入密码管理器）"
fi

echo "== 5/5 导入内容与图片"
if [ ! -f "$IMPORT/cms-content.sql" ]; then
  echo "包内没有 import/cms-content.sql，跳过"
elif [ -f "$STATE/content-imported" ]; then
  echo "已导入过，跳过（避免覆盖线上的后续编辑）"
else
  compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --single-transaction --no-tablespaces --default-character-set=utf8mb4 -uhuameilun huameilun' \
    | gzip >"$BACKUPS/db-before-content-$(date +%F-%H%M).sql.gz"
  mysql <"$IMPORT/cms-content.sql"
  if [ -f "$IMPORT/uploads.tgz" ]; then
    tar -xzf "$IMPORT/uploads.tgz" -C "$IMPORT"
    docker run --rm -v huameilun_uploads:/data -v "$IMPORT/uploads:/src:ro" alpine:3.20 \
      sh -c 'cp -a /src/. /data/ && chown -R 10001:10001 /data'
  fi
  touch "$STATE/content-imported"
  mysql -e "SELECT kind, locale, COUNT(*) n FROM cms_content GROUP BY kind, locale ORDER BY kind, locale"
fi

echo
echo "完成。后台：https://$DOMAIN/admin/   站点（俄语版，地址不带语言前缀）：https://$DOMAIN/"
echo "验证：curl -sI https://$DOMAIN/ | head -3"
echo "放开收录：把 $DEPLOY/.env 的 HML_INDEXABLE 改为 true 后执行 docker compose -f compose.prod.yml up -d"
