-- Existing databases: back up cms_content, then apply this migration ONCE before starting the new backend.
-- New databases: Docker runs this after 02_cms.sql and 03_cms_menu.sql.
ALTER TABLE cms_content ADD COLUMN gallery_json JSON NULL AFTER cover;
INSERT INTO cms_schema_version(version) VALUES ('002-product-gallery');
