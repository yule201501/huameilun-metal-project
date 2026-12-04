# 加工案例技术分享

2026-12-04：依据客户《钣金网站.docx》中“加工案例展示（持续）”一节，新增3篇中英文技术分享，共6条CMS记录。该节文字只有素材收集说明；正文围绕6张淋浴房展厅样品图的可见结构展开，不虚构客户订单、交付工程、技术参数或材料性能。

1. 从一条边框开始：淋浴房开口与型材的适配思路（image12.png、image16.jpeg）。
2. 转角如何衔接：从围合样品看型材与连接细节（image13.jpeg、image17.jpeg）。
3. 让细节形成整体：边框、把手与表面观感的配套（image14.jpeg、image15.jpeg）。

原始图片从DOCX提取，保持原始比例与标识，没有AI修改。资料存放于 assets/technical-sharing/，manifest.json记录DOCX内来源、尺寸与SHA256，articles.json保存双语文稿、图片配对和图注。

使用现有CMS内容类型 case，前台 /zh-CN/cases 和 /en/cases 显示为“技术分享”。后台技术分享入口可编辑标题、摘要、正文、封面、两张相册图及来源；由现有内容编辑权限控制。新文章默认已发布，发布时间使用实际导入时的Asia/Shanghai时间，同时间沿用现有ID倒序。此时间不是照片拍摄或项目交付时间。

导入命令：在项目根目录运行 python scripts/import-technical-sharing.py。只连接本地8081接口；新增前备份cms_content，不覆盖已有后台编辑。缓存与已保存记录位于 runtime/technical-sharing-import.json。文章可在后台撤回或删除；恢复具体旧记录时先核对备份，不直接覆盖整个数据库。

本次备份：runtime/backups/technical-sharing-20261204-095044.sql。仅更新本地站点，未部署外网。详情使用已有相册的缩略图和前后切换，原图以contain显示在既有画框内。

验证：6条记录上传、保存重开及公开接口核对通过；中英文列表与6个详情直链在1440px和390px下通过，配图、来源、正文、双图缩略图与箭头切换正常，无横向溢出和页面JS异常。检查脚本 runtime/check-technical-sharing.py，截图 runtime/technical-sharing-review/。未执行全量构建或生产验证。
