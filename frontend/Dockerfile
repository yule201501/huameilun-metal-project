# 华美伦前端：admin（RuoYi-Vue3）+ site（Nuxt 4 SSR）+ gateway（Caddy）
# 结构契约：admin 和 site 均通过相对路径引用 ../shared/locales.json，
# 因此镜像内必须保持 admin/、site/ 与 shared/ 的兄弟目录布局（与仓库一致）。
FROM node:24-bookworm-slim AS adminbuild
WORKDIR /workspace
# 管理端生产构建的 Node 堆需求超过 1GB（见 docs/ACCEPTANCE.md）；不设上限时
# V8 按整机内存推算，小内存服务器上构建会以堆溢出失败。
ENV NODE_OPTIONS=--max-old-space-size=2048
COPY admin/package.json admin/package-lock.json ./admin/
RUN cd admin && npm ci
COPY admin/ ./admin/
COPY shared/ ./shared/
RUN cd admin && npm run build:prod

# Nuxt 构建。package.json 的 postinstall 是 nuxt prepare，先拷 package.json
# 再装依赖会因缺源码而失败，故用 --ignore-scripts（build 阶段会自动 prepare）。
FROM node:24-bookworm-slim AS sitebuild
WORKDIR /workspace
ENV NODE_OPTIONS=--max-old-space-size=1536
COPY site/package.json site/package-lock.json ./site/
RUN cd site && npm ci --ignore-scripts
COPY site/ ./site/
COPY shared/ ./shared/
RUN cd site && npm run build

FROM node:24-bookworm-slim AS site
WORKDIR /app
COPY --from=sitebuild --chown=node:node /workspace/site/.output /app/.output
USER node
ENV HOST=0.0.0.0 PORT=3000 NODE_ENV=production
EXPOSE 3000
CMD ["node",".output/server/index.mjs"]

FROM caddy:2-alpine AS gateway
COPY --from=adminbuild /workspace/admin/dist /srv/admin
EXPOSE 80 443
