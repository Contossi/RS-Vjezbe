Opis podataka i operacija

Aplikacija iz prve vježbe je webshop, pa sam napravio Python program koji simulira dohvaćanje podataka iz tri vanjska izvora, kao da su baze podataka. Dohvaćam proizvode (6 zapisa s id-em, nazivom, cijenom i kategorijom), opcije dostave (3 zapisa s id-em, nazivom, cijenom i brojem dana) i recenzije (4 zapisa s id-em, imenom kupca, ocjenom i komentarom). Svaka korutina ispiše poruku kad krene dohvaćanje, čeka nasumično između 1 i 3 sekunde pomoću asyncio.sleep(random.uniform(1, 3)), ispiše poruku kad završi i vrati listu rječnika. Nijedna korutina ne treba rezultat neke druge, pa se mogu izvršavati istovremeno.

Datoteke

priprema_sekvencijalno.py izvršava korutine jednu za drugom, svaka se čeka zasebno s await.
priprema_podataka.py pokreće sve tri korutine istovremeno preko asyncio.create_task i objedinjeni rezultat sprema u podaci.json.
podaci.json je objedinjeni rezultat s ključevima proizvodi, dostava i recenzije. Ručno sam ga kopirao u vjezba_1/frontend_app/public/ odakle ga frontend učitava kao /podaci.json.

Programe pokrećem iz ovog direktorija s python3 priprema_sekvencijalno.py i python3 priprema_podataka.py.

Izmjerena vremena

Svaka korutina čeka nasumično između 1 i 3 sekunde. Obje verzije pokrenuo sam po tri puta.

Sekvencijalno: 5,91 s, 6,48 s i 6,83 s.
Konkurentno: 1,72 s, 2,97 s i 2,92 s.

Sekvencijalno vrijeme je zbroj sva tri čekanja, pa može biti između 3 i 9 sekundi. Konkurentno vrijeme jednako je najsporijoj korutini, pa je između 1 i 3 sekunde.

Odgovori na pitanja

Koliko traje izvođenje programa pri sekvencijalnoj obradi? Zašto?
- Traje puno duže jer sljedeća korutina ne kreće dok prijašnja nije završila, svaki await zaustavi main dok ta korutina ne završi pa se zbraja svako čekanje na korutinu.

Koliko traje izvođenje programa pri konkurentnoj jednodretvenoj obradi? Zašto?
- Traje dosta kraće, to jest koliko traje najsporija korutina, "gather" pretvara sve korutine u taskove, čim jedna dođe do "sleep", vraća kontrolu event loopu a on pokreće sljedeću. Tako sve tri čekaju u sto vrijeme, sve se odvija u isto vrijeme.

Koja je glavna razlika između ovih dvaju načina izvođenja? Kako se korutine izvršavaju unutar event loopa?
- Za sekvencijalnu obradu se izvršavaju jedna za drugom(kad jedna završi sljedeća krene)
- Za konkurentnu obradu se njihovo čekanje preklapa, ali ne rade paralelno nego u svakom trenutnku radi samo jedna.
- Event loop drži red spremnih taskova i prekreće ih jedan po jedan, jedan radi, drugi je na čekanju, ako prvom treba predugo onda uzme schedulanog i šalje trenutnog na kraj reda, tako idu u krug dok se svi ne naprave.

Što se događa ako u korutinama pokušate zamijeniti asyncio.sleep sa time.sleep . Koja je tehnička razlika u
implementaciji ovih sleep funkcija?
- Ako koristimo time.sleep umjesto asyncio.sleep onda konkurentna verzija traje isto kao sekvencijalna verzija jer time.sleep blokira sistemski poziv, zaustavi dretvu i eventloop pa se za to vrijeme ništa drugo ne izvršava.
- asyncio.sleep je korutina, ona u loopu zakaže timer, dretva u tom trenutnku ne "spava" nego izvršava sljedeće taskove. Kad timer istekne onda loop nastavi tu korutinu.

Vraća li asyncio.gather() rezultate uvijek istim redoslijedom? Odgovara li taj redoslijed redoslijedu proslijeđenih
korutina ili redoslijedu njihova dovršavanja?
- Rezultati uvijek dolaze redosljedom kojim su korutine napisane u pozivu, ne redosljedom kojim su završile. Pošto smo u korutinu stavili "Zavrsetak dohvacanja...." kao ispis, onda u logu možemo vidijeti i kojim redosljedom su se završile.

Javni URL frontenda
https://rs-vjezbe-xeju.onrender.com/
