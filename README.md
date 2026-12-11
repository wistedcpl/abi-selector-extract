# abi-selector-extract

ABI Selector Extractor reads a contract ABI JSON file and prints Ethereum function selectors and event topics. It includes a small Keccak-256 implementation so the CLI stays dependency-free.

## Motivation

ABI files are easy to read but awkward to diff against selector tables. This tool turns the ABI into the exact four-byte selectors and thirty-two-byte event topics used by clients and indexers.

## Behavior

- Accepts a top-level JSON list or an object with an `abi` list.
- Canonicalizes tuple components, including tuple arrays such as `tuple[]`.
- `--selectors` prints function signatures with four-byte selectors.
- `--topics` prints event signatures with full topic hashes.
- With neither flag, both lists are printed.
- `--json` emits a structured object; `--output` writes to a file.
- Constructor, fallback, and receive entries are skipped.

## Usage

```sh
python -m abi_extract token.abi.json --selectors
```

Given an ABI with a `transfer` function and a `Transfer` event, the output starts with:

```text
transfer(address,uint256) 0xa9059cbb
Transfer(address,address,uint256) 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef
```

To inspect event topics only and write JSON:

```sh
python -m abi_extract token.abi.json --topics --json --output topics.json
```

## Edge cases

- Overloaded functions appear once per signature.
- Missing parameter names are fine; the type is what matters.
- Malformed ABI files exit with status 1 and a short error message.
- Empty result sets print nothing in text mode.

## Caveats

- Only `function` and `event` entries are extracted.
- The ABI must already contain canonical Solidity types.
- Output order follows the ABI file order.

## Tests

```sh
python -m unittest discover -s tests
```
