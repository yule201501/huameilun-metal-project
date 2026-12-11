"""Build the Russian records in assets/localization/contents.json from the English source records and the
Russian translations beside them (product-translations, news-translations, technical-translations, russian-gallery).

Run this after editing those files and before scripts/import-localized-content.py. The other languages' records
in contents.json are left as they are; this edition imports Russian only."""
from pathlib import Path
import json, re
ROOT = Path(__file__).resolve().parents[1]
LOC = ROOT / 'assets/localization'
SHARED = {'clientBody', 'generalBody', 'outdoorExtra', 'home', 'commercial', 'source', 'illustrationSource', 'titles'}
FAMILY = {'Residential sheet metal collection': 'home', 'Commercial sheet metal collection': 'commercial'}
CJK = re.compile('[\u3400-\u9fff]')

def read(name):
    return json.loads((LOC / name).read_text(encoding='utf-8'))

def build():
    products = read('product-translations.json')['ru']
    articles = {**read('news-translations.json'), **read('technical-translations.json')}
    gallery = read('russian-gallery.json')
    client = [slug for slug in products if slug not in SHARED]
    records = []
    for row in read('source-content.json'):
        if row['locale'] != 'en':
            continue
        slug = row['slug']
        captions = gallery['captions'].get(slug, [])  # products without images have no list
        assert len(captions) == len(row['gallery']), (slug, len(captions), len(row['gallery']))
        images = [{'url': image['url'], 'caption': captions[index], 'source': gallery['sources'].get(image['source'], image['source']),
                   'sourcePage': image['sourcePage'], 'reference': image['reference']} for index, image in enumerate(row['gallery'])]
        if row['kind'] == 'product':
            title = products['titles'][slug]
            summary = products[slug] if slug in client else products[FAMILY[row['summary']]]
            body = summary + '\n\n' + products['clientBody'] if slug in client else products['generalBody']
            if slug == 'outdoor-kitchens':
                body += ' ' + products['outdoorExtra']
        else:
            title, summary, body = articles[slug]['ru']
        for text in [title, summary, body] + captions:
            assert not CJK.search(text), (slug, 'Chinese characters left')
        assert len(title) <= 200 and len(summary) <= 600 and len(body) <= 20000, (slug, 'text too long')
        for image in images:
            assert len(image['caption']) <= 300 and len(image['source']) <= 300, (slug, 'caption or source too long')
        # File names of third-party catalogs stay in their original language; every other source is translated.
        for image, original in zip(images, row['gallery']):
            assert not CJK.search(image['source']) or image['source'] == original['source'], (slug, image['source'])
        record = {'kind': row['kind'], 'locale': 'ru', 'slug': slug, 'category': row['category'], 'title': title, 'summary': summary,
                  'body': body, 'cover': row['cover'], 'status': row['status'], 'publishedAt': row['publishedAt'], 'gallery': images}
        records.append(record)
    return records

def main():
    records = build()
    target = LOC / 'contents.json'
    raw = target.read_bytes().decode('utf-8')
    newline = '\r\n' if '\r\n' in raw else '\n'
    text = raw.replace('\r\n', '\n')
    existing = json.loads(text)
    assert json.dumps(existing, ensure_ascii=False, indent=2) + '\n' == text, 'unexpected contents.json formatting'
    order = [(r['kind'], r['slug']) for r in existing if r['locale'] == existing[0]['locale']]
    lookup = {(r['kind'], r['slug']): r for r in records}
    assert set(order) == set(lookup) and len(records) == len(order), ('records differ from the other languages', sorted(set(order) ^ set(lookup)))
    russian = [lookup[key] for key in order]
    counts = {kind: sum(r['kind'] == kind for r in russian) for kind in ('product', 'news', 'case')}
    assert counts == {'product': 17, 'news': 3, 'case': 3}, counts
    merged = [r for r in existing if r['locale'] != 'ru'] + russian
    target.write_bytes((json.dumps(merged, ensure_ascii=False, indent=2) + '\n').replace('\n', newline).encode('utf-8'))
    print('contents.json:', len(merged), 'records; Russian:', len(russian), counts)

if __name__ == '__main__':
    main()
