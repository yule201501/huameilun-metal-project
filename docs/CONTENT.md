# 内容与接口契约

## 内容字段

| 字段 | 后台入口与用途 | 约束 |
| --- | --- | --- |
| kind | 产品/资讯/案例菜单 | product / news / case |
| locale | 语言筛选与编辑 | zh-CN / en，独立保存 |
| slug | URL 标识 | 小写英文数字连字符；同类同语言唯一；翻译使用相同标识 |
| category | 产品分类 | 必须选已有分类；资讯/案例为空 |
| title / summary / body | 列表与详情文案 | 200 / 600 / 20000 字符；正文为纯文本 |
| cover | 上传封面 | JPEG/PNG ≤5MB，单边≤8000px，总像素≤2000万；服务器验证解码并重新编码 PNG |
| gallery | 编辑内容 → 图片相册 | 最多12张；每张 url、caption（≤300字，当前语言）、source（≤300字）、sourcePage、reference；参考图必须有来源与页码 |
| status | 草稿/已发布 | 仅已发布且发布时间已到可公开 |
| publishedAt | 展示发布时间 | Asia/Shanghai；可修改；倒序，同时间按 ID 倒序 |
| created_at / updated_at | 数据库审计时间 | 自动维护，不承担业务排序 |

封面、详情大图和缩略图按 3:2 容器 contain 展示，不拉伸、不裁切。无图时使用明确标注的系列示意；本期不支持正文富文本图片/视频。上传路径为 `/profile/cms/{uuid}.png`，持久目录由 HML_UPLOAD_PATH 决定。图片是公开资源，草稿撤回只隐藏内容记录，**不会收回已知图片直链**，不得上传私密图片。替图不立即删除旧文件，后续需设计引用清理任务。

相册保存在 cms_content.gallery_json，与内容的语言和发布状态一起读取。详情优先显示封面，再显示相册其余图片；后台上移/下移控制相册顺序。列表封面与相册同 URL 时读取该图片的来源与参考标记。参考图请从相册添加并设为封面。删除当前封面的相册项时，封面自动改为剩余首图；替换相册图片会清空旧说明/来源/参考标记，要求重新填写。上传期间禁止保存和相册排序，关闭编辑器后旧上传结果不会回写到另一条记录。管理权限沿用 cms:content:edit 和 cms:media:upload。

首页系列入口、导航、企业介绍属于源码配置；CMS 修改产品正文不会覆盖这些固定文案。

## API

后端使用若依 `{code,msg,data}` 格式，不能仅以 HTTP 200 判断成功。Nuxt 公共转发层检查业务码，转成适当 HTTP 状态；错误不使用示例数据兜底。

| 方法与路径（后端） | 用途 | 权限 |
| --- | --- | --- |
| GET /public/categories | 双语分类字典 | 匿名 |
| GET /public/contents | kind, locale, category, family, search, page；每页12条 | 匿名，仅公开内容 |
| GET /public/contents/{kind}/{locale}/{slug} | 公开详情与存在的翻译 | 匿名，草稿/删除/未来发布时间均不可见 |
| POST /public/inquiries | 私密需求保存，返回 receipt | 匿名，服务端校验与全站限流 |
| GET /cms/contents、/cms/contents/{id} | 管理列表/详情 | cms:content:list |
| POST /cms/contents、PUT /cms/contents/{id} | 新建/修改 | cms:content:edit |
| DELETE /cms/contents/{id} | 删除 | cms:content:remove |
| POST /cms/media | multipart file，返回 data.url | cms:media:upload |
| GET /cms/inquiries | status、page | cms:inquiry:list |
| PUT /cms/inquiries/{id} | status、note | cms:inquiry:edit |

询盘字段为 requestId、locale、name、email、company、product、message、consent 和空蜜罐 website。后台状态 new/contacted/closed，内部备注最多2000字符。原始联系方式及需求不通过任何公开 GET 接口返回。表单失败保留输入；重复同一内容重试沿用 requestId，编辑后生成新 ID；成功仅代表数据库保存，不代表邮件已送达。

## 公开联系方式（2026-12-01确认，电话于2026-12-10更换）

WhatsApp：+8613630025421（https://wa.me/8613630025421）；微信：13630025421（展示号码供搜索添加）；邮箱：export_service@163.com（mailto链接）。统一配置位于 frontend/site/app/utils/companyContact.ts，由 CompanyContacts.vue 展示在各语言联系页及全站页脚；属于源码维护内容，不受后台文章编辑覆盖。邮箱链接不代表SMTP已接入；询盘表单保持原有后台保存逻辑，不自动发送邮件。

2026-12-10 按用户要求“电话都改成”新号码：WhatsApp 由 +8613929168076 换为 +8613630025421，微信号由 13929168076 换为 13630025421（用户中途说过微信号不变，随后更正为也要改）。线上数据库（全部表）未出现旧号码，无需改数据。

## 技术分享栏目（2026-12-02）

按用户要求，将原“客户案例”改名“技术分享 / Technical insights”，同步导航、页脚、栏目标题、介绍、SEO与后台入口。保留 /cases 路由及 case 数据类型，现有内容和权限沿用；后台入口为“技术分享管理”。已有环境应用 deploy/sql/06_technical_sharing_label.sql，新环境随初始化自动应用。
