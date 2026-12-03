# Zadatak 1 – Sekvencijalni i konkurentni dohvat podataka

- **Interval:** `jutro`
- **Scenarij:** `normalno`
- **Broj kamera:** 6 (PU-01, PU-02, RO-01, RO-02, PO-01, PO-02)

| Način dohvata | Izmjereno trajanje (s) | Broj uspješnih očitanja |
|---|---|---|
| Sekvencijalno | 2.89 | 6 |
| Konkurentno, **najviše 2 aktivna zahtjeva** | 1.21 | 6 |
| Konkurentno, **najviše 6 aktivnih zahtjeva** | 0.56 | 6 |

## Objašnjenje razlike

Sekvencijalni dohvat zbraja trajanja svih zahtjeva jer čeka svaki redom,a konkurentni šalje zahtjeve usporedno pa je ukupno trajanje blizu najsporijeg pojedinačnog zahtjeva, veći Semaphore (6 naspram 2) dopušta više istovremenih zahtjeva i dodatno skraćuje vrijeme.


# Zadatak 3 -

- 5 različitih studenta može istovremeno obrađivati poslužitelj.