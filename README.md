# Fastest Run-Length Encoder

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/xieerbtanm-ship-it/fast-rle-encoder/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/xieerbtanm-ship-it/fast-rle-encoder/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the make.fun bounty "Fastest Run-Length Encoder": encode one line
of lowercase letters as run-length pairs (`aaabbc` -> `a3b2c1`), ranked by
CPU time among fully correct entries.

`main.py` reads the sole `/input/<id>.in` file and writes the encoding to
`/output/<id>.out`. Instead of a per-letter Python loop, it packs the line
into one big integer (one byte per letter) and derives run-start flags and
capped run-length digits with a handful of whole-line SWAR-style big-integer
operations, then selects the letter/digit pairs at run starts with
`itertools.compress`. Fast paths cover a single run, all-length-1 runs, and
lines with only a few multi-letter runs; runs of length 10 or more get their
exact count spliced in afterwards.

Python 3.13, standard library only.
