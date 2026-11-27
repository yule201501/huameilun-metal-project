SET NAMES utf8mb4;
CREATE TABLE cms_schema_version (version varchar(40) PRIMARY KEY, applied_at datetime NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE cms_category (code varchar(50) PRIMARY KEY, family varchar(20) NOT NULL, name_zh varchar(80) NOT NULL, name_en varchar(100) NOT NULL, sort_order int NOT NULL);
CREATE TABLE cms_content (
 id bigint PRIMARY KEY AUTO_INCREMENT, kind varchar(10) NOT NULL, locale varchar(10) NOT NULL,
 slug varchar(100) NOT NULL, category varchar(50) NULL, title varchar(200) NOT NULL,
 summary varchar(600) NOT NULL DEFAULT '', body text NOT NULL, cover varchar(255) NOT NULL DEFAULT '',
 status varchar(12) NOT NULL DEFAULT 'draft', published_at datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
 created_at datetime NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uk_content(kind,locale,slug), KEY ix_public(kind,locale,status,published_at,id),
 CONSTRAINT fk_content_category FOREIGN KEY(category) REFERENCES cms_category(code)
);
CREATE TABLE cms_inquiry (
 id bigint PRIMARY KEY AUTO_INCREMENT, request_id char(36) NOT NULL UNIQUE, payload_hash char(64) NOT NULL,
 locale varchar(10) NOT NULL, name varchar(80) NOT NULL, email varchar(254) NOT NULL, company varchar(160) NOT NULL DEFAULT '',
 product varchar(200) NOT NULL DEFAULT '', message text NOT NULL, status varchar(12) NOT NULL DEFAULT 'new', note varchar(2000) NOT NULL DEFAULT '',
 created_at datetime NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 KEY ix_inquiry(status,created_at,id)
);
INSERT INTO cms_schema_version(version) VALUES ('001-foundation');
INSERT INTO cms_category VALUES ('shower-rooms','home','淋浴房','Shower rooms',0);
INSERT INTO cms_category VALUES ('wardrobes','home','衣柜','Wardrobes',1);
INSERT INTO cms_category VALUES ('wine-cabinets','home','酒柜','Wine cabinets',2);
INSERT INTO cms_category VALUES ('bookcases','home','书柜','Bookcases',3);
INSERT INTO cms_category VALUES ('outdoor-kitchens','home','户外橱柜','Outdoor kitchens',4);
INSERT INTO cms_category VALUES ('display-stands','commercial','展架','Display stands',5);
INSERT INTO cms_category VALUES ('signage','commercial','标识牌','Signage',6);
INSERT INTO cms_category VALUES ('shelving','commercial','货架','Shelving',7);
INSERT INTO cms_category VALUES ('commercial-cabinets','commercial','商橱','Commercial cabinets',8);
INSERT INTO cms_category VALUES ('recycling-bins','commercial','厨余回收垃圾桶','Food waste recycling bins',9);
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','shower-rooms','shower-rooms','淋浴房','家用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','shower-rooms','shower-rooms','Shower rooms','Residential sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','wardrobes','wardrobes','衣柜','家用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','wardrobes','wardrobes','Wardrobes','Residential sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','wine-cabinets','wine-cabinets','酒柜','家用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','wine-cabinets','wine-cabinets','Wine cabinets','Residential sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','bookcases','bookcases','书柜','家用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','bookcases','bookcases','Bookcases','Residential sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','outdoor-kitchens','outdoor-kitchens','户外橱柜','家用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。户外橱柜采用标品单元柜形式。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','outdoor-kitchens','outdoor-kitchens','Outdoor kitchens','Residential sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry. Outdoor kitchens use standard modular cabinet units.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','display-stands','display-stands','展架','商用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','display-stands','display-stands','Display stands','Commercial sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','signage','signage','标识牌','商用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','signage','signage','Signage','Commercial sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','shelving','shelving','货架','商用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','shelving','shelving','Shelving','Commercial sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','commercial-cabinets','commercial-cabinets','商橱','商用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','commercial-cabinets','commercial-cabinets','Commercial cabinets','Commercial sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','zh-CN','recycling-bins','recycling-bins','厨余回收垃圾桶','商用钣金系列','本页为产品系列介绍。具体型号、材质、尺寸及表面处理方案待补充，请提交应用场景与尺寸需求进行沟通。','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','en','recycling-bins','recycling-bins','Food waste recycling bins','Commercial sheet metal collection','This page introduces a product family. Models, materials, dimensions and finishes are to be added. Please share your application and dimensions when making an enquiry.','published');
