"""Fake in-house partner: reads T.csv, writes flux.csv. Plain Python, any
language works the same — this file is the contract demo, not the product.

Contract (files, cwd = exchange dir):
  in : T.csv     node_id,value  (one column of temperatures)
  out: flux.csv  node_id,value  (q = k * T, k arbitrary — stand-in physics)
Exit 0 = success; nonzero + stderr text is surfaced in the WELSIM error log.
"""
import sys

k = 2.5
try:
    with open("T.csv") as fin, open("flux.csv", "w") as fout:
        header = fin.readline()                       # pass header through if present
        if header and not header[0].isdigit():
            fout.write(header)
        for line in fin:
            node, _, value = line.partition(",")
            fout.write(f"{node},{k * float(value):.6g}\n")
except FileNotFoundError as e:
    print(f"fake_solver: {e}", file=sys.stderr)
    sys.exit(2)
