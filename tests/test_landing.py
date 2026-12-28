import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self.lang = None
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html': self.lang = attrs.get('lang')
        if tag == 'a': self.links.append(attrs.get('href', ''))

class LandingTest(unittest.TestCase):
    def test_honest_spanish_pilot_and_contact(self):
        html = Path('index.html').read_text(encoding='utf-8')
        page = Page(); page.feed(html)
        self.assertEqual(page.lang, 'es')
        for phrase in ('Aún no disponible', 'no funciones disponibles hoy', 'No existe todavía un verificador', 'El piloto aún no está disponible', 'mensaje será público', 'No incluyas patente'):
            self.assertIn(phrase, html)
        self.assertTrue(any(link.startswith('https://github.com/thisisnotalbert/multa-mvp/issues/new?') for link in page.links))

    def test_fleet_pilot_only_requests_process_feedback(self):
        html = Path('index.html').read_text(encoding='utf-8')
        page = Page()
        page.feed(html)
        self.assertEqual(len(page.links), 1)
        url = urlsplit(page.links[0])
        self.assertEqual((url.scheme, url.netloc, url.path),
                         ('https', 'github.com', '/thisisnotalbert/multa-mvp/issues/new'))
        params = parse_qs(url.query)
        self.assertIn('flotas pequeñas', params['title'][0])
        for phrase in ('entre jurisdicciones', 'te cuesta más', 'pública', 'No incluyas'):
            self.assertIn(phrase, params['body'][0])
        self.assertIn('requiere una cuenta de GitHub', html)
        self.assertIn('ejemplo es ficticio', html)
        self.assertNotIn('<form', html.lower())


if __name__ == '__main__': unittest.main()
