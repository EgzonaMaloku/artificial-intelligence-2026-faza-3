# Rezultatet e ekzekutimit

Python 3.12.10, Windows 11. Vlerësimi është nga këndi i të bardhit (+ e bardha më mirë).

## Pozicioni fillestar

```
  +---+---+---+---+---+---+---+---+
8 |   |   |   |   |   |   |   |   |
  +---+---+---+---+---+---+---+---+
7 |   |   |   |   |   | p | k |   |
  +---+---+---+---+---+---+---+---+
6 |   |   |   |   |   |   | p |   |
  +---+---+---+---+---+---+---+---+
5 |   |   |   | q |   |   |   |   |
  +---+---+---+---+---+---+---+---+
4 |   |   |   | P |   |   |   |   |
  +---+---+---+---+---+---+---+---+
3 |   |   |   |   |   | Q |   |   |
  +---+---+---+---+---+---+---+---+
2 |   |   |   |   |   | P | K |   |
  +---+---+---+---+---+---+---+---+
1 |   |   |   |   |   |   |   |   |
  +---+---+---+---+---+---+---+---+
    a   b   c   d   e   f   g   h
```

| Elementi i vlerësimit (statik) | Vlera |
|---|---|
| material | +0.00 |
| pozicioni i figurave | +0.25 |
| siguria e mbretit | -0.02 |
| avantazhi pozicional | -0.13 |
| **gjithsej** | **+0.10** |

## White to Move

FEN: `8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1`

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Evaluation Score | Principal Variation |
|---|---|---|---|---|---|---|
| 1 | MiniMax | 9 | 0.8 | Qxd5 | +9.38 | 1. Qxd5 |
| 1 | Alpha-Beta | 9 | 0.8 | Qxd5 | +9.38 | 1. Qxd5 |
| 2 | MiniMax | 214 | 19.3 | Qxd5 | +9.30 | 1. Qxd5 Kh7 |
| 2 | Alpha-Beta | 147 | 13.0 | Qxd5 | +9.30 | 1. Qxd5 Kh7 |
| 3 | MiniMax | 4,547 | 416.9 | Qxd5 | +10.01 | 1. Qxd5 f6 2. Kf3 |
| 3 | Alpha-Beta | 873 | 77.9 | Qxd5 | +10.01 | 1. Qxd5 f6 2. Kf3 |
| 4 | MiniMax | 109,986 | 10,036.3 | Qxd5 | +9.64 | 1. Qxd5 Kg8 2. Kf3 Kh7 |
| 4 | Alpha-Beta | 9,986 | 904.8 | Qxd5 | +9.64 | 1. Qxd5 Kg8 2. Kf3 Kh7 |

**Përmirësimi nga Alpha-Beta**

| Thellësia | Nyje MiniMax | Nyje Alpha-Beta | Nyje të kursyera | Përshpejtimi (koha) | Degë të prera |
|---|---|---|---|---|---|
| 1 | 9 | 9 | 0.0% | 1.0x | 0 |
| 2 | 214 | 147 | 31.3% | 1.5x | 3 |
| 3 | 4,547 | 873 | 80.8% | 5.3x | 119 |
| 4 | 109,986 | 9,986 | 90.9% | 11.1x | 637 |

**Shtesë: Alpha-Beta me renditje të lëvizjeve (MVV-LVA, marrjet të parat)**

| Thellësia | Nyje | Koha (ms) | Nyje të kursyera ndaj MiniMax | Best Move | Score |
|---|---|---|---|---|---|
| 1 | 9 | 0.8 | 0.0% | Qxd5 | +9.38 |
| 2 | 25 | 2.0 | 88.3% | Qxd5 | +9.30 |
| 3 | 111 | 8.0 | 97.6% | Qxd5 | +10.01 |
| 4 | 444 | 29.3 | 99.6% | Qxd5 | +9.64 |

## Black to Move

FEN: `8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 b - - 0 1`

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move | Evaluation Score | Principal Variation |
|---|---|---|---|---|---|---|
| 1 | MiniMax | 29 | 2.7 | Qxf3+ | -9.65 | 1... Qxf3+ |
| 1 | Alpha-Beta | 29 | 2.8 | Qxf3+ | -9.65 | 1... Qxf3+ |
| 2 | MiniMax | 508 | 48.6 | Qg5+ | +0.19 | 1... Qg5+ 2. Kf1 |
| 2 | Alpha-Beta | 309 | 29.4 | Qg5+ | +0.19 | 1... Qg5+ 2. Kf1 |
| 3 | MiniMax | 12,720 | 1,219.3 | Qxd4 | -2.67 | 1... Qxd4 2. Kh1 Qxf2 |
| 3 | Alpha-Beta | 3,839 | 354.0 | Qxd4 | -2.67 | 1... Qxd4 2. Kh1 Qxf2 |
| 4 | MiniMax | 289,748 | 37,680.5 | Qxd4 | -0.97 | 1... Qxd4 2. Kg1 Qa1+ 3. Qd1 |
| 4 | Alpha-Beta | 19,368 | 1,853.9 | Qxd4 | -0.97 | 1... Qxd4 2. Kg1 Qa1+ 3. Qd1 |

**Përmirësimi nga Alpha-Beta**

| Thellësia | Nyje MiniMax | Nyje Alpha-Beta | Nyje të kursyera | Përshpejtimi (koha) | Degë të prera |
|---|---|---|---|---|---|
| 1 | 29 | 29 | 0.0% | 1.0x | 0 |
| 2 | 508 | 309 | 39.2% | 1.7x | 24 |
| 3 | 12,720 | 3,839 | 69.8% | 3.4x | 169 |
| 4 | 289,748 | 19,368 | 93.3% | 20.3x | 2,834 |

**Shtesë: Alpha-Beta me renditje të lëvizjeve (MVV-LVA, marrjet të parat)**

| Thellësia | Nyje | Koha (ms) | Nyje të kursyera ndaj MiniMax | Best Move | Score |
|---|---|---|---|---|---|
| 1 | 29 | 2.8 | 0.0% | Qxf3+ | -9.65 |
| 2 | 90 | 8.2 | 82.3% | Qg5+ | +0.19 |
| 3 | 593 | 54.3 | 95.3% | Qxd4 | -2.67 |
| 4 | 1,935 | 261.3 | 99.3% | Qxd4 | -0.97 |
