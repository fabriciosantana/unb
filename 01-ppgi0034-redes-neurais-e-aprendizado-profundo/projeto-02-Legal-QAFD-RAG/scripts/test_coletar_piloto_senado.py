"""Boundary checks for historical reconstruction and immutable source reuse."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from coletar_piloto_senado import Collector, article, original_text, sha, write_json


class PilotTests(unittest.TestCase):
    def test_original_reconstruction_excludes_later_and_restored_versions(self):
        node = {'workExample': [
            {'legislationDate': '2021-04-01', 'name': 'Art. 191.', 'text': 'Texto original'},
            {'legislationDate': '2023-03-31', 'text': 'Texto alterado'},
            {'legislationDate': '2023-08-03', 'text': 'Texto restaurado'}],
            'hasPart': [{'workExample': {'legislationDate': '2023-03-31', 'text': 'Inciso inserido'}}]}
        self.assertEqual(original_text(node, '2021-04-01'), 'Art. 191. Texto original')

    def test_ambiguous_same_date_versions_are_not_silently_selected(self):
        node = {'workExample': [{'legislationDate': '2021-04-01', 'text': t} for t in ['A', 'B']]}
        with self.assertRaises(ValueError):
            original_text(node, '2021-04-01')

    def test_article_66_does_not_absorb_66_a(self):
        text = '<p>Art. 66. Execução fiel.</p><p>Art. 66-A. Outra obrigação.</p><p>Art. 67. Fiscalização.</p>'
        self.assertEqual(article(text, 'art-66'), 'Art. 66. Execução fiel.')

    def test_original_article_request_does_not_start_at_66_a(self):
        self.assertEqual(article('Art. 66-A. Outra obrigação.', 'art-66'), '')

    def test_offline_reuse_detects_corruption_without_http(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root/'snapshot.json'
            body = b'{"ok": true}'
            path.write_bytes(body)
            write_json(root/'manifesto-piloto-senado.json', {'sources': [{'source_id': 'fixture', 'snapshot': 'snapshot.json', 'sha256': sha(body), 'bytes': len(body), 'official_url': 'https://example.org/fixture'}], 'errors': []})
            with patch('coletar_piloto_senado.urlopen', side_effect=AssertionError('Unexpected HTTP')):
                collector = Collector(root, offline=True)
                self.assertEqual(collector.get('fixture','senado','https://example.org/fixture','.json','fixture')[0], body)
                path.write_bytes(b'{}')
                with self.assertRaises(ValueError):
                    collector.get('fixture','senado','https://example.org/fixture','.json','fixture')
                with self.assertRaises(FileNotFoundError):
                    collector.get('absent','senado','https://example.org/absent','.json','fixture')


if __name__ == '__main__':
    unittest.main()
