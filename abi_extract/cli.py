'''Command line interface for ABI selector extraction.'''

import argparse
import json
import sys
from pathlib import Path

from .core import extract, load_abi


def build_parser():
    '''Create the argument parser.'''
    parser = argparse.ArgumentParser(
        prog='abiextract',
        description='Extract selectors and topics from an ABI JSON file.',
    )
    parser.add_argument('abi', type=Path, help='Path to the ABI JSON file')
    parser.add_argument('--selectors', action='store_true', help='Print function selectors')
    parser.add_argument('--topics', action='store_true', help='Print event topics')
    parser.add_argument('--json', action='store_true', dest='as_json', help='Emit JSON instead of text')
    parser.add_argument('--output', type=Path, help='Write output to this path')
    return parser


def format_text(result):
    '''Render extracted entries as plain text lines.'''
    lines = []
    for item in result['functions']:
        lines.append(item['signature'] + ' ' + item['selector'])
    for item in result['events']:
        lines.append(item['signature'] + ' ' + item['topic'])
    return chr(10).join(lines)


def main(argv=None):
    '''Run the CLI and return a process exit code.'''
    args = build_parser().parse_args(argv)
    neither = not (args.selectors or args.topics)
    want_selectors = args.selectors or neither
    want_topics = args.topics or neither
    try:
        abi = load_abi(args.abi)
        result = extract(abi, selectors=want_selectors, topics=want_topics)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'abiextract: {exc}', file=sys.stderr)
        return 1
    if args.as_json:
        payload = json.dumps(result, indent=2) + chr(10)
    else:
        payload = format_text(result)
        if payload:
            payload += chr(10)
    if args.output:
        args.output.write_text(payload, encoding='utf-8')
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
