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
| status | 草稿/已发布 | 仅已发布且发布时间已到可公开 |
| publishedAt | 展示发布时间 | Asia/Shanghai；可修改；倒序，同时间按 ID 倒序 |
| created_at / updated_at | 数据库审计时间 | 自动维护，不承担业务排序 |

封面按 3:2 容器 contain 展示，不拉伸、不裁切。无封面时使用明确标注的系列示意；本期不支持正文图片/画廊/视频。上传路径为 `/profile/cms/{uuid}.png`，持久目录由 HML_UPLOAD_PATH 决定。封面文件是公开资源，草稿撤回只隐藏内容记录，**不会收回已知图片直链**，不得上传私密图片。替图不立即删除旧文件，后续需设计引用清理任务。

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
