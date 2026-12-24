# Detyra 3 - MiniMax me Alpha-Beta Pruning në shah

## Problemi

Analizohet fundloja `8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8` në dy skenarë (luan e bardha, luan e
zeza): gjendet lëvizja optimale me MiniMax dhe me Alpha-Beta Pruning dhe krahasohet
performanca e tyre në thellësi të ndryshme.

![Pozicioni fillestar](grafiket/pozicioni.svg)

## File-at

```
chess_engine.py   rregullat e shahut: FEN, lëvizjet legale, shah/mat/pat, notacioni
evaluation.py     funksioni i vlerësimit
search.py         MiniMax dhe Alpha-Beta
main.py           eksperimentet, tabelat dhe grafikët
charts.py         vizatimi i tabelës dhe grafikëve (SVG)
results.md        rezultatet e plota të ekzekutimit
```

```
python main.py
python main.py --max-depth 5
python main.py --fen "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 b - - 0 1" --depth 6
```

Kërkohet Python 3.10 ose më i ri, pa paketa shtesë.

## Algoritmet

E bardha është **MAX**, e zeza **MIN**. MiniMax e ndërton tërë pemën deri në thellësinë
`d` (në gjysmë-lëvizje, ply), i vlerëson gjethet dhe vlerat i ngjit lart: MAX merr
maksimumin, MIN minimumin.

Alpha-Beta mban `α` (më e mira që MAX e ka të siguruar) dhe `β` (më e mira për MIN).
Kur `α ≥ β`, lëvizjet e mbetura të asaj nyjeje nuk kontrollohen, sepse kundërshtari nuk
do ta lejonte kurrë atë degë. Rezultati në rrënjë nuk ndryshon.

Të dy përdorin të njëjtin vlerësim dhe të njëjtën renditje lëvizjesh, prandaj japin
saktësisht të njëjtën lëvizje, vlerë dhe PV. `main.py` e kontrollon këtë në çdo thellësi.

Mati vlerësohet `±(100000 − ply)`, kështu që preferohet mati më i shpejtë. Pati është 0.
**Nodes Explored** numëron çdo pozicion të vizituar, përfshirë rrënjën dhe gjethet.

## Funksioni i vlerësimit

Në centipawn (100 = një ushtar), e bardha minus e zeza:

| Elementi | Si llogaritet |
|---|---|
| Materiali | P=100, N=320, B=330, R=500, Q=900 |
| Pozicioni i figurave | tabela 64-fushëshe për çdo figurë; mbreti kalon gradualisht nga tabela e mesit të lojës te ajo e fundlojës |
| Siguria e mbretit | +10 për çdo ushtar para mbretit; −8 për çdo fushë rreth tij të sulmuar dhe −20 për shah, kur kundërshtari ka mbretëreshë |
| Avantazhi pozicional | lëvizshmëria, ushtarët e kaluar, të dyfishuar, të izoluar, të mbrojtur, çifti i oficerëve |

## Rezultatet

| Skenari | Best Move (thellësia 4) | Evaluation Score | Principal Variation |
|---|---|---|---|
| White to Move | **Qxd5** | +9.64 | 1. Qxd5 Kg8 2. Kf3 Kh7 |
| Black to Move | **Qxd4** | −0.97 | 1... Qxd4 2. Kg1 Qa1+ 3. Qd1 |

### Tabela e krahasimit

**White to Move**

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move |
|---|---|---|---|---|
| 1 | MiniMax | 9 | 0.8 | Qxd5 |
| 1 | Alpha-Beta | 9 | 0.8 | Qxd5 |
| 2 | MiniMax | 214 | 19.3 | Qxd5 |
| 2 | Alpha-Beta | 147 | 13.0 | Qxd5 |
| 3 | MiniMax | 4,547 | 416.9 | Qxd5 |
| 3 | Alpha-Beta | 873 | 77.9 | Qxd5 |
| 4 | MiniMax | 109,986 | 10,036.3 | Qxd5 |
| 4 | Alpha-Beta | 9,986 | 904.8 | Qxd5 |

**Black to Move**

| Search Depth | Algorithm | Nodes Explored | Execution Time (ms) | Best Move |
|---|---|---|---|---|
| 1 | MiniMax | 29 | 2.7 | Qxf3+ |
| 1 | Alpha-Beta | 29 | 2.8 | Qxf3+ |
| 2 | MiniMax | 508 | 48.6 | Qg5+ |
| 2 | Alpha-Beta | 309 | 29.4 | Qg5+ |
| 3 | MiniMax | 12,720 | 1,219.3 | Qxd4 |
| 3 | Alpha-Beta | 3,839 | 354.0 | Qxd4 |
| 4 | MiniMax | 289,748 | 37,680.5 | Qxd4 |
| 4 | Alpha-Beta | 19,368 | 1,853.9 | Qxd4 |

Kohët varen nga kompjuteri; numri i nyjeve është gjithmonë i njëjtë.

![Nyjet, e bardha](grafiket/nodes_w.svg)
![Koha, e bardha](grafiket/time_w.svg)
![Nyjet, e zeza](grafiket/nodes_b.svg)
![Koha, e zeza](grafiket/time_b.svg)

## Analiza

**White to Move.** Mbretëresha e zezë në d5 është e pambrojtur dhe e sulmuar nga
mbretëresha në f3. `Qxd5` e fiton atë, dhe kjo gjendet që në thellësinë 1.

**Black to Move.** Lëvizja ndryshon me thellësinë:

- thellësia 1: `Qxf3+` duket sikur fiton mbretëreshën, sepse kërkimi ndalet para se të
  shohë `Kxf3` (**horizon effect**);
- thellësia 2: shihet rimarrja dhe zgjidhet `Qg5+`;
- thellësia 3 e tutje: `Qxd4`, merr ushtarin d4. E njëjta lëvizje del edhe në
  thellësitë 5, 6 dhe 7 (me Alpha-Beta me renditje).

**Efekti i thellësisë.** Pema rritet eksponencialisht (`O(b^d)`): për të bardhën, nga
thellësia 3 në 4 MiniMax kalon nga 4,547 në 109,986 nyje. Alpha-Beta në rastin më të
mirë viziton rreth `O(b^(d/2))`, prandaj fitimi rritet me thellësinë: 0% në thellësinë 1,
rreth 91-93% më pak nyje në thellësinë 4.

**Renditja e lëvizjeve.** Kur marrjet kontrollohen të parat (MVV-LVA), prerjet ndodhin
më herët dhe kursehen mbi 99% të nyjeve në thellësinë 4 (444 kundrejt 109,986 për të
bardhën). Tabelat janë te [results.md](results.md).

## Përfundimi

Eksperimentet vërtetojnë se Alpha-Beta Pruning:

- redukton numrin e nyjeve (deri në 93% në thellësinë 4, mbi 99% me renditje);
- ruan rezultatin optimal (e njëjta lëvizje, vlerë dhe PV si MiniMax);
- e përmirëson kohën (11x për të bardhën dhe 20x për të zezën në thellësinë 4).

## Kufizimet

- Nuk ka quiescence search, prandaj në thellësi të vogla shfaqet horizon effect dhe
  vlera lëkundet mes thellësive çift dhe tek.
- Rregulli i 50 lëvizjeve dhe përsëritja trefishe nuk merren parasysh.

