# 产品参考图整理 · 2026-11-27

用户已确认：手册中的“前沿”“Hemboug / Hengboug”等第三方品牌图片先作为产品参考图展示，并标明来源。所有图片保留原内容，不去除品牌，不声称是华美伦实拍、已生产型号或已验证性能。原 PDF 不修改。

已审阅客户资料/产品中的四本手册，共268页，选取19张不同图片。按用户“先把能放的放进去，实在对不上的先不放”的补充要求，将其中2张组合柜图同时用于商橱与酒柜的特定部位/布局参考，共6类、23个分类图片条目。图像从PDF嵌入图片提取，长边最多1600px，保留原比例和原始可用分辨率，不放大、不拉伸。官网主图/卡片/缩略图均完整展示。

| 网站模块 | 数量 | 来源 PDF（页码为文件内从1开始的页序） |
| --- | --- | --- |
| 户外橱柜 / Outdoor kitchens | 5 | Outdoor and Kitchen Modern Furniture Product Catalog Booklet（1）.pdf：31（封面）、32、33、13、25 |
| 展架 / Display stands | 5 | 前沿-北曲星产品手册.pdf：11（封面）、14、17、24、34 |
| 标识牌 / Signage | 6 | 前沿-环艺产品手册.pdf：49（封面）、13、21、26、31、55 |
| 厨余回收垃圾桶 / Food waste recycling bins | 3 | 前沿-环艺产品手册.pdf：83（封面）、84、86；仅作公共空间垃圾桶的外观与结构参考，**厨余回收配置待确认** |
| 商橱 / Commercial cabinets | 2（复用） | Outdoor and Kitchen Modern Furniture Product Catalog Booklet（1）.pdf：32（封面）、31；水槽、操作台与收纳布局参考，原图为户外厨房组合柜，**商用配置待确认** |
| 酒柜 / Wine cabinets | 2（复用） | Outdoor and Kitchen Modern Furniture Product Catalog Booklet（1）.pdf：31（封面）、32；参考图中右侧饮品冷藏区的嵌入式布局，**非独立酒柜型号，温控与储酒配置待确认** |

淋浴房、衣柜、书柜、货架没有找到适合整体展示的参考图，继续显示“系列示意 · 实拍待补充”。前沿-又蓝产品手册主要为消防器材收纳/支架，不归入现有产品模块。企业宣传、证书、工厂及消防器材图不用于产品展示。商橱和酒柜复用已上传的同一文件，但保存各自分类对应的中英文说明；不重复上传图片。选取图不代表手册中全部型号清单。

## 文件与后台位置

- `assets/product-references/`：19张原始选图PNG；`contact-sheet.jpg` 为19张不同图片的总览，六类对应关系以manifest及上表为准。
- `assets/product-references/manifest.json`：逐图分类、文件名、原手册名称、页码、中英文说明、尺寸与 SHA256。
- 后台 → 官网内容 → 产品管理 → 编辑 → 图片相册：修改说明、来源、页码与参考标记，设封面、排序、替换和移除。中英文独立保存，共12条配图产品记录。
- 官网列表封面下显示参考标记、说明与来源；详情支持缩略图切换，每张图展示自己的来源及免责声明。
- 图片通过若依 `/cms/media` 上传，实际文件在 `runtime/uploads/cms`，URL和来源保存于MySQL；不是仅在前端临时写死。产品原有标题、正文、发布状态和时间不修改。

## 在另一套本地环境恢复

工作目录为项目根目录，Python只需标准库。先完成README的独立本地环境初始化。已有数据库先运行迁移，再构建/启动新后台；新数据库启动时会自动执行04号SQL。

```powershell
python scripts/import-product-references.py --migrate-only
# 按 README 构建并启动新版服务，然后执行：
python scripts/import-product-references.py
# 仅补入商橱和酒柜（保留其余分类）：
python scripts/import-product-references.py --categories commercial-cabinets wine-cabinets
```

脚本仅连接本项目 Docker Compose 开发库及127.0.0.1:8081，读取忽略目录中的本地管理员凭证。使用真实登录、上传、保存、重开接口。迁移前备份 cms_content 和版本表；导入前保存目标记录到 `runtime/backups/`。`runtime/product-reference-import.json` 缓存上传结果；同一环境重跑复用图片，遇到人工修改的已有封面或相册会停止，避免覆盖。不要删除该记录后直接重跑导入；人工更新内容后请在后台管理。

本次仅配置本地展示，未发布线上。标注来源是展示约定，不是新增第三方授权证明；正式素材审定仍按原上线流程处理。
