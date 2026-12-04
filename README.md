# 🧊 Cube Arena

**An on-chain Rubik's cube tournament on gno.land.** The realm scrambles the cube, players commit a secret solution, then reveal it. The realm replays every move on its own cube model, and the **shortest valid solution wins the GNOT pot**. No oracle, no server, no admin. gnoweb is the whole UI.

Built by **souzool** for the Gnome Tavern Hackathon (Gno.land × DoraHacks), Onyx testnet (`onyx-1`). Testnet only.

**Live on Onyx testnet:** https://onyx.testnets.gno.land/r/g1j5afdfxcnz4d6qhfp2rkm7cnulrf60a4z8whxr/cubearena — Genesis Round (round 1) is open with a 1 GNOT pot.

## Why it's interesting

- **A real cube engine in Gno.** `p/cube` is a reusable pure package: 54-facelet state in Kociemba order (URFDLB), Singmaster parsing, half-turn-metric counting, deterministic scrambles, and an SVG renderer. Permutation tables are generated from a 3D sticker model (`tools/gen_tables.py`) and cross-checked: `R` matches the Kociemba reference string, `(R U R' U')×6` is identity, `R U` has order 105.
- **Fair without an oracle.** Scramble seed = sha256(chain id, height, block time, creator, round id, entropy pool). The pool mixes in every salt revealed in earlier rounds, which nobody knew in advance.
- **Commit-reveal that can't be copied.** Commitment = sha256(`round|moves|salt|address`). The address is inside the hash, so copying a rival's commitment, or even their revealed moves, gets you nothing (tested).
- **Trustless payout.** Entry fees and sponsorships sit in the realm; anyone can call `Finalize`, which pays the winner. Ties go to the earlier commit. No solves: the pot returns to the creator.
- **Play in the browser for free.** Append `?moves=R U R'` to a round page and gnoweb redraws the cube from chain state. No transaction.
- **Bots and AI agents welcome.** `ScrambleState(id)` returns the facelet string any solver takes; `Preview(id, moves)` checks a candidate via `qeval`.

## Layout

```
p/cube/          pure package: model, scramble, SVG (+ tests)
r/arena/         realm: rounds, commit/reveal, payout, Render (+ tests)
tools/commit.py  compute your commitment locally
tools/gen_tables.py  regenerates and verifies the permutation tables
deploy.sh        deploy both packages under your own g1 namespace
```

## Play

1. Open a round page, e.g. `/r/<addr>/cubearena:round/1`. Copy the facelet string into any solver (or solve by hand).
2. `python3 tools/commit.py 1 "R U R' ..." <your g1 address>` prints a salt and the hash.
3. Call `Commit(roundID, hash)` (attach the entry fee if the round has one).
4. After the commit window: `Reveal(roundID, moves, salt)`.
5. After the reveal window: anyone calls `Finalize(roundID)`.

## Realm API

| Function | Who | What |
|---|---|---|
| `OpenRound(title, commitMinutes, revealMinutes, entryFee)` | anyone, `-send` to sponsor | new round, scramble derived on-chain |
| `Sponsor(roundID)` | anyone, `-send` | add to pot |
| `Commit(roundID, hash)` | player | first commit pays entry fee; may re-commit in window |
| `Reveal(roundID, moves, salt)` | player | hash check + on-chain replay; returns move count |
| `Finalize(roundID)` | anyone | pays winner (or creator if no solve) |
| `ScrambleState`, `Preview`, `CommitHash` | read-only | for bots, agents and tooling |

## Develop

```
gno test ./...    # 11 tests, all passing on gno v1.8.1
gno lint ./...
```

## Deploy

```
gnokey add mykey                 # keep the mnemonic private
# get testnet GNOT from the Onyx faucet
./deploy.sh mykey g1youraddress
```

## Notes and limits

- Block-derived seeds are not unpredictable to a block proposer; the entropy pool and commit-reveal limit the impact, and the scramble length (25 moves) makes optimal solutions ~18–20 moves regardless. Swapping in verifiable drand randomness (being upstreamed to gno as `p/drand`) is the planned upgrade.
- Gas grows with move count (~0.2M gas per move); the 200-move cap bounds it.
