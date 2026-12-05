'''Minimal Keccak-256 implementation for Ethereum ABI signatures.'''

MASK = (1 << 64) - 1
RATE = 136

ROTATION = (
    (0, 36, 3, 41, 18),
    (1, 44, 10, 45, 2),
    (62, 6, 43, 15, 61),
    (28, 55, 25, 21, 56),
    (27, 20, 39, 8, 14),
)

ROUND_CONSTANTS = (
    0x0000000000000001,
    0x0000000000008082,
    0x800000000000808a,
    0x8000000080008000,
    0x000000000000808b,
    0x0000000080000001,
    0x8000000080008081,
    0x8000000000008009,
    0x000000000000008a,
    0x0000000000000088,
    0x0000000080008009,
    0x000000008000000a,
    0x000000008000808b,
    0x800000000000008b,
    0x8000000000008089,
    0x8000000000008003,
    0x8000000000008002,
    0x8000000000000080,
    0x000000000000800a,
    0x800000008000000a,
    0x8000000080008081,
    0x8000000000008080,
    0x0000000080000001,
    0x8000000080008008,
)


def _rol(value, shift):
    if shift == 0:
        return value & MASK
    return ((value << shift) | (value >> (64 - shift))) & MASK


def _permute(state):
    for rc in ROUND_CONSTANTS:
        columns = [
            state[x][0] ^ state[x][1] ^ state[x][2] ^ state[x][3] ^ state[x][4]
            for x in range(5)
        ]
        delta = [
            columns[(x - 1) % 5] ^ _rol(columns[(x + 1) % 5], 1)
            for x in range(5)
        ]
        for x in range(5):
            for y in range(5):
                state[x][y] ^= delta[x]
        lanes = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                lanes[y][(2 * x + 3 * y) % 5] = _rol(state[x][y], ROTATION[x][y])
        for x in range(5):
            for y in range(5):
                state[x][y] = (
                    lanes[x][y]
                    ^ ((~lanes[(x + 1) % 5][y]) & lanes[(x + 2) % 5][y])
                ) & MASK
        state[0][0] ^= rc
        state[0][0] &= MASK


def _pad(data):
    remainder = len(data) % RATE
    pad_len = RATE - remainder
    if pad_len == 1:
        return bytes(data) + bytes([0x81])
    return bytes(data) + bytes([0x01]) + bytes([0x00]) * (pad_len - 2) + bytes([0x80])


def keccak256(data):
    '''Return the 32-byte Keccak-256 digest of data.'''
    padded = _pad(data)
    state = [[0] * 5 for _ in range(5)]
    for offset in range(0, len(padded), RATE):
        block = padded[offset:offset + RATE]
        for index in range(RATE // 8):
            lane = int.from_bytes(block[index * 8:(index + 1) * 8], 'little')
            state[index % 5][index // 5] ^= lane
        _permute(state)
    digest = bytearray()
    for index in range(4):
        digest.extend(state[index % 5][index // 5].to_bytes(8, 'little'))
    return bytes(digest)
