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
INSERT INTO cms_category VALUES ('recycling-bins','commercial','垃圾桶','Waste bins',9);
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','shower-rooms','shower-rooms','Душевые ограждения','Коллекция из листового металла для дома','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','wardrobes','wardrobes','Шкафы для одежды','Коллекция из листового металла для дома','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','wine-cabinets','wine-cabinets','Винные шкафы','Коллекция из листового металла для дома','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','bookcases','bookcases','Книжные шкафы','Коллекция из листового металла для дома','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','outdoor-kitchens','outdoor-kitchens','Кухни для улицы','Коллекция из листового металла для дома','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры. Кухни для улицы собираются из стандартных модульных шкафов.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','display-stands','display-stands','Выставочные стенды','Коллекция из листового металла для бизнеса','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','signage','signage','Вывески','Коллекция из листового металла для бизнеса','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','shelving','shelving','Стеллажи','Коллекция из листового металла для бизнеса','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','commercial-cabinets','commercial-cabinets','Торговые шкафы','Коллекция из листового металла для бизнеса','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,status) VALUES ('product','ru','recycling-bins','recycling-bins','Мусорные контейнеры','Коллекция из листового металла для бизнеса','Эта страница знакомит с серией продуктов. Модели, материалы, размеры и отделка поверхности будут добавлены. При отправке запроса укажите, пожалуйста, применение и размеры.','published');
