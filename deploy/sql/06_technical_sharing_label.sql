SET NAMES utf8mb4;
UPDATE sys_menu SET menu_name='技术分享管理' WHERE menu_id=2003 AND parent_id=2000 AND path='cases' AND component='cms/content/index';
INSERT IGNORE INTO cms_schema_version(version) VALUES ('004-technical-sharing-label');
