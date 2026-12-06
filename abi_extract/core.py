'''ABI parsing and selector extraction helpers.'''

import json
from pathlib import Path

from .keccak import keccak256


def canonical_type(param):
    '''Return the canonical ABI type for one parameter.'''
    typ = param.get('type')
    if not isinstance(typ, str):
        raise ValueError('ABI parameter is missing a type')
    if typ.startswith('tuple'):
        suffix = typ[5:]
        components = param.get('components', [])
        inner = ','.join(canonical_type(item) for item in components)
        return f'({inner}){suffix}'
    return typ


def signature(entry):
    '''Build the canonical signature for a function or event entry.'''
    name = entry.get('name')
    if not isinstance(name, str) or not name:
        raise ValueError('ABI entry is missing a name')
    inputs = entry.get('inputs', [])
    joined = ','.join(canonical_type(param) for param in inputs)
    return f'{name}({joined})'


def selector_for(entry):
    '''Return the four-byte function selector as a hex string.'''
    digest = keccak256(signature(entry).encode('utf-8')).hex()
    return '0x' + digest[:8]


def topic_for(entry):
    '''Return the full event topic as a hex string.'''
    digest = keccak256(signature(entry).encode('utf-8')).hex()
    return '0x' + digest


def load_abi(path):
    '''Read an ABI JSON file and return its entry list.'''
    raw = Path(path).read_text(encoding='utf-8')
    data = json.loads(raw)
    if isinstance(data, dict):
        data = data.get('abi')
    if not isinstance(data, list):
        raise ValueError('ABI JSON must be a list or an object with an abi list')
    return data


def extract(abi, selectors=True, topics=True):
    '''Collect selectors and topics from ABI entries.'''
    functions = []
    events = []
    for entry in abi:
        if not isinstance(entry, dict):
            raise ValueError('ABI entries must be objects')
        kind = entry.get('type')
        if kind == 'function' and selectors:
            functions.append({
                'name': entry.get('name'),
                'signature': signature(entry),
                'selector': selector_for(entry),
            })
        elif kind == 'event' and topics:
            events.append({
                'name': entry.get('name'),
                'signature': signature(entry),
                'topic': topic_for(entry),
            })
    return {'functions': functions, 'events': events}
