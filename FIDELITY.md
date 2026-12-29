# Auditoría de fidelidad del modo VGA

**Contraste directo completado** · 41/201 (20,40 %). Quedan 160 comprobaciones. Se han verificado por completo 20/87 ubicaciones y 0/24 partidas pareadas.

**Cobertura funcional de referencia** · Las [partidas nativas y web de 1.3.16](research/fidelidad/rutas-1.3.16.json) visitan 87/87 ubicaciones (100,00 %). Hay [12 recorridos con 36 recargas internas](research/fidelidad/tripulaciones-1.3.16.json). La cobertura de escenas mide visitas. El porcentaje de contraste directo mide filas cerradas.

**Medición directa de 1.3.16** · Las [24 parejas](research/fidelidad/parejas-1.3.16.csv) llegan a los créditos. En los 3132 puntos coinciden la sala lógica, los doblones, los reclutas y todo el inventario en orden. En 2802 coinciden también la posición, la orientación y la cámara. El [análisis visual](research/fidelidad/imagenes-1.3.16.csv) contiene 44/87 ubicaciones y 84 fotogramas idénticos de pantalla completa, incluido el puntero. Cada ubicación puede tener otras pruebas específicas. [Método y límites](research/fidelidad/partidas-completas-vga.md#cruce-de-1316).

**Discrepancias de esta auditoría** · 156 detectadas, 142 corregidas y contrastadas, 14 abiertas. El inventario recupera las 78 entradas con limitaciones de [ROADMAP.md](ROADMAP.md). Siguen abiertas 64 de esas 78.

Cada fila tiene un alcance concreto. Se conservan las 90 fichas del plan, las 87 ubicaciones lógicas y las 24 combinaciones de partida. Las mediciones parciales figuran en sus notas. Toda limitación mantiene abierta la fila correspondiente, incluso cuando el resto de los ensayos coincida. Las incidencias pueden afectar a varias filas y se cuentan una sola vez.

| Estado | Comprobaciones |
|---|---:|
| Pendiente | 32 |
| En investigación | 101 |
| Comparada y coincidente | 17 |
| Discrepancia detectada | 27 |
| Corregida y verificada contra el original | 24 |
| Bloqueada por una limitación técnica | 0 |

## Discrepancias

| ID | Afecta a | Observación | Estado |
|---|---|---|---|
| D001 | L28, R145 | [La cámara al fondo de la taberna avanza de seis en seis cada paso en vez de seguir las franjas de ocho de LS 201.](research/partida_web.md) | Corregida y verificada contra el original |
| D002 | L28, R59 | [La primera entrada al bar deja al protagonista en (67, 125). La copia lo sitúa en (66, 126).](research/partida_web.md) | Corregida y verificada contra el original |
| D003 | L41, R51, R198 | [Orden inverso de las peticiones de efectos simultáneas al volar la gaviota.](research/auditoria_sonido_vga.py) | Corregida y verificada contra el original |
| D004 | L41, R51, R198 | [El sonido de burbujas se corta al verter el grog en LS 215.](research/auditoria_sonido_vga.py) | Corregida y verificada contra el original |
| D005 | R23, R200, L41 | [Faltaba el consumo de un sorteo en cada ciclo activo de SC 156, en la ranura 2. Se han contrastado también las suspensiones del guion y el orden al abandonar el bosque.](research/recorrido_vga_azar.py) | Corregida y verificada contra el original |
| D006 | L57, R139 | [La boca del guardián del puente usa fotogramas equivocados al hablar.](research/auditoria_comercio_puente.py) | Corregida y verificada contra el original |
| D007 | L57, R139 | [Se omite el intervalo sin texto tras WaitForMessage en el peaje.](research/auditoria_comercio_puente.py) | Corregida y verificada contra el original |
| D008 | R161, R163 | [Orden de giros de peces y pausas distinto en la inmersión.](research/auditoria_pueblo.py) | Corregida y verificada contra el original |
| D009 | R161, R163 | [Mirar objetos bajo el agua responde antes del acercamiento.](research/auditoria_pueblo.py) | Corregida y verificada contra el original |
| D010 | R200, L19 | [El diálogo de la tripulación ofrece el mapa después de quemar el papel 91.](research/auditoria_mar.py) | Corregida y verificada contra el original |
| D011 | R200, L19 | [LS 204 omite posturas y devuelve el control antes de tiempo.](research/auditoria_mar.py) | Corregida y verificada contra el original |
| D012 | R200, L19, R23 | [LS 205 elige por turnos al tripulante en lugar de sortearlo.](research/auditoria_mar.py) | Corregida y verificada contra el original |
| D013 | L2, L3, L4, L5, L6, R23 | [El desplazamiento por los mapas avanza con demasiada frecuencia.](research/auditoria_mapa.py) | Corregida y verificada contra el original |
| D014 | L2, R23 | [Una orden a una playa inicia un desplazamiento que se agota en la copia.](research/auditoria_mapa.py) | Corregida y verificada contra el original |
| D015 | L21, R23 | [La zona de llegada de LS 203 admite posiciones antes que la prueba de actores del original.](research/auditoria_mapa.py) | Corregida y verificada contra el original |
| D016 | L32, R129 | [Al entrar al callejón durante el combate se ven 24 píxeles de desplazamiento de más.](research/fidelidad/partidas-vga.md#d016--cámara-de-combate) | Corregida y verificada contra el original |
| D017 | L70, R109 | [Al volver del primer plano se omite la entrada que guarda la cabeza y retrasa la entrega del control.](research/fidelidad/partidas-vga.md#d017--regreso-del-retrato-al-acantilado) | Corregida y verificada contra el original |
| D018 | L51, R39 | [Dar la cacerola funciona en (170, 175) en la prueba del motor. El original exige señalar la fila del objeto.](research/filas_vga.py) | Corregida y verificada contra el original |
| D019 | L30, R113 | [LS 211 vuelve a preguntar qué se desea después de comprar la pala, la espada o las mentas. El motor cierra la conversación.](research/auditoria_comercio_ventas.py) | Corregida y verificada contra el original |
| D020 | L38, R199 | [El encuadre del primer desplazamiento de Guybrush en el mirador y la orientación de su marcha difieren del original.](research/partida_web.md) | Corregida y verificada contra el original |
| D021 | L70, R109 | [Al proyectar la diagonal del suelo (143, 119), el guion elegía la zona 2 en lugar de la 9.](research/fidelidad/partidas-vga.md#d021--posición-exacta-en-una-rampa) | Corregida y verificada contra el original |
| D022 | L14, R69 | [Tras usar seis objetos con la cacerola, se conservan artículos que SC 4, SC 2 y OC 176 descartan.](research/auditoria_mar_olla.py) | Corregida y verificada contra el original |
| D023 | L28, R59 | [Al volver de la cocina se omite el ajuste final del suelo a (592, 126) con la zona 10 cerrada.](research/fidelidad/partidas-vga.md#d001-d002-d020-d023-y-d025--mirador-muelle-y-bar) | Corregida y verificada contra el original |
| D024 | L72, L77, R105, R200 | [Al entrar al camarote faltan siete ciclos de marcha y la orientación termina hacia la izquierda en vez de hacia el frente.](research/auditoria_final_barco.py) | Corregida y verificada contra el original |
| D025 | L33, R29 | [La marcha al llegar por primera vez al muelle arranca con la velocidad de LS 202 antes de tiempo.](research/partida_web.md) | Corregida y verificada contra el original |
| D026 | L85, L61, R87 | [Las teclas 7 y 8 eligen respuestas que en el original requieren desplazar el menú con Q, A o las flechas.](research/recorrido_vga_duelos.py) | Corregida y verificada contra el original |
| D027 | L30, R113, R23 | [Se repite la despedida de LS 211 en lugar de elegir entre sus cinco variantes.](research/auditoria_comercio_ventas.py) | Corregida y verificada contra el original |
| D028 | L30, R113 | [El menú de tienda está desplazado y acepta clics fuera de la longitud del texto.](research/auditoria_comercio_ventas.py) | Corregida y verificada contra el original |
| D029 | R33 | [La presentación conserva ocho bits de las paletas. Los puertos de la copia transmiten seis por canal, con 64 niveles observados en el vídeo.](research/auditoria_dac.py) | Corregida y verificada contra el original |
| D030 | L51, R121 | [Las posiciones al caer en el circo difieren en un píxel horizontal. Al abrir la primera elección cambia la orientación.](research/fidelidad/comparacion-vga.md#d030-y-d038) | Corregida y verificada contra el original |
| D031 | L12, R77 | [El personaje queda inmóvil en la nariz del ídolo en (677, 109) en lugar de balancearse desde (676, 111).](research/auditoria_plaza.py) | Corregida y verificada contra el original |
| D032 | R161, R163 | [La proyección de llegada a la sala 42 queda en (150, 128). El motor conserva (150, 130).](research/auditoria_pueblo.py) | Corregida y verificada contra el original |
| D033 | R107 | [El retorno tras los siete parpadeos no respeta la prioridad de las ranuras 1 y 3.](research/auditoria_vga_pueblo.py) | Corregida y verificada contra el original |
| D034 | R187, L134, L78 | [La música 103 del regreso empieza en la iglesia en vez de en la calle alta.](research/auditoria_sonido_vga.py) | Corregida y verificada contra el original |
| D035 | R101 | [La entrada de dos cuadros del actor del avistamiento muestra píxeles que el original omite cuando la celda excede la línea 255.](research/auditoria_imagen_isla.py) | Corregida y verificada contra el original |
| D036 | R191 | [Herman se detiene a mitad del camino y Bob se proyecta en (6, 122) en lugar de alcanzar (2, 122).](research/auditoria_final_tripulacion.py) | Corregida y verificada contra el original |
| D037 | R198 | [La forma de onda 3 de los efectos 48, 51 y 56 utiliza el semiperiodo completo.](research/auditoria_sonido.py) | Corregida y verificada contra el original |
| D038 | L85, R23 | [En la vuelta del circo el protagonista mira a otra dirección al recuperar el mapa. Faltan contrastes por fase de entrada.](research/recorrido_vga_mapa.py) | Corregida y verificada contra el original |
| D039 | L28, R145 | [El borde de la mesa diagonal queda tapado por las piernas de los tres piratas y difiere en 257 a 309 píxeles.](research/partida_web_taberna.py) | Corregida y verificada contra el original |
| D040 | L28, R145 | [La fase de las piernas avanza cada cinco pasos y la cadencia observada es de tres.](research/partida_web_taberna.py) | Corregida y verificada contra el original |
| D041 | L33, L28, L41, L38, L34, L30 | [Al pararse de espaldas, el protagonista usa la acción de cabeza 1 donde se observa la acción 5.](research/partida_web_taberna.py) | Corregida y verificada contra el original |
| D042 | L51, R121 | [Los hermanos del circo conservan la escala máxima incluso en el fondo de la pista.](research/recorrido_vga_circo.py) | Corregida y verificada contra el original |
| D043 | L59 | [Tras una segunda oferta de Stan, el inventario de la copia conserva dos tarjetas 683. Isla solo muestra una.](research/ruta_vga_stan.py) | Corregida y verificada contra el original |
| D044 | L14, R69 | [Usar la receta 91 o el marcapágina 92 permite encenderlo. La copia abre la receta o rechaza la orden.](research/auditoria_mar_vivo.py) | Corregida y verificada contra el original |
| D045 | L21, R23 | [La postura tras rechazar un objeto y la fase de la cola del mono al comer no se conservan.](research/auditoria_gesto_mono.py) | Corregida y verificada contra el original |
| D046 | L80, L15, R97 | [El botón secundario recoge la cuerda 842 donde se debería examinar y se permite usar primero la bala 846.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D047 | L25 | [En la aldea se entrega la ofrenda solo con seleccionar el objeto. Falta señalar a sus destinatarios.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D048 | R191 | [En ausencia de Bob la primera excusa reproduce la frase elegida en vez de la cuarta.](research/auditoria_final_tripulacion.py) | Corregida y verificada contra el original |
| D049 | L41, L33, R198 | [Los efectos de las puertas del bar y de la cocina superan en torno a tres decibelios los picos del original.](research/auditoria_sonido.py) | Corregida y verificada contra el original |
| D050 | L29, R147 | [El orden de la esfera, la conversación y el destello de la adivina alarga tres segmentos.](research/auditoria_adivina.py) | Corregida y verificada contra el original |
| D051 | L20 | [En la playa sur el botón secundario activaba la barca 271 en lugar de examinarla. En las otras tres playas el objeto 18 sí embarca.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D052 | L48, R167 | [El permiso de acceso al poste 598 se concede al cruzar el cable sin haberse subido por ese poste.](research/auditoria_mar_vivo.py) | Corregida y verificada contra el original |
| D053 | L48, R167 | [El pie al bajar de cada poste conserva la posición sin ajustar al suelo.](research/auditoria_mar_vivo.py) | Corregida y verificada contra el original |
| D054 | L48, R167 | [Pulsar sobre el fondo con un verbo distinto de Ir a pierde la selección en lugar de conservarla.](research/auditoria_mar_vivo.py) | Corregida y verificada contra el original |
| D055 | L70, R191 | [El protagonista conversa con Bob en (110,96). Se observa la posición (118,99) en la partida original.](research/auditoria_final_tripulacion.py) | Corregida y verificada contra el original |
| D056 | L83, R191 | [Al regresar tras la entrega de la raíz, el protagonista debe mirar a la izquierda.](research/auditoria_final_tripulacion.py) | Corregida y verificada contra el original |
| D057 | L134, L78, R27 | [En el regreso, andar hacia la puerta cerrada de la iglesia la abre sin haberlo ordenado.](research/auditoria_final_partida.py) | Corregida y verificada contra el original |
| D058 | L70, R191 | [LS 205 señala la oferta del barco incluso después de preguntar por la cabeza.](research/auditoria_final_tripulacion.py) | Corregida y verificada contra el original |
| D059 | L209, R143 | [El inicio del barranco al seguir al tendero se proyecta en (111,110) durante la carga y conserva Y=125 en Isla.](research/auditoria_seguimiento.py) | Corregida y verificada contra el original |
| D060 | L85, R143 | [El objeto 866 realiza otra proyección al cargar el mapa desde el bosque. El destino es (71,86).](research/recorrido_vga_mapa.py) | Corregida y verificada contra el original |
| D061 | L37, L59, R123, R151 | [Los rótulos de Stan y Meathook y sus zonas de selección no respetaban la primera fila Y=145 y la separación de ocho píxeles.](research/auditoria_comercio_menus.py) | Corregida y verificada contra el original |
| D062 | L28, R59 | [Antes de entrar a la cocina hay un segundo ajuste de la rampa hasta (592,126) que falta en el recorrido de ida.](research/partida_web_taberna.py) | Corregida y verificada contra el original |
| D063 | L14, R45, R83 | En 42 de las 192 combinaciones de fase del sonido de vapor, la espera acaba tres pasos antes de la única duración del motor. | Discrepancia detectada |
| D064 | L41, R171 | [El ala de la gaviota al salir del muelle cubre un píxel en (280,120) que debe quedar oculto en el plano 1.](research/partida_web_taberna.py) | Corregida y verificada contra el original |
| D065 | L159, R95, R27 | [En el desenlace queda la botella de seltz 783 cuando ya se ha retirado. Tras recoger la cerveza de raíz, se presenta esa botella en lugar del objeto 907. El clic derecho sin seleccionar la bebida también activa el ataque.](research/auditoria_final_partida.py) | Corregida y verificada contra el original |
| D066 | L25, R75 | [La cuarta respuesta de los anfitriones de la aldea no restablece los gestos en la fase observada.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D067 | R47 | [El verbo activo conserva otro color y la selección se extiende por los huecos sin texto. La copia usa el índice 2 y los límites de cada rótulo.](research/auditoria_panel_comercio.py) | Corregida y verificada contra el original |
| D068 | R103, L51 | [En la carpa la respuesta al combinar objetos con los dos hermanos difiere según la orden y la posición.](research/recorrido_vga_carpa.py) | Corregida y verificada contra el original |
| D069 | R121, L51 | LS 208 ya reproduce 14 saltos y LS 207 las 27 franjas de texto. El retorno tarda 43,67 s frente a 45,14–45,20 s en el perfil 2750, antes tardaba 63,8 s. | Discrepancia detectada |
| D070 | R65, L70, R173 | [El uso del collar y de la tinta durante SC 138 deja seleccionar antes de lo observado y se recupera el control en otro instante.](research/auditoria_mar_vivo.py) | Corregida y verificada contra el original |
| D071 | R133, R165 | [Se observan diferencias en la orden de detener la música al llegar al muelle y al iniciar los créditos.](research/auditoria_sonido_vga.py) | Corregida y verificada contra el original |
| D072 | R163 | La entrada y el saludo ya coinciden en los ciclos 899 y 924. Con el reloj libre, la vuelta comienza en 1.298, 1.299, 1.299, 1.294 y 1.291 en cinco copias frente a 1.303 en Isla. Con los intervalos observados coincide todo el trayecto. | Discrepancia detectada |
| D073 | L38, R29 | [La hoguera del mirador usa la orientación de frente y recorre cuatro imágenes, una por ciclo. Isla la dibuja hacia la derecha y espera cinco pasos.](research/partida_web_inicio.py) | Corregida y verificada contra el original |
| D074 | L21 | [Al guardar justo al recuperar el control después de una entrega de plátanos, el lector exige un guion que aún no ha arrancado y rechaza el estado.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D075 | L130, R127 | [La retirada de Herman impide andar mientras que en la copia se recupera el control cuando el personaje aún se marcha.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D076 | R165, R133, R201 | [Al cargar desde el menú de usuario se conserva la posición del tema. La copia lo reinicia en cuatro escenas comprobadas, entre ellas la carta y el epílogo.](research/auditoria_sonido_guardado.py) | Corregida y verificada contra el original |
| D077 | R117, L212 | [Al restaurar una partida junto a dos luciérnagas apagadas se rechazaba su espera con contador cero. LS 202 conserva esa fase mientras el personaje está cerca.](research/recorrido_vga_azar.py) | Corregida y verificada contra el original |
| D078 | R33, L33 | [El botón Lista añadía 53 píxeles al panel del muelle. Las 24 entradas a la sala 33 ya presentan el panel VGA completo.](research/imagenes_parejas_vga.py) | Corregida y verificada contra el original |
| D079 | R113, L30 | [En el menú de la tienda faltan las preguntas condicionales sobre limas e insecticida y cambia el orden de las mentas y la maestra.](research/auditoria_comercio_limas.py) | Corregida y verificada contra el original |
| D080 | R93, L83, L135 | [El invitado del muelle giraba sin salir de pantalla. Por la izquierda Guybrush llega a X −25, vuelve a X 8 y el aviso aparece un ciclo después en X 16.](research/auditoria_final_boda.py) | Corregida y verificada contra el original |
| D081 | R131, L78 | [Las opciones de la iglesia llevan números añadidos y están desplazadas.](research/auditoria_final_boda.py) | Corregida y verificada contra el original |
| D082 | R71, R149 | [AD 30 al disparar el cañón queda entre 7,15 y 7,20 dB por debajo del pico del perfil observado.](research/auditoria_sonido_calibracion.py) | Corregida y verificada contra el original |
| D083 | R65, L20, L40 | [Las órdenes de la tinta fuera de la aldea se ejecutan unas tres veces más deprisa. La ruta de 17 desplazamientos se comprime en 17 pasos en vez de ocupar unos 51.](research/auditoria_mar_pasos.py) | Corregida y verificada contra el original |
| D084 | R200, L16 | [La lectura de notas deja una pose frontal fija en lugar del gesto de apertura, lectura y cierre del traje 68.](research/auditoria_lector.py) | Corregida y verificada contra el original |
| D085 | R31, L33 | [Una disolución de entrada al muelle tarda 10 pasos, unos 333 ms. Cuatro recorridos de la referencia dan 6, 9, 8 y 6 refrescos de vídeo, unos 103 ms de media.](research/partida_web_barrido.py) | Corregida y verificada contra el original |
| D086 | L38, R29 | [En la primera marcha faltaba el ciclo de preparación. Dos poses se prolongaban y las bocas conservaban el reloj de la página anterior.](research/partida_web_inicio.py) | Corregida y verificada contra el original |
| D087 | L96, R73 | [El clic y el retorno de carro interrumpían el primer capítulo. De las once entradas solo Escape lo interrumpe en la copia.](research/auditoria_sonido_cartela.py) | Corregida y verificada contra el original |
| D088 | L15, R200 | [Al leer el memo en el río tras recoger la piedra se veían 87 píxeles de las piernas por delante de la roca.](research/auditoria_lector.py) | Corregida y verificada contra el original |
| D089 | L31, R200 | [El paquete de mentas 409 se ocultaba tras la entrega a Otis. En la copia sigue en la mochila hasta el embarque.](research/auditoria_comercio_limas.py) | Corregida y verificada contra el original |
| D090 | L85, R87 | [La marcha de los viajeros del mapa se desvía en 294 de 361 posiciones estables en la comprobación inicial.](research/recorrido_vga_viajeros.py) | Corregida y verificada contra el original |
| D091 | L38, R29 | [Al elegir 1, 4 y 2 la página del vigía sobre la ceguera dura 48 ciclos y el motor concedía 46.](research/partida_web_vigia.py) | Corregida y verificada contra el original |
| D092 | L21, R200 | [Durante Dar un plátano al mono se pierde la selección al señalar el suelo. En la copia se conserva incluso al pulsar una salida.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D093 | L31, R51, R198 | En la reja de la cárcel la señal asociada a AD 47 supera 0,0003 entre 46,67 y 1.316,67 ms frente a 6,67 y 1.260 en el motor. Falta separar el retardo del mezclador. | Discrepancia detectada |
| D094 | L52, R57 | [Los banderines usaban una secuencia local en vez del sorteo compartido de la partida.](research/recorrido_vga_azar.py) | Corregida y verificada contra el original |
| D095 | R135, R133 | [El retrato y los fuegos sorteaban con secuencias independientes y se perdía la fase de SC 160 en los créditos.](research/auditoria_final_fuegos.py) | Corregida y verificada contra el original |
| D096 | L48, R149, R198 | [Los dos ataques de AD 10 se lanzan juntos en el motor. En la referencia se separan unos 4 ms.](research/auditoria_sonido_calibracion.py) | Corregida y verificada contra el original |
| D097 | R87, L85 | [LS 200 del encuentro cede al control global antes del sorteo del saludo. Al omitir esta espera cambiaba la frase en seis de ocho encuentros.](research/recorrido_vga_viajeros.py) | Corregida y verificada contra el original |
| D098 | L132, R39 | [Al ofrecer el recogedor de plátanos, Guybrush entregaba el objeto sin acercarse al punto de conversación con Herman.](research/auditoria_dar_herman.py) | Corregida y verificada contra el original |
| D099 | L35, R29 | [Al mirar la espada o pala en la calle baja el siguiente clic solo cerraba la descripción. La copia acepta la marcha mientras habla y retira el texto al mover la cámara.](research/partida_web_calle.py) | Corregida y verificada contra el original |
| D100 | L35, R29 | [El vendedor usaba el reposo en lugar de la acción 2 y los piratas dejaban tres píxeles grises encima de la calle.](research/partida_web_calle.py) | Corregida y verificada contra el original |
| D101 | L135, R93 | [Se pierden las luces de las ventanas 468 y 469 al volver tras el naufragio. Faltan 212 píxeles en la fachada y no se conserva su fase al guardar.](research/auditoria_final_boda.py) | Corregida y verificada contra el original |
| D102 | L25, R55, R195 | [En la huida faltaban cuatro ciclos con la pantalla sin texto y el último paso antes de abandonar la aldea.](research/auditoria_isla_directa.py) | Corregida y verificada contra el original |
| D103 | R91, L60 | [Sin salida de audio, la lección de esgrima conserva el anuncio del efecto 50 durante 150 pasos. En la copia ocupa unos 104.](research/recorrido_vga_gimnasio.py) | Corregida y verificada contra el original |
| D104 | R163, L33 | [Los dos paseantes del muelle aparecen por encima de los postes y la madera en el primer plano submarino. Hay 187 píxeles de solapamiento en el ciclo 910.](research/auditoria_vga_pueblo.py) | Corregida y verificada contra el original |
| D105 | L72, R105 | [Durante la alarma del capitán el motor retiene las órdenes hasta que desaparece el texto en el ciclo 80. La copia devuelve el control en el 57.](research/auditoria_mar_alarma.py) | Corregida y verificada contra el original |
| D106 | L83, R93 | [El menú del pirata del muelle no acepta la respuesta hasta once ciclos después de dibujarse.](research/auditoria_final_boda.py) | Corregida y verificada contra el original |
| D107 | L35, R29 | Con la cámara en 152 faltan tres píxeles de un pie en el refresco del original frente al dibujo de Isla. En el siguiente ciclo esos tres píxeles permanecen en la página interna de la copia. | Discrepancia detectada |
| D108 | L78 | Tras el corte al menú de la iglesia quedan 17, 14 y 25 píxeles del fondo anterior en tres capturas. De 765 cuadros se han igualado 745. Queda separar el barrido y las transiciones de la imagen calculada. | Discrepancia detectada |
| D109 | L33, R163 | [En tres inmersiones la copia dejó 1.849 trazas de las salidas de peces reflejados en la columna X=0. Cada una conserva el píxel anterior. Isla vuelve a pintar esa columna.](research/auditoria_vga_pueblo.py) | Corregida y verificada contra el original |
| D110 | L33, R163 | [La marcha vertical de los peces, el banco tras cada travesía, las burbujas y el nudo de la cuerda usan capas o cuadros incorrectos durante la inmersión.](research/auditoria_vga_pueblo.py) | Corregida y verificada contra el original |
| D111 | L30, R113 | [Las visitas a la tienda usaban una semilla aislada. Faltaban consumos de la combinación, el orden de la campanilla y la ranura del comentario al guardar.](research/auditoria_azar_tienda.py) | Corregida y verificada contra el original |
| D112 | L38, L96 | [El original admite guardar y restaurar durante el saludo del mirador y el rótulo del capítulo. El motor rechaza ambos puntos.](research/partida_web_guardado.py) | Corregida y verificada contra el original |
| D113 | R198, R113, L38 | [Al seguir al tendero se interrumpe la música 114 en el mirador. La toma de la copia la conserva durante los tres bucles y el cambio al mapa.](research/auditoria_sonido_rutas.py) | Corregida y verificada contra el original |
| D114 | L39, L65, L48 | [La fase, el orden de actualización y los intervalos de los ciclos de paleta difieren en las cuevas y en la orilla.](research/auditoria_final_cuevas.py) | Corregida y verificada contra el original |
| D115 | R123, L59 | [Al quemar las cinco tarjetas de Stan y comprar otra, el original vuelve a mostrar cinco referencias pero la variable 277 vale uno. El motor solo muestra una.](research/auditoria_regalos_stan.py) | Corregida y verificada contra el original |
| D116 | L209 | [Abrir y Cerrar el cartel activan el puente en el motor. La copia rechaza esas órdenes.](research/recorrido_vga_bosque.py) | Corregida y verificada contra el original |
| D117 | L64 | [Al llegar del bosque el protagonista aparece de espaldas en lugar de mirar al frente.](research/recorrido_vga_bosque.py) | Corregida y verificada contra el original |
| D118 | R117, L209 | [Las luciérnagas se dibujan por delante de los árboles al pasar por una zona cubierta por la máscara 1.](research/recorrido_vga_bosque.py) | Corregida y verificada contra el original |
| D119 | L20, R125 | [Al llegar a la playa tras el vuelo, los pies del mono llegan a (294,106). El motor lo dirigía a (294,109) y el momento de recuperar el mando difiere.](research/auditoria_mar_vuelo.py) | Corregida y verificada contra el original |
| D120 | L35 | [Al entrar en la medición del centro de la calle en H-CMO continua ya hay un segundo paseante en marcha. La sonda inicial solo reproduce el próximo y difiere en 50 ciclos.](research/partida_web_calle.py) | Corregida y verificada contra el original |
| D121 | R33, L33, L41, L51 | La copia dibuja una cruz intermitente con 24 posiciones en blanco o en dos grises. La versión de escritorio usa el cursor del sistema y la captura nativa lo omite. | Discrepancia detectada |
| D122 | L30, R113 | [Acceder por 401 coloca al jugador en (80,126) en la copia. La primera orden de crédito empieza en otra posición en el motor.](research/auditoria_marcha_stan.py) | Corregida y verificada contra el original |
| D123 | L59, R113 | [El primer menú de Stan aparece con los pies en (370,104) y la cámara en 296. Al negociar se debe llegar a (428,42) de espaldas con cámara 296 o 264 según la visita.](research/auditoria_marcha_stan.py) | Corregida y verificada contra el original |
| D124 | L53 | [Al entrar al despacho por 473 o 633 el original deja al héroe en (91,97) de frente. El motor lo hace caminar a (114,108).](research/auditoria_vestibulo.py) | Corregida y verificada contra el original |
| D125 | L7 | [La entrada al camarote mantiene el control desde el inicio de la marcha hasta que termina la frase. La orientación final, el reloj y las órdenes durante el trayecto difieren.](research/auditoria_mar_camarote.py) | Corregida y verificada contra el original |
| D126 | L33, R163 | [F5 admite guardar durante la conversación bajo el agua, recupera posiciones, aire, voces y azar. El motor impide guardar durante toda la inmersión.](research/auditoria_vga_pueblo.py) | Corregida y verificada contra el original |
| D127 | R200, L33 | F5 ofrece nueve puestos en la copia y el motor presenta uno solo. La diferencia es relevante para conservar un estado anterior a un desenlace irreversible. | Discrepancia detectada |
| D128 | R73 | [Entre las cartelas 8 y 9 del prólogo se borran 4.288 posiciones de tinta dos muestras antes de que el original sustituya el texto.](research/partida_web_portada.py) | Corregida y verificada contra el original |
| D129 | L38, L96, R199 | [En el saludo la entrada individual de teclado o ratón adelanta una página. El original espera. Ambos botones juntos saltan la secuencia del mirador o el capítulo.](research/partida_web_controles.py) | Corregida y verificada contra el original |
| D130 | L65 | [La cámara no conserva el centro del ciclo anterior al activar la iluminación del pasillo. Recargar en (791,122) cambia hasta 47 píxeles del navegante.](research/auditoria_final_cuevas.py) | Corregida y verificada contra el original |
| D131 | L2, L3, L4, L5, L6, L18 | [Las órdenes de la barca pierden el último ciclo de SC 33. Al detenerse la estela y al llegar a la grieta difieren el reloj o la posición.](research/auditoria_litoral.py) | Corregida y verificada contra el original |
| D132 | L204, L215 | [En el bosque el aviso de cambio de disco y la vuelta a la bifurcación tras caminar sin mapa difieren de la copia.](research/recorrido_vga_bosque.py) | Corregida y verificada contra el original |
| D133 | L2, L3, L4, L5, L6 | Durante 344 ciclos de navegación se midieron 682 píxeles de estela que la copia oculta al consultar una máscara fuera de sus límites. Isla dibuja la estela completa. | Discrepancia detectada |
| D134 | L209, R143 | [Al alejarse del cartel del bosque, el tendero muestra una pose de marcha dos pasos antes de tiempo. En el paso 67 cambian 811 píxeles.](research/auditoria_cartel_bosque.py) | Corregida y verificada contra el original |
| D135 | L60 | [Al mostrar las dos preguntas del entrenamiento, las capas de ambos actores olvidan el último golpe. Cambian 1.219 píxeles de la vista.](research/recorrido_vga_preguntas.json) | Corregida y verificada contra el original |
| D136 | L38, R199 | [El saludo de la gobernadora comenzaba al alcanzar (154,106), un ciclo antes de reanudarse SC 2 en la copia.](research/partida_web_carta.py) | Corregida y verificada contra el original |
| D137 | L38, R113 | [Siguiendo al tendero, Isla entra al mapa en el ciclo 64 y la copia aún presenta al protagonista en (312,73).](research/partida_web_salidas.py) | Corregida y verificada contra el original |
| D138 | L43 | [La llegada por el acceso 593 coloca al protagonista en (96,132) en vez de (92,143).](research/recorrido_vga_pasajes.py) | Corregida y verificada contra el original |
| D139 | L64 | [Al usar la X antes de seleccionar objeto, el original espera un segundo objeto y admite la pala. Faltan las respuestas a órdenes rechazadas.](research/recorrido_vga_pasajes.py) | Corregida y verificada contra el original |
| D140 | R63, L7, L14, L19, L48 | [En el mapa y la receta, Dar espera destinatario en la copia y otros ocho verbos muestran un rechazo. El motor abre ambos documentos.](research/auditoria_mar_documentos.py) | Corregida y verificada contra el original |
| D141 | L57 | [La acción 10 del guardián del puente ignora 42 píxeles de máscara de primer plano.](research/recorrido_vga_pasajes.py) | Corregida y verificada contra el original |
| D142 | L43 | [El ciclo de once celdas del puro consume 55 pasos en el motor y alrededor de 33 en la copia.](research/recorrido_vga_pasajes.py) | Corregida y verificada contra el original |
| D143 | L135, R29 | [De vuelta a la calle, el motor suprime parte de la subida y entra en (750,128). El original recorre 27 ciclos de escalera y entra desde (762,129).](research/auditoria_escalera.py) | Corregida y verificada contra el original |
| D144 | L39 | [En siete posiciones de reposo de espaldas difieren de 6 a 12 píxeles de la cabeza del personaje.](research/auditoria_final_cuevas.py) | Corregida y verificada contra el original |
| D145 | L39 | [Al terminar el barrido alto desde la izquierda con el actor en (326,53), 86 píxeles cambian al recomponer la primera columna de franjas. Muestra 35026 de H-CMO-continua-f, cueva_2_1.](research/auditoria_final_cuevas.py) | Corregida y verificada contra el original |
| D146 | L80, L4, L6, L16 | En los 24 pares del fuerte, la presa y la fuga, la posición coincide y la dirección difiere. En la terraza puede cambiar también la posición de llegada. | Discrepancia detectada |
| D147 | L21 | Las cinco entregas de fruta de las 24 rutas ocurren desde posiciones distintas. Falta aislar la influencia del punto de clic y del destino del mono. | Discrepancia detectada |
| D148 | L12 | [La sala arranca con cámara 0 en las 24 marcas de la copia y con 64 en el motor. Al acercarse a la nariz el origen de la cámara no conserva las franjas de ocho píxeles.](research/auditoria_explanada.py) | Corregida y verificada contra el original |
| D149 | L25 | [Al recibir la llave el protagonista está en (477,140) en la copia y (480,139) en el motor. La cámara difiere también en los 24 perfiles.](research/auditoria_llave.py) | Corregida y verificada contra el original |
| D150 | R65, L14, L19 | En cocina y cubierta hay 607 respuestas distintas en 832 combinaciones. En 418 se conserva un segundo objeto activo que debería consumirse al terminar la orden. | Discrepancia detectada |
| D151 | R163, L33 | La fauna diverge por primera vez en los ciclos 938, 1.033, 925, 1.035 y 963 según la semilla. Los tiempos de texto de la copia duran de seis a diez unidades por ciclo. También difieren el aviso y el ahogo entre seis y ocho ciclos. | Discrepancia detectada |
| D152 | R141, L218, L203, L202 | [Al seguir al tendero, su traje tapa 22, 537 y 632 píxeles de vegetación respectivamente. La copia respeta la máscara 1.](research/auditoria_marcha_bosque.py) | Corregida y verificada contra el original |
| D153 | R23, L2, L3, L4, L5, L6 | [En siete tramos de los mapas faltaba el sorteo de SC 24 y LS 200 usaba un generador separado. Los registros divergían en los 576 ciclos.](research/auditoria_azar_isla.py) | Corregida y verificada contra el original |
| D154 | L134, R29 | [Corregidos los clics sobre la cámara anterior. Coinciden 26 de 28 órdenes. En el primer cuadro visible de H-MOC-continua-i, la copia ignora ambos botones y el motor acepta los dos.](research/auditoria_control_iglesia.py) | Discrepancia detectada |
| D155 | L12, R77 | [Al soltar la nariz faltaba un paso y se reanudaba la marcha un ciclo tarde. También diferían el camino desde la zona 13, los giros y los primeros pasos tras cruzar las puertas.](research/auditoria_explanada.py) | Corregida y verificada contra el original |
| D156 | L12 | [El tótem ocultaba el borde izquierdo de la nariz al señalarlo. El mono colgado se podía seleccionar antes de recibir la llave de Herman.](research/auditoria_explanada.py) | Corregida y verificada contra el original |

## Registro del plan

Los enlaces remiten a las mediciones previas. En las fichas se distinguen los datos de discos, las ejecuciones de rutinas originales bajo condiciones fijadas y las comprobaciones del motor. El alcance de una prueba de rutina se limita a las entradas y salidas observadas. Para verificar un juego completo se exige ejecución de ambos programas. R181 se conserva por la parte de [créditos](research/fidelidad/cierre-final.md#r181) en R133. Quedan fuera el editor, la distribución y el inventario de depuración.

### Escenas y objetos

| ID | Comprobación | Límite previo | Fichas | Estado actual |
|---|---|---|---|---|
| R29 | Barridos, texto superpuesto y cámara al recorrer las calles y el muelle | Sí | [mirador](research/fidelidad/cierre-mirador.md#r29) | [Discrepancia detectada](research/partida_web_calle.md) |
| R33 | Paletas, iluminación de entrada, fondos y cable | Sí | [taberna](research/fidelidad/cierre-taberna.md#r33) | [Discrepancia detectada](research/fidelidad/comparacion-vga.md#d029-y-d038-en-1310) |
| R43 | Ojos de Mancomb, objeto 897 y activación de LS 201 en el retrato del vendedor | Sí | [taberna](research/fidelidad/cierre-taberna.md#r43) | Pendiente |
| R57 | Posición de los banderines y orden de sus sorteos en el claro | Sí | [duelos](research/fidelidad/cierre-duelos.md#r57) | [Corregida y verificada contra el original](research/fidelidad/ampliacion-duelos.md) |
| R59 | Proyección de la puerta, trayecto a la cocina y cacerola bajo la mesa | — | [taberna](research/fidelidad/cierre-taberna.md#r59) | [Corregida y verificada contra el original](research/partida_web_taberna.md) |
| R61 | Grieta, color del fondo y tiempos de escalada | Sí | [isla](research/fidelidad/cierre-isla.md#r61) | Pendiente |
| R99 | Aves, lente, catalejo, cambios de paleta y pose de la cima | Sí | [isla](research/fidelidad/cierre-isla.md#r99) | [En investigación](research/auditoria_isla.md#r99--catalejo) |
| R101 | Estela, selección de siluetas, escala, aleteo y cruce de buitres | Sí | [isla](research/fidelidad/cierre-isla.md#r101) | [Corregida y verificada contra el original](research/auditoria_isla.md#r101--dos-aves) |
| R115 | Cuatro barridos de excavación, agujero y pulsaciones de Esc | — | [duelos](research/fidelidad/cierre-duelos.md#r115) | [Comparada y coincidente](research/fidelidad/partidas-vga.md#r115--excavación) |
| R117 | Marcha, luz y distancia a las luciérnagas | Sí | [duelos](research/fidelidad/cierre-duelos.md#r117) | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| R121 | Eco, cacerola del circo y activación de LS 210 | Sí | [duelos](research/fidelidad/cierre-duelos.md#r121) | [Discrepancia detectada](research/fidelidad/ampliacion-duelos.md) |
| R149 | Cámaras anchas, regreso del poste y aviso acústico | Sí | [comercio](research/fidelidad/cierre-comercio.md#r149), [mar](research/fidelidad/cierre-mar.md#r149) | [En investigación](research/auditoria_mar.md) |
| R159 | Luces, banderines y selección en los accesos del astillero | Sí | [comercio](research/fidelidad/cierre-comercio.md#r159) | [En investigación](research/auditoria_comercio.md) |
| R161 | Coordenadas de la cuerda, aire, paleta y flotación | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r161) | [Corregida y verificada contra el original](research/auditoria_pueblo.md#r161) |
| R163 | Agua, peces, algas y frases de los paseantes | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r163) | [Discrepancia detectada](research/auditoria_pueblo.md) |
| R171 | Objetos invisibles, máscaras incompletas, capas, trajes y cruce detrás de los piratas | Sí | [taberna](research/fidelidad/cierre-taberna.md#r171) | [En investigación](research/partida_web_taberna.md) |
| R177 | Ciclos de color y paleta de los actores del pasillo y las cuevas | Sí | [final](research/fidelidad/cierre-final.md#r177) | Pendiente |
| R179 | Reloj del laberinto durante la partida | Sí | [final](research/fidelidad/cierre-final.md#r179) | Pendiente |

### Personajes y animaciones

| ID | Comprobación | Límite previo | Fichas | Estado actual |
|---|---|---|---|---|
| R23 | Acercamiento y giros del mono, azar al cambiar de sala y sorteos simultáneos | Sí | [isla](research/fidelidad/cierre-isla.md#r23), [general](research/fidelidad/cierre-general.md#r23) | [En investigación](research/fidelidad/partidas-vga.md) |
| R41 | Lectura de la carta de Carla, salida y variante sin disco fijo | Sí | [duelos](research/fidelidad/cierre-duelos.md#r41) | Pendiente |
| R67 | Escalada al salir del agua, color al límite del aire y variante sin disco fijo | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r67) | Pendiente |
| R75 | Giro de los anfitriones y reinicio de los gestos al acabar el diálogo | Sí | [isla](research/fidelidad/cierre-isla.md#r75) | [En investigación](research/auditoria_isla.md) |
| R77 | Pose frente a los nueve ídolos y reacción del mono | Sí | [isla](research/fidelidad/cierre-isla.md#r77) | [En investigación](research/fidelidad/partidas-vga.md#tramos-con-cámara-y-movimiento) |
| R89 | Persecución en casa de Meathook y control de la puerta antes de LS 207 | Sí | [comercio](research/fidelidad/cierre-comercio.md#r89) | [En investigación](research/auditoria_comercio.md) |
| R91 | Retroceso en la puerta, Esc, clase, capas y frase de salida de Smirk | Sí | [duelos](research/fidelidad/cierre-duelos.md#r91) | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| R93 | Desaparición del invitado en la calle de la boda | Sí | [final](research/fidelidad/cierre-final.md#r93) | [Corregida y verificada contra el original](research/auditoria_final.md) |
| R119 | Parada en el camino de la carpa y marca 16 de la zona 7 | — | [duelos](research/fidelidad/cierre-duelos.md#r119) | [Corregida y verificada contra el original](research/fidelidad/partidas-vga.md#r119--entrada-a-la-carpa) |
| R127 | Visita de Herman al fuerte, desplazamientos y gestos | Sí | [isla](research/fidelidad/cierre-isla.md#r127) | [En investigación](research/auditoria_isla.md) |
| R129 | Escalas, trayectorias, cámara y rótulos de los reintentos | Sí | [final](research/fidelidad/cierre-final.md#r129), [sonidos](research/fidelidad/cierre-sonidos.md#r129) | [En investigación](research/auditoria_final.md) |
| R131 | Invitado y novio al cruzar el altar | Sí | [final](research/fidelidad/cierre-final.md#r131) | [Corregida y verificada contra el original](research/auditoria_final.md) |
| R137 | Dos despedidas de Otis, distancias y giros | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r137) | Pendiente |
| R139 | Arenque, rostro, gesto del duende y retirada del aviso | Sí | [comercio](research/fidelidad/cierre-comercio.md#r139) | [Corregida y verificada contra el original](research/auditoria_comercio.md) |
| R141 | Salida del tendero por el fondo del bosque | — | [comercio](research/fidelidad/cierre-comercio.md#r141) | [Corregida y verificada contra el original](research/auditoria_comercio.md) |
| R143 | Giros y cadencia del seguimiento en las doce salas | Sí | [comercio](research/fidelidad/cierre-comercio.md#r143) | [En investigación](research/auditoria_comercio.md) |
| R145 | Lámpara y cadena, mesas, avisos, pausas, desvíos y relojes del cocinero | Sí | [taberna](research/fidelidad/cierre-taberna.md#r145) | [En investigación](research/partida_web_taberna.md) |
| R153 | Sheriff, acercamiento y mirilla de Otis | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r153) | Pendiente |
| R155 | Capas, ladridos, comida y vuelta al reposo de los caniches | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r155) | Pendiente |
| R173 | Sacar y guardar la cabeza, búsqueda y cambios de traje | Sí | [final](research/fidelidad/cierre-final.md#r173) | [En investigación](research/auditoria_mar.md) |
| R183 | Puerta reforzada, visitas repetidas y poses de la choza elevada | Sí | [isla](research/fidelidad/cierre-isla.md#r183) | Pendiente |
| R189 | Encuentro del callejón y memoria del sheriff en la cárcel | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r189) | En investigación |

### Sonido y música

| ID | Comprobación | Límite previo | Fichas | Estado actual |
|---|---|---|---|---|
| R51 | Antorchas de la cárcel, vertido y duración del efecto 47 | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r51), [sonidos](research/fidelidad/cierre-sonidos.md#r51) | [Discrepancia detectada](research/auditoria_sonido_rutas.md) |
| R53 | Tiendas, gesto y sonido de apertura y cierre de la puerta | — | [pueblo](research/fidelidad/cierre-pueblo.md#r53) | [Comparada y coincidente](research/fidelidad/ciclos-vga.md#inmersión-aves-y-puertas) |
| R71 | Mecha tras una interrupción y sincronización del disparo | Sí | [mar](research/fidelidad/cierre-mar.md#r71) | [En investigación](research/auditoria_mar.md) |
| R73 | Música de apertura, textos, máscaras y ritmo del prólogo | Sí | [sonidos](research/fidelidad/cierre-sonidos.md#r73) | [En investigación](research/partida_web_portada.md) |
| R105 | Pausas del barco fantasma, salida del camarote y ambientes simultáneos | Sí | [final](research/fidelidad/cierre-final.md#r105), [sonidos](research/fidelidad/cierre-sonidos.md#r105) | [En investigación](research/auditoria_mar.md) |
| R133 | Bucle de créditos, mezcla y colas de las notas del epílogo | Sí | [final](research/fidelidad/cierre-final.md#r133), [sonidos](research/fidelidad/cierre-sonidos.md#r133) | [En investigación](research/auditoria_sonido_rutas.md) |
| R135 | Figuras de los fuegos y efectos 17 a 20 durante el diálogo | Sí | [final](research/fidelidad/cierre-final.md#r135), [sonidos](research/fidelidad/cierre-sonidos.md#r135) | [Corregida y verificada contra el original](research/auditoria_sonido_mezcla.md#r135) |
| R165 | Música de la promesa, entrada del muelle, objeto 439 y LS 200 | Sí | [mirador](research/fidelidad/cierre-mirador.md#r165), [sonidos](research/fidelidad/cierre-sonidos.md#r165) | Pendiente |
| R187 | Iluminación y música de la iglesia durante la primera parte | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r187) | [En investigación](research/auditoria_sonido.md) |
| R198 | Partituras, efectos, prioridades, fase, mezcla, tarjetas y migración de recursos | Sí | [sonidos](research/fidelidad/cierre-sonidos.md#r198), [general](research/fidelidad/cierre-general.md#r198) | [Discrepancia detectada](research/auditoria_sonido_mezcla.md) |
| R201 | Señal, silencio y recuperación del sonido en las plataformas disponibles | Sí | [sonidos](research/fidelidad/cierre-sonidos.md#r201) | [En investigación](research/auditoria_sonido_mezcla.md) |

### Diálogos y tiempos

| ID | Comprobación | Límite previo | Fichas | Estado actual |
|---|---|---|---|---|
| R31 | Disolución del muelle y demás transiciones | Sí | [mirador](research/fidelidad/cierre-mirador.md#r31) | [En investigación](research/partida_web_barrido.md) |
| R35 | Saludo de Carla, iluminación, pausas y regreso del primer plano | — | [duelos](research/fidelidad/cierre-duelos.md#r35) | [En investigación](research/fidelidad/cierre-duelos.md#r35) |
| R45 | Nube, sueño, avistamiento y secuencias anidadas de SC 18 y SC 19 | Sí | [mar](research/fidelidad/cierre-mar.md#r45) | [Discrepancia detectada](research/auditoria_mar.md) |
| R47 | Verbos tras un cambio de sala y primer paso en el bosque | Sí | [comercio](research/fidelidad/cierre-comercio.md#r47) | [Corregida y verificada contra el original](research/auditoria_comercio.md) |
| R49 | Llamada de esgrima e intento de cerrar la puerta al salir desde depuración | — | [duelos](research/fidelidad/cierre-duelos.md#r49) | [Corregida y verificada contra el original](research/fidelidad/partidas-vga.md#r49--puerta-del-gimnasio) |
| R55 | Salida del poblado, primeros planos y devolución del recoge-plátanos | Sí | [isla](research/fidelidad/cierre-isla.md#r55) | [En investigación](research/auditoria_isla.md) |
| R63 | Transiciones del mapa, la receta y el retrato de Meathook | Sí | [mar](research/fidelidad/cierre-mar.md#r63) | [En investigación](research/auditoria_mar.md) |
| R79 | Oreja, explanada, devolución del control y cierre LS 201 | Sí | [isla](research/fidelidad/cierre-isla.md#r79) | Pendiente |
| R81 | Cartelas, saltos de línea y paso del mapa al rótulo aéreo | Sí | [mirador](research/fidelidad/cierre-mirador.md#r81) | [En investigación](research/partida_web.md) |
| R83 | Bandera, composición del texto y transiciones de la travesía | — | [mar](research/fidelidad/cierre-mar.md#r83) | [Discrepancia detectada](research/auditoria_mar.md) |
| R85 | Insignia, anuncio, retratos, anulación y cambios de paleta | Sí | [taberna](research/fidelidad/cierre-taberna.md#r85) | Pendiente |
| R87 | Esperas de esgrima, conversaciones de los viajeros y reloj del texto | Sí | [duelos](research/fidelidad/cierre-duelos.md#r87), [mirador](research/fidelidad/cierre-mirador.md#r87) | [En investigación](research/recorrido_vga_viajeros.py) |
| R107 | Retrato de la gobernadora, duración de las frases y reanudación de SC 116 | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r107) | [Corregida y verificada contra el original](research/auditoria_pueblo.md) |
| R109 | Mirada del navegante, entrega del collar y devolución del control | Sí | [final](research/fidelidad/cierre-final.md#r109) | [En investigación](research/fidelidad/partidas-vga.md#d017--regreso-del-retrato-al-acantilado) |
| R113 | Ausencias del tendero, saludo, mostrador y primeras órdenes | Sí | [comercio](research/fidelidad/cierre-comercio.md#r113) | [En investigación](research/auditoria_comercio.md) |
| R147 | Consulta vudú e interrupciones antes y después de reaparecer la vidente | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r147) | [Corregida y verificada contra el original](research/auditoria_pueblo.md) |
| R157 | Robos, intervenciones, animaciones y llamadas del despacho | Sí | [pueblo](research/fidelidad/cierre-pueblo.md#r157) | Pendiente |
| R195 | Intervenciones en la aldea y última frase antes de salir al norte | — | [isla](research/fidelidad/cierre-isla.md#r195) | [En investigación](research/auditoria_isla.md) |
| R199 | Presentación, entrada del mirador, seguimiento y primera orden | Sí | [mirador](research/fidelidad/cierre-mirador.md#r199) | [Corregida y verificada contra el original](research/partida_web_carta.md) |

### Interacciones y progresión

| ID | Comprobación | Límite previo | Fichas | Estado actual |
|---|---|---|---|---|
| R27 | Dos finales, puertas móviles, vuelta, sorteos intercalados y conversaciones alternativas | Sí | [final](research/fidelidad/cierre-final.md#r27) | Pendiente |
| R37 | Cadencia de la entrega genérica y activación ordinaria de SC 10 | Sí | [comercio](research/fidelidad/cierre-comercio.md#r37) | [En investigación](research/auditoria_comercio.md) |
| R39 | Cacerola y doblones, cola de órdenes y reinicio de SC 13 | Sí | [comercio](research/fidelidad/cierre-comercio.md#r39) | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1315) |
| R65 | Tinta sobre otros objetos del inventario y sobre el escenario | Sí | [mar](research/fidelidad/cierre-mar.md#r65) | [Discrepancia detectada](research/auditoria_mar.md) |
| R69 | Fuego y pétalo desde la interfaz de la cocina | Sí | [mar](research/fidelidad/cierre-mar.md#r69) | [Comparada y coincidente](research/auditoria_mar.md) |
| R95 | Montón 927 y momento de la interrupción de LeChuck | Sí | [final](research/fidelidad/cierre-final.md#r95) | [En investigación](research/auditoria_final.md) |
| R97 | Presa, distancia de encendido, efectos y golpe de la piedra | Sí | [isla](research/fidelidad/cierre-isla.md#r97) | [En investigación](research/auditoria_isla.md) |
| R103 | Selección de los hermanos, inventario, disparo, caída y discusión | Sí | [duelos](research/fidelidad/cierre-duelos.md#r103) | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| R123 | Folletos de Stan y combinaciones a bordo y en tierra | Sí | [comercio](research/fidelidad/cierre-comercio.md#r123) | [En investigación](research/auditoria_comercio.md) |
| R125 | Enlace de cubierta a mar, título musical y llegada a la playa | — | [mar](research/fidelidad/cierre-mar.md#r125) | [En investigación](research/auditoria_mar.md) |
| R151 | Cámara, puerta 477 y verbos especiales de Meathook | Sí | [comercio](research/fidelidad/cierre-comercio.md#r151) | [En investigación](research/auditoria_comercio.md) |
| R167 | Cuadro, sol, poste, clases cambiantes y combinaciones de Usar | Sí | [mar](research/fidelidad/cierre-mar.md#r167) | [Corregida y verificada contra el original](research/auditoria_mar.md) |
| R169 | Acceso a la bodega, marca 321, efectos y reenvío del vino | Sí | [mar](research/fidelidad/cierre-mar.md#r169) | [En investigación](research/auditoria_mar.md) |
| R175 | Quince detalles del laberinto, alcance y gestos al examinarlos | — | [final](research/fidelidad/cierre-final.md#r175) | [Corregida y verificada contra el original](research/fidelidad/partidas-vga.md#r175--detalles-de-la-cueva) |
| R185 | Preguntas del poblado, retirada, cámara y pérdida del barco | Sí | [isla](research/fidelidad/cierre-isla.md#r185) | Pendiente |
| R191 | Regreso con Herman, acantilado y hundimiento | Sí | [final](research/fidelidad/cierre-final.md#r191) | [En investigación](research/auditoria_final.md) |
| R193 | Lectura de la guía en partida, caída de la fruta, trayectoria y seguimiento del mono | — | [final](research/fidelidad/cierre-final.md#r193), [general](research/fidelidad/cierre-general.md#r193) | Pendiente |
| R197 | Funciones localizadas, temporización, eventos, sonido y estado persistente | Sí | [sonidos](research/fidelidad/cierre-sonidos.md#r197), [general](research/fidelidad/cierre-general.md#r197) | Pendiente |
| R200 | Continuidad entre capítulos, puzles, variantes de inventario y ramas de la partida | Sí | [final](research/fidelidad/cierre-final.md#r200), [isla](research/fidelidad/cierre-isla.md#r200), [mar](research/fidelidad/cierre-mar.md#r200), [mirador](research/fidelidad/cierre-mirador.md#r200), [pueblo](research/fidelidad/cierre-pueblo.md#r200), [sonidos](research/fidelidad/cierre-sonidos.md#r200), [taberna](research/fidelidad/cierre-taberna.md#r200), [general](research/fidelidad/cierre-general.md#r200) | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1315) |
| R202 | Pruebas de principio a fin y alcance de la comparación | Sí | [general](research/fidelidad/cierre-general.md#r202) | En investigación |

## Matriz de ubicaciones

Se usan los identificadores de Location. La misma sala de datos puede tener entradas, objetos y guiones distintos. Las visitas corresponden a los dos recorridos base. Cada ubicación exige cotejar la entrada, los cambios y la salida, con fondos y paletas, máscaras y objetos, personajes, animaciones, cámara, voces de sonido, diálogos, acciones, inventario, guardado y tiempos que correspondan. También cuentan los primeros planos, transiciones y escenas intermedias de sus guiones.

Las columnas de imágenes dan los pares de capturas disponibles y los que tienen el mismo pie, orientación, cámara y sala en la matriz de 1.3.16. Un cero solo se refiere a esta serie.

| ID | Ubicación | Visitas internas | Imágenes | Misma vista | Contraste directo |
|---|---|---:|---:|---:|---|
| L2 | Jungle | 21 | 0 | 0 | [Discrepancia detectada](research/auditoria_litoral.md) |
| L3 | West | 6 | 0 | 0 | [Discrepancia detectada](research/auditoria_litoral.md) |
| L4 | Center | 12 | 24 | 0 | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| L5 | East | 14 | 0 | 0 | [Discrepancia detectada](research/auditoria_litoral.md) |
| L6 | North | 18 | 24 | 0 | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| L7 | Cabin | 4 | 24 | 24 | [En investigación](research/auditoria_mar.md) |
| L8 | Hold | 4 | 24 | 24 | Pendiente |
| L9 | Passage | 12 | 0 | 0 | Pendiente |
| L11 | Summit | 3 | 0 | 0 | Pendiente |
| L12 | Plaza | 8 | 72 | 0 | [En investigación](research/auditoria_isla.md#d148--cámara-de-la-explanada-lf-12) |
| L14 | Galley | 4 | 24 | 24 | [Discrepancia detectada](research/auditoria_mar.md) |
| L15 | River | 6 | 0 | 0 | [En investigación](research/auditoria_isla.md) |
| L16 | Terrace | 5 | 24 | 0 | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| L17 | Mast | 2 | 24 | 24 | Pendiente |
| L18 | Crack | 2 | 24 | 24 | [En investigación](research/auditoria_litoral.md) |
| L19 | Deck | 10 | 24 | 24 | [Discrepancia detectada](research/auditoria_mar.md) |
| L20 | Beach | 10 | 48 | 48 | [En investigación](research/auditoria_mar.md) |
| L21 | Grove | 2 | 144 | 24 | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| L25 | Village | 12 | 180 | 156 | [En investigación](research/auditoria_isla.md) |
| L27 | Hut | 4 | 24 | 24 | Pendiente |
| L28 | Bar | 8 | 240 | 240 | [En investigación](research/partida_web_taberna.md) |
| L29 | Fortune | 2 | 0 | 0 | [En investigación](research/auditoria_pueblo.md) |
| L30 | Store | 6 | 24 | 24 | [En investigación](research/auditoria_comercio.md) |
| L31 | Jail | 6 | 24 | 24 | [Discrepancia detectada](research/auditoria_comercio.md) |
| L32 | Alley | 1 | 0 | 0 | [En investigación](research/fidelidad/partidas-vga.md) |
| L33 | Dock | 24 | 144 | 144 | [Discrepancia detectada](research/auditoria_pueblo.md) |
| L34 | HighStreet | 24 | 0 | 0 | Pendiente |
| L35 | Street | 18 | 0 | 0 | [Discrepancia detectada](research/partida_web_calle.md) |
| L36 | Mansion | 6 | 0 | 0 | [En investigación](research/auditoria_pueblo.md) |
| L37 | House | 2 | 0 | 0 | [En investigación](research/fidelidad/ciclos-vga.md#compras-y-cartas) |
| L38 | Lookout | 12 | 24 | 24 | [En investigación](research/partida_web_guardado.md) |
| L39 | Maze | 3 | 24 | 6 | [En investigación](research/auditoria_final.md) |
| L40 | Pond | 2 | 24 | 24 | [En investigación](research/auditoria_mar.md) |
| L41 | Kitchen | 4 | 120 | 120 | [Discrepancia detectada](research/partida_web_taberna.md) |
| L43 | Gym | 4 | 0 | 0 | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| L45 | Altar | 2 | 96 | 96 | Pendiente |
| L48 | Shore | 4 | 0 | 0 | [En investigación](research/auditoria_final.md) |
| L51 | Tent | 2 | 144 | 144 | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1315) |
| L52 | Clearing | 4 | 72 | 72 | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| L53 | Foyer | 4 | 48 | 48 | [En investigación](research/auditoria_pueblo.md) |
| L57 | Bridge | 2 | 0 | 0 | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| L59 | Shipyard | 6 | 72 | 72 | [En investigación](research/auditoria_comercio.md) |
| L60 | GymInside | 2 | 0 | 0 | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| L61 | Master | 6 | 0 | 0 | [En investigación](research/fidelidad/comparacion-vga.md) |
| L64 | Treasure | 2 | 48 | 48 | [En investigación](research/fidelidad/ampliacion-duelos.md) |
| L65 | HellHall | 3 | 24 | 24 | [En investigación](research/auditoria_final.md) |
| L69 | Sanctuary | 4 | 24 | 24 | Pendiente |
| L70 | Cliff | 6 | 252 | 252 | [En investigación](research/auditoria_final.md) |
| L71 | Brig | 2 | 24 | 24 | Pendiente |
| L72 | CaptainRoom | 2 | 48 | 48 | [En investigación](research/auditoria_mar.md) |
| L73 | Bunks | 12 | 96 | 96 | Pendiente |
| L74 | Cellar | 2 | 48 | 48 | Pendiente |
| L75 | Hull | 8 | 96 | 96 | Pendiente |
| L77 | GhostDeck | 12 | 72 | 72 | [En investigación](research/fidelidad/partidas-vga.md#tramos-con-cámara-y-movimiento) |
| L78 | Church | 2 | 24 | 24 | [Discrepancia detectada](research/auditoria_final.md) |
| L80 | Fort | 2 | 24 | 0 | [Discrepancia detectada](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| L83 | ReturnDock | 2 | 48 | 48 | [En investigación](research/auditoria_final.md) |
| L85 | Island | 33 | 324 | 324 | [En investigación](research/recorrido_vga_viajeros.py) |
| L96 | Chapter | 2 | 0 | 0 | [En investigación](research/partida_web_guardado.md) |
| L130 | WestBeach | 1 | 0 | 0 | [En investigación](research/auditoria_isla.md) |
| L131 | EastBeach | 2 | 0 | 0 | [En investigación](research/auditoria_isla.md) |
| L132 | NorthBeach | 8 | 0 | 0 | [En investigación](research/auditoria_comercio.md) |
| L134 | ReturnHigh | 2 | 24 | 24 | [Discrepancia detectada](research/auditoria_final.md) |
| L135 | ReturnStreet | 2 | 48 | 48 | [En investigación](research/auditoria_final.md) |
| L159 | LastYard | 2 | 168 | 168 | [En investigación](research/auditoria_final.md) |
| L178 | EarlyChurch | 1 | 0 | 0 | Pendiente |
| L201 | Bosque 201 | 5 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L202 | Bosque 202 | 3 | 0 | 0 | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| L203 | Bosque 203 | 3 | 0 | 0 | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| L204 | Bosque 204 | 4 | 0 | 0 | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| L205 | Bosque 205 | 5 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L206 | Bosque 206 | 2 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L207 | Bosque 207 | 3 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L208 | Bosque 208 | 2 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L209 | Bosque 209 | 3 | 0 | 0 | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| L210 | Bosque 210 | 2 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L211 | Bosque 211 | 5 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L212 | Bosque 212 | 5 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L213 | Bosque 213 | 6 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L214 | Bosque 214 | 2 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L215 | Bosque 215 | 7 | 0 | 0 | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| L216 | Bosque 216 | 4 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L217 | Bosque 217 | 4 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L218 | ForkTrail | 6 | 0 | 0 | [Corregida y verificada contra el original](research/fidelidad/bosque-vga.md) |
| L219 | Bosque 219 | 2 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L220 | Bosque 220 | 6 | 0 | 0 | [Comparada y coincidente](research/fidelidad/bosque-vga.md) |
| L272 | Ship | 4 | 0 | 0 | Pendiente |

## Partidas de principio a créditos

C representa a Carla, M a Meathook y O a Otis. Se conservan los dos órdenes de las pruebas de la primera parte de las rutas del motor. Cada recorrido requiere marcas equivalentes de sala, puzles, inventario, final, créditos, tiempos acumulados y azar. Una instantánea del emulador solo facilita la repetición. Para las recargas hay que usar la función de guardado de cada juego.

Se cuentan marcas, inventarios idénticos en cantidad y orden, y posiciones con orientación y cámara coincidentes. Se muestra la serie de 1.3.16.

| ID | Salida | Reclutamiento | Partida | Marcas | Inventarios | Posiciones | Contraste directo |
|---|---|---|---|---:|---:|---:|---|
| H-CMO-continua | Herman | CMO | continua | 129 | 129 | 116 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-CMO-recargas | Herman | CMO | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-COM-continua | Herman | COM | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-COM-recargas | Herman | COM | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-MCO-continua | Herman | MCO | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-MCO-recargas | Herman | MCO | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-MOC-continua | Herman | MOC | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-MOC-recargas | Herman | MOC | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-OCM-continua | Herman | OCM | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-OCM-recargas | Herman | OCM | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-OMC-continua | Herman | OMC | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| H-OMC-recargas | Herman | OMC | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-CMO-continua | la tripulación | CMO | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-CMO-recargas | la tripulación | CMO | recargas | 132 | 132 | 119 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-COM-continua | la tripulación | COM | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-COM-recargas | la tripulación | COM | recargas | 132 | 132 | 119 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-MCO-continua | la tripulación | MCO | continua | 129 | 129 | 116 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-MCO-recargas | la tripulación | MCO | recargas | 132 | 132 | 119 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-MOC-continua | la tripulación | MOC | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-MOC-recargas | la tripulación | MOC | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-OCM-continua | la tripulación | OCM | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-OCM-recargas | la tripulación | OCM | recargas | 132 | 132 | 118 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-OMC-continua | la tripulación | OMC | continua | 129 | 129 | 115 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |
| T-OMC-recargas | la tripulación | OMC | recargas | 132 | 132 | 119 | [En investigación](research/fidelidad/partidas-completas-vga.md#cruce-de-1316) |

## Reproducción

El [protocolo](research/fidelidad/partidas-vga.md) explica qué se lee en la copia y cómo repetir la ruta. Actualizar el [registro](research/fidelidad/vga-registro.json) y ejecutar `python -B research/auditoria.py`. Añadir `--check` para comprobar el informe sin escribirlo.
