# Mediciones de efectos y partituras AD, RO y WA

[Pruebas de mezcla, duración y tarjetas](cierre-sonidos.md#r198) · [señal y silencio](cierre-sonidos.md#r201).

La [comprobación de sonido](sonidos.md) explica el método y las limitaciones. Los registros del controlador y las muestras del sintetizador se comparan por separado.

## Efectos

La segunda columna cuenta las actualizaciones observadas al iniciar cada efecto aislado con la copia original. El tiempo es nominal. El signo ≥ indica que el efecto seguía activo al cortar la prueba. Inicio, pico absoluto y valor eficaz (RMS) se miden exclusivamente en la señal flotante de Isla Engine a 44.100 Hz antes de SDL. El umbral para localizar el primer valor no nulo es 10⁻⁸. Estos valores dependen del sintetizador y de la plataforma.

La tabla es la salida de [efectos_medidos.py](../efectos_medidos.py) con la prueba de C++ en Windows x64. La [lista de activaciones](eventos.csv) contiene las referencias de cada efecto en los guiones y cabeceras.

AD | Actualizaciones | Duración nominal (ms) | Inicio en motor (muestra) | Pico | RMS
---:|---:|---:|---:|---:|---:
1 | 36 | 304.25 | 374 | 0.104491 | 0.012621
2 | 26 | 219.74 | 374 | 0.247576 | 0.075747
3 | 36 | 304.25 | 374 | 0.343480 | 0.112237
4 | ≥1200 | ≥10141.62 | 374 | 0.338414 | 0.089484
5 | 165 | 1394.47 | 374 | 0.103645 | 0.009237
6 | 22 | 185.93 | 374 | 0.208515 | 0.052351
7 | 36 | 304.25 | 374 | 0.104491 | 0.012621
8 | 388 | 3279.12 | 374 | 0.129585 | 0.043092
9 | 9 | 76.06 | 374 | 0.094429 | 0.039477
10 | 612 | 5172.23 | 374 | 0.499968 | 0.147775
11 | 612 | 5172.23 | 374 | 0.499968 | 0.147775
12 | 36 | 304.25 | 374 | 0.136308 | 0.018836
13 | 36 | 304.25 | 374 | 0.136308 | 0.018836
14 | 407 | 3439.70 | 746 | 0.684570 | 0.233879
15 | ≥1200 | ≥10141.62 | 374 | 0.150971 | 0.018103
16 | 308 | 2603.02 | 374 | 0.383697 | 0.068155
17 | 308 | 2603.02 | 374 | 0.383697 | 0.068155
18 | 308 | 2603.02 | 374 | 0.388373 | 0.045429
19 | 308 | 2603.02 | 374 | 0.424338 | 0.071297
20 | 358 | 3025.58 | 374 | 0.568138 | 0.140864
21 | 22 | 185.93 | 374 | 0.208515 | 0.052351
22 | 42 | 354.96 | 374 | 0.100730 | 0.019816
23 | 36 | 304.25 | 374 | 0.104491 | 0.012621
24 | 42 | 354.96 | 374 | 0.151859 | 0.021007
25 | 106 | 895.84 | 374 | 0.140275 | 0.053616
26 | ≥1200 | ≥10141.62 | 374 | 0.384957 | 0.061331
27 | ≥1200 | ≥10141.62 | 374 | 0.210224 | 0.141854
28 | 358 | 3025.58 | 374 | 0.568138 | 0.140864
29 | 358 | 3025.58 | 374 | 0.568138 | 0.140864
30 | ≥1200 | ≥10141.62 | 374 | 0.045789 | 0.016412
31 | 36 | 304.25 | 374 | 0.136308 | 0.018836
32 | ≥1200 | ≥10141.62 | 374 | 0.045789 | 0.016412
33 | 42 | 354.96 | 374 | 0.100730 | 0.019816
34 | 358 | 3025.58 | 374 | 0.568138 | 0.140864
35 | 10 | 84.51 | 374 | 0.236625 | 0.022334
36 | ≥1200 | ≥10141.62 | 374 | 0.338414 | 0.089484
37 | 26 | 219.74 | 374 | 0.247576 | 0.075747
38 | 165 | 1394.47 | 374 | 0.103645 | 0.009237
39 | 36 | 304.25 | 374 | 0.104491 | 0.012621
40 | 10 | 84.51 | 374 | 0.236625 | 0.022334
41 | 165 | 1394.47 | 374 | 0.103645 | 0.009237
42 | 358 | 3025.58 | 374 | 0.568138 | 0.140864
43 | 308 | 2603.02 | 374 | 0.388373 | 0.045429
44 | 6 | 50.71 | 374 | 0.304969 | 0.093218
45 | 73 | 616.95 | 374 | 0.081050 | 0.019324
46 | 11 | 92.96 | 374 | 0.031250 | 0.020024
47 | 149 | 1259.25 | 374 | 0.162105 | 0.066616
48 | ≥1200 | ≥10141.62 | 375 | 0.122725 | 0.041724
49 | 42 | 354.96 | 374 | 0.100730 | 0.019816
50 | 407 | 3439.70 | 746 | 0.684570 | 0.233879
51 | 76 | 642.30 | 374 | 0.066905 | 0.022560
52 | 73 | 616.95 | 374 | 0.081050 | 0.019324
54 | 85 | 718.36 | 374 | 0.424353 | 0.065524
55 | 22 | 185.93 | 374 | 0.208515 | 0.052351
56 | 76 | 642.30 | 374 | 0.066905 | 0.022560
57 | 165 | 1394.47 | 374 | 0.103645 | 0.009237
58 | 42 | 354.96 | 374 | 0.151859 | 0.021007
59 | 32 | 270.44 | 374 | 0.043340 | 0.014700
60 | 42 | 354.96 | 374 | 0.100730 | 0.019816
61 | 308 | 2603.02 | 374 | 0.383697 | 0.068155
62 | 36 | 304.25 | 374 | 0.136308 | 0.018836
63 | 11 | 92.96 | 374 | 0.031250 | 0.020024
64 | 11 | 92.96 | 374 | 0.031250 | 0.023075
65 | 11 | 92.96 | 374 | 0.031250 | 0.023010
66 | ≥1200 | ≥10141.62 | 374 | 0.112887 | 0.027802
67 | 11 | 92.96 | 374 | 0.031250 | 0.020024
68 | 11 | 92.96 | 374 | 0.031250 | 0.023010
69 | 6 | 50.71 | 374 | 0.304969 | 0.093218
70 | 73 | 616.95 | 374 | 0.081050 | 0.019324
71 | 11 | 92.96 | 374 | 0.031250 | 0.023010

## Música

Las tres primeras posiciones indican muestras a 44.100 Hz desde la orden de comienzo. El último intervalo de cada bucle es la duración adicional del segundo pase. El cero identifica las canciones que terminan. Los inicios, finales y registros proceden del controlador original contrastado con C++ mediante [partituras_ad.py](../partituras_ad.py). Las omisiones se cuentan respecto a la partitura editable antes del límite de nueve canales.

AD | Primer ataque | Fin de la primera vuelta | Duración adicional | Notas en la primera vuelta | Omitidas
---:|---:|---:|---:|---:|---:
53 | 6709 | 75100 | 0 | 24 | 0
100 | 4659 | 1315275 | 1310709 | 746 | 8
101 | 5032 | 985525 | 980585 | 548 | 13
102 | 4846 | 3261911 | 0 | 1058 | 1
103 | 4566 | 2503644 | 2498984 | 197 | 0
104 | 6616 | 405037 | 0 | 171 | 0
105 | 6616 | 405037 | 0 | 171 | 0
106 | 6616 | 405037 | 0 | 171 | 0
107 | 6616 | 405037 | 0 | 171 | 0
108 | 7175 | 1021025 | 1013849 | 374 | 0
109 | 4100 | 1758328 | 1754134 | 401 | 2
110 | 5032 | 4042261 | 0 | 2584 | 69
111 | 4287 | 1129202 | 1124916 | 513 | 0
112 | 4752 | 1338849 | 1334189 | 524 | 12
113 | 4939 | 1046182 | 1041151 | 429 | 2
114 | 4100 | 1758700 | 1754600 | 362 | 0
115 | 6802 | 1282384 | 1275674 | 345 | 8
116 | 5871 | 1112990 | 1107025 | 294 | 0
117 | 6896 | 2481095 | 0 | 698 | 3
118 | 6896 | 1936760 | 1929864 | 641 | 17

## Roland

[partituras_ro.py](../partituras_ro.py) ejecuta el controlador RO de la copia local. El primer ataque, el fin y el período se cuentan en interrupciones del reloj de 1.193.182 Hz con divisor 5.041. El inicio precede en una interrupción al evento de tiempo cero. Un período igual a cero indica que el tema termina. Se cuentan los bytes MIDI enviados al puerto 330h y las marcas internas hasta el final de una pasada o de dos si la partitura se repite. Las 16 órdenes previas para apagar todas las notas se verifican por separado.

RO | Primer ataque | Fin de la primera vuelta | Período | Bytes | Marcas
---:|---:|---:|---:|---:|---:
150 | 3 | 7070 | 7069 | 9118 | 96
151 | 3 | 5388 | 5387 | 6802 | 68
152 | 2 | 17452 | 0 | 8203 | 461
153 | 3 | 13585 | 13584 | 2380 | 184
154 | 2 | 2175 | 0 | 1073 | 22
155 | 2 | 2175 | 0 | 1073 | 22
156 | 2 | 2175 | 0 | 1073 | 22
157 | 2 | 2175 | 0 | 1073 | 22
158 | 2 | 5385 | 5384 | 4554 | 96
159 | 1 | 9571 | 9570 | 4906 | 576
160 | 2 | 22471 | 0 | 16424 | 278
161 | 2 | 6107 | 6106 | 6246 | 362
162 | 1 | 14549 | 14548 | 14610 | 768
163 | 4 | 10743 | 10742 | 11730 | 138
164 | 2 | 10057 | 10056 | 4398 | 576
165 | 3 | 6871 | 6870 | 4394 | 64
166 | 2 | 12147 | 12146 | 7398 | 256
167 | 1 | 13188 | 0 | 4291 | 246
168 | 2 | 10274 | 10273 | 8050 | 384

## Altavoz y puerto C0h

[reloj_wa.py](../reloj_wa.py) mide directamente los 90 bloques WA en las dos ramas del controlador. Se cuentan interrupciones con divisor 5.041. Para el altavoz se registra la primera escritura con los dos bits inferiores a uno en 61h. En C0h se registra la primera selección de atenuación distinta del silencio. El guion largo indica que el controlador no habilitó la salida antes de terminar. El signo ≥ indica que el recurso seguía activo tras 2.400 interrupciones de efecto o 30.000 de canción. El final representa la liberación del recurso, sin medir la cola acústica del dispositivo.

La tercera ruta inicia el recurso en 1213C, con los efectos WA y las partituras AD precargadas. Elige la rama musical cuando el byte en +8 es 80h. Se ejecuta 11C43–11CBD y se observa la primera escritura no nula en los registros de amplitud 0–3. Para la prueba se fija la base en 220h. Estos registros dan una orden de volumen, no una captura de sonido.

Recurso | Inicio 61h | Fin 61h | Inicio C0h | Fin C0h | Inicio mixto | Fin mixto
---:|---:|---:|---:|---:|---:|---:
1 | 1 | 13 | 1 | 13 | 1 | 13
2 | 1 | 45 | 1 | 37 | 1 | 37
3 | 1 | 45 | 1 | 37 | 1 | 37
4 | 1 | ≥2400 | 1 | ≥2400 | 1 | ≥2400
5 | 1 | 9 | 1 | 16 | 1 | 16
6 | 1 | 10 | 1 | 9 | 1 | 9
7 | 1 | 13 | 1 | 13 | 1 | 13
8 | 1 | 361 | 16 | 361 | 16 | 361
9 | 1 | 3 | 1 | 5 | 1 | 5
10 | 1 | 1001 | 7 | 1001 | 7 | 1001
11 | 1 | 1001 | 7 | 1001 | 7 | 1001
12 | 1 | 28 | 1 | 31 | 1 | 31
13 | 1 | 28 | 1 | 31 | 1 | 31
14 | 1 | 741 | 1 | 661 | 1 | 661
15 | 1 | 1469 | 1 | 1469 | 1 | 1469
16 | 1 | 481 | 1 | 931 | 1 | 931
17 | 1 | 481 | 1 | 931 | 1 | 931
18 | 1 | 541 | 1 | 558 | 1 | 558
19 | 1 | 481 | 1 | 931 | 1 | 931
20 | 1 | 341 | 1 | 341 | 1 | 341
21 | 1 | 10 | 1 | 9 | 1 | 9
22 | 1 | 9 | 1 | 16 | 1 | 16
23 | 1 | 13 | 1 | 13 | 1 | 13
24 | 1 | 28 | 1 | 69 | 1 | 69
25 | 1 | 537 | 1 | 537 | 1 | 537
26 | 1 | ≥2400 | 1 | ≥2400 | 1 | ≥2400
27 | 1 | ≥2400 | 1 | ≥2400 | 1 | ≥2400
28 | 1 | 341 | 1 | 341 | 1 | 341
29 | 1 | 341 | 1 | 341 | 1 | 341
30 | 1 | 851 | 1 | 1351 | 1 | 1351
31 | 1 | 28 | 1 | 31 | 1 | 31
32 | 1 | 851 | 1 | 1351 | 1 | 1351
33 | 1 | 9 | 1 | 16 | 1 | 16
34 | 1 | 341 | 1 | 341 | 1 | 341
35 | 11 | 13 | 1 | 7 | 1 | 7
36 | 1 | ≥2400 | 1 | ≥2400 | 1 | ≥2400
37 | 1 | 45 | 1 | 37 | 1 | 37
38 | 1 | 9 | 1 | 16 | 1 | 16
39 | 1 | 13 | 1 | 13 | 1 | 13
40 | 11 | 13 | 1 | 7 | 1 | 7
41 | 1 | 9 | 1 | 16 | 1 | 16
42 | 1 | 341 | 1 | 341 | 1 | 341
43 | 1 | 541 | 1 | 558 | 1 | 558
44 | 1 | 3 | 1 | 5 | 1 | 5
45 | 1 | 101 | 1 | 61 | 1 | 61
46 | 1 | 13 | 1 | 7 | 1 | 7
47 | 1 | 386 | 1 | 201 | 1 | 201
48 | 1 | ≥2400 | 1 | ≥2400 | 1 | ≥2400
49 | 1 | 9 | 1 | 16 | 1 | 16
50 | 1 | 741 | 1 | 661 | 1 | 661
51 | 1 | 161 | 1 | 161 | 1 | 161
52 | 1 | 101 | 1 | 61 | 1 | 61
53 | 97 | 649 | 97 | 649 | 6 | 370
54 | 1 | 25 | 1 | 49 | 1 | 49
55 | 1 | 10 | 1 | 9 | 1 | 9
56 | 1 | 161 | 1 | 161 | 1 | 161
57 | 1 | 9 | 1 | 16 | 1 | 16
58 | 1 | 28 | 1 | 69 | 1 | 69
59 | 1 | 101 | 1 | 61 | 1 | 61
60 | 1 | 9 | 1 | 16 | 1 | 16
61 | 1 | 481 | 1 | 931 | 1 | 931
62 | 1 | 28 | 1 | 31 | 1 | 31
63 | 1 | 13 | 1 | 7 | 1 | 7
64 | 1 | 13 | 1 | 7 | 1 | 7
65 | 1 | 13 | 1 | 7 | 1 | 7
66 | 1 | ≥2400 | 1 | ≥2400 | 1 | ≥2400
67 | 1 | 13 | 1 | 7 | 1 | 7
68 | 1 | 13 | 1 | 7 | 1 | 7
69 | 1 | 3 | 1 | 5 | 1 | 5
70 | 1 | 101 | 1 | 61 | 1 | 61
71 | 1 | 13 | 1 | 7 | 1 | 7
100 | 7 | ≥30000 | 1 | ≥30000 | 6 | ≥30000
101 | — | 1 | — | 1 | 6 | ≥30000
102 | — | 1 | — | 1 | 6 | 18082
103 | — | 1 | — | 1 | 6 | ≥30000
104 | 6 | 2066 | 1 | 2037 | 6 | 2241
105 | 6 | 2066 | 1 | 2037 | 6 | 2241
106 | 6 | 2066 | 1 | 2037 | 6 | 2241
107 | 6 | 2066 | 1 | 2037 | 6 | 2241
108 | — | 1 | — | 1 | 6 | ≥30000
109 | — | 1 | — | 1 | 8 | ≥30000
110 | 2 | 16909 | 2 | 16909 | 6 | 22604
111 | 8 | ≥30000 | 1 | ≥30000 | 6 | ≥30000
112 | 2 | ≥30000 | 2 | ≥30000 | 6 | ≥30000
113 | 1 | ≥30000 | 1 | ≥30000 | 6 | ≥30000
114 | — | 1 | — | 1 | 6 | ≥30000
115 | — | 1 | — | 1 | 6 | ≥30000
116 | — | 1 | — | 1 | 6 | ≥30000
117 | 1 | 13076 | 1 | 13027 | 6 | 13834
118 | 1 | ≥30000 | 1 | ≥30000 | 6 | ≥30000
