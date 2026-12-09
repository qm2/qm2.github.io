"""Index published HTML, omitting redirects and non-canonical duplicate pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urljoin
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://qm2.github.io/'
NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'


class Metadata(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.skip = False
        self.canonical = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta':
            if a.get('http-equiv', '').lower() == 'refresh':
                self.skip = True
            if a.get('name', '').lower() == 'robots' and 'noindex' in a.get('content', '').lower():
                self.skip = True
        if tag == 'link' and 'canonical' in a.get('rel', '').lower().split():
            self.canonical = a.get('href')


def build():
    urls = set()
    for path in [ROOT / 'index.html', *sorted((ROOT / 'museum-notes').rglob('*.html'))]:
        relative = path.relative_to(ROOT).as_posix()
        if relative.endswith('index.html'):
            relative = relative[:-len('index.html')]
        url = ORIGIN + quote(relative, safe='/')
        meta = Metadata(path.read_text())
        if meta.skip or (meta.canonical and urljoin(url, meta.canonical) != url):
            continue
        urls.add(url)
    ET.register_namespace('', NS)
    root = ET.Element(f'{{{NS}}}urlset')
    for url in sorted(urls):
        ET.SubElement(ET.SubElement(root, f'{{{NS}}}url'), f'{{{NS}}}loc').text = url
    ET.indent(root, space='  ')
    ET.ElementTree(root).write(ROOT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    print(f'Sitemap: {len(urls)} canonical HTML pages; no redirect URLs.')


if __name__ == '__main__':
    build()
