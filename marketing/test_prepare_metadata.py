import unittest
from copy import deepcopy
from prepare_metadata import DATA, validate


class MetadataTests(unittest.TestCase):
    def test_current_localizations(self):
        validate(DATA)

    def test_limits(self):
        for field, limit in {'name': 30, 'subtitle': 30, 'keywords': 100, 'description': 4000, 'promotional_text': 170}.items():
            with self.subTest(field=field):
                data = deepcopy(DATA)
                data['vi'][field] = 'a' * (limit + 1)
                with self.assertRaises(ValueError):
                    validate(data)

    def test_keyword_utf8_limit(self):
        data = deepcopy(DATA)
        data['vi']['keywords'] = 'ế' * 34
        with self.assertRaises(ValueError):
            validate(data)

    def test_empty_required_fields(self):
        for field in ('name', 'subtitle', 'keywords', 'description'):
            with self.subTest(field=field):
                data = deepcopy(DATA)
                data['vi'][field] = ' '
                with self.assertRaises(ValueError):
                    validate(data)


if __name__ == '__main__':
    unittest.main()
