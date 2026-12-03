#!/usr/bin/env python3
"""Compute a Cube Arena commitment locally (never send your moves to a node before reveal).

usage: commit.py <roundID> "<moves>" <salt> <g1address>
"""
import hashlib, sys, secrets
if len(sys.argv) == 4:
    rid, moves, addr = sys.argv[1], sys.argv[2], sys.argv[3]; salt = secrets.token_hex(8)
elif len(sys.argv) == 5:
    rid, moves, salt, addr = sys.argv[1:5]
else:
    sys.exit(__doc__)
norm = " ".join(moves.split())
h = hashlib.sha256(f"{rid}|{norm}|{salt}|{addr}".encode()).hexdigest()
print("moves :", norm, f"({len(norm.split())} moves)")
print("salt  :", salt, " <- keep this, you need it to reveal")
print("hash  :", h)
