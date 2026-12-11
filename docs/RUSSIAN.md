# 俄语版（分支 ru_main）

2026-12-10 按用户要求新建分支 `ru_main`：官网只保留俄语，计划单独部署到俄罗斯。服务器与域名尚未确定，本轮只完成代码、翻译、本地验证和上线准备，**没有部署**。本文只写与 `main` 不同的地方；其余约定（结构、接口、内容契约、后台流程）见 README 和 docs/ 其他文档。

## 与 main 的差别

- 语言：`frontend/shared/locales.json` 只剩 `ru`（Русский，从左到右）。官网、后台内容编辑器、官网接口白名单、站点地图和后端校验（`CmsLocales.PATTERN`）共用这一份清单。
- 地址不带语言前缀：首页 `/`，其余为 `/products`、`/products/metal-doors`、`/news`、`/cases`、`/about`、`/contact`、`/privacy`。页面文件仍在 `pages/[locale]/` 下，由 `frontend/site/app/router.options.ts` 去掉路径里的语言段；清单恢复到两种以上语言时，前缀、语言切换和 hreflang 会自动恢复（`utils/locales.ts` 的 `localePrefix`）。
- 旧地址 `/en`、`/zh-CN`、`/ru/…` 一律返回 404（俄语错误页）。单语言不输出 hreflang，只保留 canonical 与 `lang="ru"`。
- 后台界面仍是中文；数据库、后台和发布时间沿用上海时间（内容团队在佛山）。
- 2026-12-11：俄语联系页隐藏询盘表单及表单附属说明，保留各处原有询盘入口、联系方式与地图。桌面采用联系方式和地图双栏，手机单栏；后台与询盘接口不变。已通过类型检查、1440/390 像素布局及产品详情跳转检查。
- `deploy/sql/02_cms.sql` 的预置内容改为 10 条俄语占位产品，全新数据库从建表起就只有俄语。`deploy/conf.d/` 为空：`main` 上的旧域名跳转属于 .com 站点。

## 文案与内容

| 内容 | 位置 |
| --- | --- |
| 固定页面文案（303 条） | `frontend/site/app/locales/messages.json` 的 `ru` 块，键是英文原句 |
| 产品标题、摘要、正文 | `assets/localization/product-translations.json` 的 `ru` 块 |
| 资讯、技术文章 | `assets/localization/news-translations.json`、`technical-translations.json` 的 `ru` |
| 图片说明与来源 | `assets/localization/russian-gallery.json`（第三方手册的文件名保留原文） |
| 导入用的内容记录 | `assets/localization/contents.json` 里 23 条 `ru` 记录，由脚本生成，不手改 |

其他语言的词条和内容记录仍留在这些文件里，但不会启用，这样以后合并 `main` 的改动冲突最少；网站上只会出现 `ru`。

日期显示为“日.月.年”，数字与单位按俄语习惯（`8 000 м²`、`чел.`）。统一用词：листовой металл（钣金）、запрос（询盘）、коллекция（系列）、Для дома / Для бизнеса（家用 / 商用）。

译文按现有中英文资料起草，**没有经过俄语母语编辑审校**；没有新增未经核实的规格、案例或性能。参考图注里的保留说明（“仅结构”“配置未确认”）照译。

## 维护步骤

1. 修改上表中的翻译文件。
2. `python scripts/build-russian-content.py` 重新生成 `contents.json` 的俄语记录（会校验条数、长度和残留中文）。
3. 本地环境启动后执行 `python scripts/import-localized-content.py`：只导入 `ru`，缺少的记录新建；与初始化 SQL 完全一致、且创建后未编辑的占位产品会补齐文案、封面和图库，保留原 ID。其他已存在的记录不覆盖。脚本先备份，再以原内容和时间字段作为更新条件，避免覆盖导入期间的后台修改，并分别输出新增、补齐、保留数量。**后台里改过的内容以数据库为准**，要改线上内容请在后台操作，或先改翻译文件再在后台同步。
4. 验证：`python scripts/check-api.py`、`python scripts/check-russian.py`。

### 初始化产品导入回归（2026-12-11）

`python -B scripts/test-localized-import.py`：需安装 PyMySQL，使用 `.env.local` 中的本地 MySQL root 凭据连接 `127.0.0.1:13306`，创建并自动清理独立临时数据库，不修改应用库。4 项测试通过：10 条初始化产品均补齐，恢复其中 7 条已有素材的封面；ID 保持不变；重复导入不覆盖；人工编辑、并发编辑及其他语言记录得到保留；导入缓存可重新读取。本次未执行生产导入或部署。

## 上线准备

首次上线的导入包由 `scripts/export-russian-content.ps1` 导出（只含产品分类与俄语内容，另有图片目录打包），步骤见 DEPLOYMENT.md 的「俄语版」一节。

## 不适用于本分支的脚本

`import-client-products.py`、`import-product-references.py`、`import-technical-sharing.py`、`import-factory-news.py`，以及 `check-public.py`、`check-browser.py`、`check-persistence.py`、`check-product-gallery.py`、`check-client-products.py`、`inspect-browser.py`，都是按中英文两种语言写的，在本分支不能运行；保留只为与 `main` 对照。
