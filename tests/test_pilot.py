import unittest
from html.parser import HTMLParser
from pathlib import Path


class ExampleTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.tags = []
        self.content = []

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.in_table = True
        if self.in_table:
            self.tags.append((tag, dict(attrs)))

    def handle_endtag(self, tag):
        if tag == 'table':
            self.in_table = False

    def handle_data(self, data):
        if self.in_table and data.strip():
            self.content.append(data.strip())


class FleetExampleTest(unittest.TestCase):
    def test_landing_provides_an_accessible_example_to_try_locally(self):
        html = Path('index.html').read_text(encoding='utf-8')
        table = ExampleTable()
        table.feed(html)

        self.assertIn('Probá la planilla sin registrarte', html)
        self.assertIn('Copiá la tabla en una planilla local', html)
        self.assertIn(('caption', {}), table.tags)
        self.assertEqual([attrs.get('scope') for tag, attrs in table.tags if tag == 'th'],
                         ['col'] * 4)
        self.assertEqual(table.content[:5], [
            'Registro ficticio de revisiones de flota', 'Responsable',
            'Jurisdicción', 'Fecha de revisión', 'Estado',
        ])
        self.assertEqual(sum(tag == 'td' for tag, _ in table.tags), 8)
        self.assertEqual(sum(tag == 'time' and 'datetime' in attrs
                             for tag, attrs in table.tags), 2)

    def test_practice_steps_match_the_example_rows(self):
        html = Path('index.html').read_text(encoding='utf-8')
        table = ExampleTable()
        table.feed(html)

        self.assertIn('Copiá la tabla en una planilla local, con los encabezados y las dos filas.', html)
        self.assertIn('en la fila del Equipo B, cambiá «Requiere seguimiento» por «Revisado».', html)
        self.assertIn('La fila de Córdoba debería quedar primera.', html)
        self.assertEqual(table.content[5:], [
            'Equipo A', 'Córdoba', '10/03/2026', 'Revisado',
            'Equipo B', 'Santa Fe', '12/03/2026', 'Requiere seguimiento',
        ])
        review_dates = [attrs['datetime'] for tag, attrs in table.tags if tag == 'time']
        self.assertLess(review_dates[0], review_dates[1])
