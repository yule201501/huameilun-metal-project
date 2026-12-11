"""Regression tests using a disposable local MySQL database (requires PyMySQL).

Run: python -B scripts/test-localized-import.py
Reads local root credentials from .env.local; never writes to the application database.
"""
from pathlib import Path
import importlib.util
import json
import re
import tempfile
import unittest
import uuid

import pymysql

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('localized_import', ROOT / 'scripts/import-localized-content.py')
importer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(importer)


class SeedImportTests(unittest.TestCase):
    def setUp(self):
        config = dict(line.split('=', 1) for line in (ROOT / '.env.local').read_text(encoding='utf-8-sig').splitlines()
                      if '=' in line and not line.lstrip().startswith('#'))
        self.db = pymysql.connect(host='127.0.0.1', port=13306, user='root',
                                 password=config['HML_DB_ROOT_PASSWORD'].strip().strip('\"\''),
                                 charset='utf8mb4', autocommit=True, connect_timeout=5,
                                 read_timeout=10, write_timeout=10)
        self.addCleanup(self.db.close)
        self.database = 'hml_seed_test_' + uuid.uuid4().hex
        self.execute('CREATE DATABASE `' + self.database + '` CHARACTER SET utf8mb4')
        self.addCleanup(self.drop_database)
        self.db.select_db(self.database)
        for filename in ['02_cms.sql', '04_product_gallery.sql']:
            sql = (ROOT / 'deploy/sql' / filename).read_text(encoding='utf-8')
            sql = re.sub(r'^--.*$', '', sql, flags=re.MULTILINE)
            for statement in sql.split(';'):
                if statement.strip():
                    self.execute(statement)
        self.seeds = importer.seed_products()
        self.records = {r['slug']: r for r in importer.read(ROOT / 'assets/localization/contents.json')
                        if r['locale'] == 'ru' and r['kind'] == 'product'}
        original = importer.api.mysql
        self.addCleanup(setattr, importer.api, 'mysql', original)
        importer.api.mysql = self.import_sql

    def drop_database(self):
        assert re.fullmatch(r'hml_seed_test_[0-9a-f]{32}', self.database)
        self.execute('DROP DATABASE `' + self.database + '`')

    def execute(self, sql, args=None):
        with self.db.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql, args)
            return cursor.fetchall()

    def import_sql(self, sql):
        rows = []
        for statement in sql.split(';'):
            if statement.strip():
                rows = self.execute(statement)
        return str(next(iter(rows[0].values()))) + '\n'

    def product(self, slug):
        row = self.execute('SELECT * FROM cms_content WHERE slug=%s', (slug,))[0]
        row['gallery'] = json.loads(row['gallery_json']) if row['gallery_json'] else []
        row['publishedAt'] = row['published_at'].strftime('%Y-%m-%d %H:%M:%S')
        return row

    def test_fresh_seed_upgrade_and_repeat(self):
        self.assertEqual(len(self.seeds), 10)
        recovered_covers = 0
        for slug, seed in self.seeds.items():
            with self.subTest(slug=slug):
                previous, record = self.product(slug), self.records[slug]
                self.assertTrue(importer.upgrade_seed(previous, record, seed))
                saved = self.product(slug)
                self.assertEqual(saved['id'], previous['id'])
                for field in ['title', 'summary', 'body', 'cover', 'gallery', 'status', 'publishedAt']:
                    self.assertEqual(saved[field], record[field], field)
                recovered_covers += bool(saved['cover'])
                self.assertFalse(importer.upgrade_seed(saved, record, seed))
                self.assertEqual(self.product(slug), saved)
        self.assertEqual(recovered_covers, 7)

    def test_manual_and_concurrent_edits_are_preserved(self):
        slug = 'shower-rooms'
        baseline = self.product(slug)
        edits = {'title': 'Изменено вручную', 'summary': 'Manual summary', 'body': 'Manual body',
                 'cover': '/profile/manual.jpg', 'gallery_json': '[{"url":"/profile/manual.jpg"}]',
                 'category': 'wine-cabinets', 'status': 'draft',
                 'published_at': '2025-01-01 12:00:00', 'updated_at': '2025-02-01 12:00:00'}
        for column, value in edits.items():
            with self.subTest(field=column):
                self.execute('UPDATE cms_content SET `' + column + '`=%s WHERE id=%s', (value, baseline['id']))
                edited = self.product(slug)
                # A stale list response must not overwrite a change made after the list was fetched.
                self.assertFalse(importer.upgrade_seed(baseline, self.records[slug], self.seeds[slug]))
                self.assertFalse(importer.upgrade_seed(edited, self.records[slug], self.seeds[slug]))
                self.assertEqual(self.product(slug), edited)
                self.execute('UPDATE cms_content SET `' + column + '`=%s, updated_at=%s WHERE id=%s',
                             (baseline[column], baseline['updated_at'], baseline['id']))

    def test_non_seed_and_missing_seed_are_preserved(self):
        previous = self.product('shower-rooms')
        record = self.records['shower-rooms']
        self.assertFalse(importer.upgrade_seed(previous, record, None))
        self.execute("UPDATE cms_content SET locale='en' WHERE id=%s", (previous['id'],))
        self.assertFalse(importer.upgrade_seed(previous, record, self.seeds['shower-rooms']))
        self.assertEqual(self.product('shower-rooms')['locale'], 'en')

    def test_import_cache_can_be_reopened(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'cache.json'
            data = {'ru/product/shower-rooms': self.records['shower-rooms']}
            importer.write(path, data)
            self.assertEqual(importer.read(path), data)


if __name__ == '__main__':
    unittest.main(verbosity=2)
