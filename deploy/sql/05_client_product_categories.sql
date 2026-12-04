SET NAMES utf8mb4;
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'kitchen-cabinets','home','不锈钢橱柜','Stainless steel kitchens',10 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='kitchen-cabinets');
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'floor-drains','home','地漏','Floor drains',11 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='floor-drains');
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'wall-niches','home','壁龛','Wall niches',12 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='wall-niches');
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'mirror-frames','home','浴室镜框','Bathroom mirror frames',13 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='mirror-frames');
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'lighting-profiles','commercial','灯饰型材','Lighting profiles',14 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='lighting-profiles');
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'decorative-trims','commercial','装饰型材','Decorative trims',15 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='decorative-trims');
INSERT INTO cms_category (code,family,name_zh,name_en,sort_order)
SELECT 'metal-doors','home','金属门与门框','Metal doors & frames',16 WHERE NOT EXISTS (SELECT 1 FROM cms_category WHERE code='metal-doors');
INSERT IGNORE INTO cms_schema_version(version) VALUES ('003-client-product-categories');
