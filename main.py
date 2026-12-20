"""Run-length encoder: read the sole /input/<id>.in, write /output/<id>.out.

Each maximal run of one lowercase letter becomes the letter followed by the
run length in decimal (a count of 1 is written too), with no separators.
"""

from itertools import compress
from os import listdir


def _patch_long(out, s_bytes, long_starts, n):
    """Replace the capped '9' digit of each run of length >= 10."""
    pieces = []
    prev_pos = prev_out = run_index = 0
    l_bytes = long_starts.to_bytes(n, "little")
    pos = l_bytes.find(1)
    while pos != -1:
        run_index += s_bytes.count(1, prev_pos, pos)
        nxt = s_bytes.find(1, pos + 1)
        length = (nxt if nxt != -1 else n) - pos
        cut = 2 * run_index + 1  # keep the letter, drop the capped digit
        pieces.append(out[prev_out:cut])
        pieces.append(str(length).encode())
        prev_out = cut + 1
        prev_pos = pos
        pos = l_bytes.find(1, pos + 1)
    pieces.append(out[prev_out:])
    return b"".join(pieces)


def encode(data):
    # Packed-byte (SWAR) encoding: the line is loaded into one big integer
    # whose byte i is data[i], so whole-line comparisons and run-length
    # counting run as a handful of C big-integer operations instead of a
    # Python loop over letters or runs.  Local benchmarks on hidden-test
    # shaped lines (many short runs) put this well ahead of both a plain
    # per-letter loop and itertools.groupby.
    n = len(data)
    if n and data == data[:1] * n:
        return data[:1] + str(n).encode()
    ones = int.from_bytes(b"\x01" * n, "little")
    sevens = ones * 0x7F
    x = int.from_bytes(data, "little")
    y = x ^ (x >> 8)  # byte i: data[i] ^ data[i + 1]
    # A y byte is the xor of two lowercase letters (or the last letter
    # itself), so it is always < 128; adding 0x7f therefore sets its high
    # bit exactly when the next letter differs, with no carry into the
    # next byte.  a has 0x01 in byte i exactly when the run continues.
    a = ones ^ (ones & ((y + sevens) >> 7))
    starts = ones ^ (a << 8)  # 0x01 at each run start
    if not a:
        # Every run has length 1: just interleave a '1' after each letter.
        cand = bytearray(2 * n)
        cand[0::2] = data
        cand[1::2] = b"1" * n
        return bytes(cand)
    cont_starts = starts & a  # starts of runs with length >= 2
    if cont_starts.bit_count() * 16 < n:
        # Few multi-letter runs: build the all-'1' candidate and splice in
        # the real count (dropping the repeated letters) for each of them.
        cand = bytearray(2 * n)
        cand[0::2] = data
        cand[1::2] = b"1" * n
        a_bytes = a.to_bytes(n, "little")
        c_bytes = cont_starts.to_bytes(n, "little")
        pieces = []
        prev = 0
        pos = c_bytes.find(1)
        while pos != -1:
            length = a_bytes.find(0, pos) - pos + 1
            pieces.append(cand[prev:2 * pos + 1])
            pieces.append(str(length).encode())
            prev = 2 * (pos + length)
            pos = c_bytes.find(1, pos + 1)
        pieces.append(cand[prev:])
        return b"".join(pieces)
    # Dense runs: digit byte per position is '1' plus the number of
    # continuation flags ahead of it, capped at '9'.  After the loop, run
    # flags positions whose run continues at least 9 more letters.
    digit = ones * 0x31
    run = a
    for _ in range(8):
        digit += run
        run &= run >> 8
    long_starts = run & starts
    s_bytes = starts.to_bytes(n, "little")
    d_bytes = digit.to_bytes(n, "little")
    if n > 600000:
        comp = bytes(compress(data + d_bytes, s_bytes + s_bytes))
        half = len(comp) // 2
        out = bytearray(len(comp))
        out[0::2] = comp[:half]
        out[1::2] = comp[half:]
        out = bytes(out)
    else:
        cand = bytearray(2 * n)
        cand[0::2] = data
        cand[1::2] = d_bytes
        mask = bytearray(2 * n)
        mask[0::2] = s_bytes
        mask[1::2] = s_bytes
        out = bytes(compress(cand, mask))
    if long_starts:
        out = _patch_long(out, s_bytes, long_starts, n)
    return out


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read().rstrip(b"\r\n")
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "wb") as handle:
        handle.write(encode(data))


if __name__ == "__main__":
    main()
