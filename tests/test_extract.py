import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from abi_extract.cli import main
from abi_extract.core import canonical_type, extract, selector_for, signature, topic_for
from abi_extract.keccak import keccak256


TRANSFER_FUNCTION = {
    'type': 'function',
    'name': 'transfer',
    'inputs': [
        {'name': 'to', 'type': 'address'},
        {'name': 'amount', 'type': 'uint256'},
    ],
}

TRANSFER_EVENT = {
    'type': 'event',
    'name': 'Transfer',
    'inputs': [
        {'name': 'from', 'type': 'address'},
        {'name': 'to', 'type': 'address'},
        {'name': 'value', 'type': 'uint256'},
    ],
}


class KeccakTests(unittest.TestCase):
    def test_empty_vector(self):
        self.assertEqual(
            keccak256(b'').hex(),
            'c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470',
        )


class SignatureTests(unittest.TestCase):
    def test_function_signature(self):
        self.assertEqual(signature(TRANSFER_FUNCTION), 'transfer(address,uint256)')

    def test_transfer_selector(self):
        self.assertEqual(selector_for(TRANSFER_FUNCTION), '0xa9059cbb')

    def test_transfer_event_topic(self):
        self.assertEqual(
            topic_for(TRANSFER_EVENT),
            '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
        )

    def test_tuple_array_canonical_type(self):
        param = {
            'type': 'tuple[]',
            'components': [
                {'name': 'owner', 'type': 'address'},
                {'name': 'amount', 'type': 'uint256'},
            ],
        }
        self.assertEqual(canonical_type(param), '(address,uint256)[]')


class ExtractTests(unittest.TestCase):
    def test_skips_non_callable_entries(self):
        abi = [TRANSFER_FUNCTION, TRANSFER_EVENT, {'type': 'constructor', 'inputs': []}]
        result = extract(abi)
        self.assertEqual(len(result['functions']), 1)
        self.assertEqual(len(result['events']), 1)
        self.assertEqual(result['functions'][0]['selector'], '0xa9059cbb')
        self.assertTrue(result['events'][0]['topic'].startswith('0xddf252ad'))


class CliTests(unittest.TestCase):
    def test_json_selector_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.abi.json'
            path.write_text(json.dumps([TRANSFER_FUNCTION, TRANSFER_EVENT]), encoding='utf-8')
            output = StringIO()
            with redirect_stdout(output):
                code = main([str(path), '--selectors', '--json'])
        self.assertEqual(code, 0)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload['functions'][0]['selector'], '0xa9059cbb')
        self.assertEqual(payload['events'], [])

    def test_default_prints_both_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.abi.json'
            path.write_text(json.dumps({'abi': [TRANSFER_FUNCTION, TRANSFER_EVENT]}), encoding='utf-8')
            output = StringIO()
            with redirect_stdout(output):
                code = main([str(path)])
        self.assertEqual(code, 0)
        self.assertIn('transfer(address,uint256) 0xa9059cbb', output.getvalue())
        self.assertIn('Transfer(address,address,uint256) 0xddf252ad', output.getvalue())
