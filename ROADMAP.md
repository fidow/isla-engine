# Plan y comprobaciones de Isla Engine

La revisión de fidelidad parte de las [93 entradas del plan histórico](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md#L23). Cada número R conserva la línea de origen. Cuando una entrada reunía varias preguntas, la ficha enlazada da un resultado y una prueba por cuestión.

**Coincide** identifica el dato que se pudo contrastar. **Corregido** señala una discrepancia con prueba de regresión. **Limitación** explica qué dato sigue sin confirmación y por qué. La misma entrada puede tener varios resultados. Las pruebas del motor, las lecturas de los discos y las ejecuciones de las rutinas originales se distinguen en cada ficha.

Para repetir los ensayos, consulta [método y recorridos](research/fidelidad/cierre-general.md), [índice de investigación](research/README.md) y [control de referencias](research/verificar_fidelidad.py). El [objetivo de 1.0.0](docs/objetivo.md) y el [historial](PROGRESS.md) se conservan aparte.

## Escenas y objetos

| Ref. | Comprobación | Resultados y evidencia |
|---|---|---|
| R29 | Barridos, texto superpuesto y cámara al recorrer las calles y el muelle | [Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r29) |
| R33 | Paletas, iluminación de entrada, fondos y cable | [Coincide, limitación](research/fidelidad/cierre-taberna.md#r33) |
| R43 | Ojos de Mancomb, objeto 897 y activación de LS 201 en el retrato del vendedor | [Corregido, limitación](research/fidelidad/cierre-taberna.md#r43) |
| R57 | Posición de los banderines y orden de sus sorteos en el claro | [Coincide, limitación](research/fidelidad/cierre-duelos.md#r57) |
| R59 | Proyección de la puerta, trayecto a la cocina y cacerola bajo la mesa | [Coincide, corregido](research/fidelidad/cierre-taberna.md#r59) |
| R61 | Grieta, color del fondo y tiempos de escalada | [Corregido, limitación](research/fidelidad/cierre-isla.md#r61) |
| R99 | Aves, lente, catalejo, cambios de paleta y pose de la cima | [Corregido, limitación](research/fidelidad/cierre-isla.md#r99) |
| R101 | Estela, selección de siluetas, escala, aleteo y cruce de buitres | [Coincide, corregido, limitación](research/fidelidad/cierre-isla.md#r101) |
| R115 | Cuatro barridos de excavación, agujero y pulsaciones de Esc | [Coincide](research/fidelidad/cierre-duelos.md#r115) |
| R117 | Marcha, luz y distancia a las luciérnagas | [Coincide, corregido, limitación](research/fidelidad/cierre-duelos.md#r117) |
| R121 | Eco, cacerola del circo y activación de LS 210 | [Coincide, corregido, limitación](research/fidelidad/cierre-duelos.md#r121) |
| R149 | Cámaras anchas, regreso del poste y aviso acústico | [Comercio · Coincide, limitación](research/fidelidad/cierre-comercio.md#r149)<br>[Mar · Coincide, limitación](research/fidelidad/cierre-mar.md#r149) |
| R159 | Luces, banderines y selección en los accesos del astillero | [Corregido, limitación](research/fidelidad/cierre-comercio.md#r159) |
| R161 | Coordenadas de la cuerda, aire, paleta y flotación | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r161) |
| R163 | Agua, peces, algas y frases de los paseantes | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r163) |
| R171 | Objetos invisibles, máscaras incompletas, capas, trajes y cruce detrás de los piratas | [Coincide, corregido, limitación](research/fidelidad/cierre-taberna.md#r171) |
| R177 | Ciclos de color y paleta de los actores del pasillo y las cuevas | [Corregido, limitación](research/fidelidad/cierre-final.md#r177) |
| R179 | Reloj del laberinto durante la partida | [Coincide, limitación](research/fidelidad/cierre-final.md#r179) |

## Personajes y animaciones

| Ref. | Comprobación | Resultados y evidencia |
|---|---|---|
| R23 | Acercamiento y giros del mono, azar al cambiar de sala y sorteos simultáneos | [Isla · Coincide, corregido, limitación](research/fidelidad/cierre-isla.md#r23)<br>[Conjunto · Coincide, limitación](research/fidelidad/cierre-general.md#r23) |
| R41 | Lectura de la carta de Carla, salida y variante sin disco fijo | [Corregido, limitación](research/fidelidad/cierre-duelos.md#r41) |
| R67 | Escalada al salir del agua, color al límite del aire y variante sin disco fijo | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r67) |
| R75 | Giro de los anfitriones y reinicio de los gestos al acabar el diálogo | [Corregido, limitación](research/fidelidad/cierre-isla.md#r75) |
| R77 | Pose frente a los nueve ídolos y reacción del mono | [Corregido, limitación](research/fidelidad/cierre-isla.md#r77) |
| R89 | Persecución en casa de Meathook y control de la puerta antes de LS 207 | [Corregido, limitación](research/fidelidad/cierre-comercio.md#r89) |
| R91 | Retroceso en la puerta, Esc, clase, capas y frase de salida de Smirk | [Coincide, corregido, limitación](research/fidelidad/cierre-duelos.md#r91) |
| R93 | Desaparición del invitado en la calle de la boda | [Corregido, limitación](research/fidelidad/cierre-final.md#r93) |
| R119 | Parada en el camino de la carpa y marca 16 de la zona 7 | [Corregido](research/fidelidad/cierre-duelos.md#r119) |
| R127 | Visita de Herman al fuerte, desplazamientos y gestos | [Coincide, corregido, limitación](research/fidelidad/cierre-isla.md#r127) |
| R129 | Escalas, trayectorias, cámara y rótulos de los reintentos | [Final · Coincide, corregido, limitación](research/fidelidad/cierre-final.md#r129)<br>[Sonido · Corregido](research/fidelidad/cierre-sonidos.md#r129) |
| R131 | Invitado y novio al cruzar el altar | [Corregido, limitación](research/fidelidad/cierre-final.md#r131) |
| R137 | Dos despedidas de Otis, distancias y giros | [Coincide, corregido, limitación](research/fidelidad/cierre-pueblo.md#r137) |
| R139 | Arenque, rostro, gesto del duende y retirada del aviso | [Coincide, corregido, limitación](research/fidelidad/cierre-comercio.md#r139) |
| R141 | Salida del tendero por el fondo del bosque | [Corregido](research/fidelidad/cierre-comercio.md#r141) |
| R143 | Giros y cadencia del seguimiento en las doce salas | [Coincide, corregido, limitación](research/fidelidad/cierre-comercio.md#r143) |
| R145 | Lámpara y cadena, mesas, avisos, pausas, desvíos y relojes del cocinero | [Coincide, corregido, limitación](research/fidelidad/cierre-taberna.md#r145) |
| R153 | Sheriff, acercamiento y mirilla de Otis | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r153) |
| R155 | Capas, ladridos, comida y vuelta al reposo de los caniches | [Coincide, corregido, limitación](research/fidelidad/cierre-pueblo.md#r155) |
| R173 | Sacar y guardar la cabeza, búsqueda y cambios de traje | [Coincide, corregido, limitación](research/fidelidad/cierre-final.md#r173) |
| R183 | Puerta reforzada, visitas repetidas y poses de la choza elevada | [Corregido, limitación](research/fidelidad/cierre-isla.md#r183) |
| R189 | Encuentro del callejón y memoria del sheriff en la cárcel | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r189) |

## Sonido y música

| Ref. | Comprobación | Resultados y evidencia |
|---|---|---|
| R51 | Antorchas de la cárcel, vertido y duración del efecto 47 | [Mêlée · Coincide, corregido, limitación](research/fidelidad/cierre-pueblo.md#r51)<br>[Sonido · Coincide, limitación](research/fidelidad/cierre-sonidos.md#r51) |
| R53 | Tiendas, gesto y sonido de apertura y cierre de la puerta | [Coincide](research/fidelidad/cierre-pueblo.md#r53) |
| R71 | Mecha tras una interrupción y sincronización del disparo | [Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r71) |
| R73 | Música de apertura, textos, máscaras y ritmo del prólogo | [Coincide, corregido, limitación](research/fidelidad/cierre-sonidos.md#r73) |
| R105 | Pausas del barco fantasma, salida del camarote y ambientes simultáneos | [Final · Coincide, corregido, limitación](research/fidelidad/cierre-final.md#r105)<br>[Sonido · Coincide, corregido, limitación](research/fidelidad/cierre-sonidos.md#r105) |
| R133 | Bucle de créditos, mezcla y colas de las notas del epílogo | [Final · Coincide, corregido](research/fidelidad/cierre-final.md#r133)<br>[Sonido · Corregido, limitación](research/fidelidad/cierre-sonidos.md#r133) |
| R135 | Figuras de los fuegos y efectos 17 a 20 durante el diálogo | [Final · Coincide, corregido, limitación](research/fidelidad/cierre-final.md#r135)<br>[Sonido · Coincide, corregido](research/fidelidad/cierre-sonidos.md#r135) |
| R165 | Música de la promesa, entrada del muelle, objeto 439 y LS 200 | [Mirador · Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r165)<br>[Sonido · Corregido](research/fidelidad/cierre-sonidos.md#r165) |
| R187 | Iluminación y música de la iglesia durante la primera parte | [Coincide, corregido, limitación](research/fidelidad/cierre-pueblo.md#r187) |
| R198 | Partituras, efectos, prioridades, fase, mezcla, tarjetas y migración de recursos | [Sonido · Coincide, corregido, limitación](research/fidelidad/cierre-sonidos.md#r198)<br>[Conjunto · Coincide, corregido, limitación](research/fidelidad/cierre-general.md#r198) |
| R201 | Señal, silencio y recuperación del sonido en las plataformas disponibles | [Coincide, limitación](research/fidelidad/cierre-sonidos.md#r201) |

## Diálogos y tiempos

| Ref. | Comprobación | Resultados y evidencia |
|---|---|---|
| R31 | Disolución del muelle y demás transiciones | [Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r31) |
| R35 | Saludo de Carla, iluminación, pausas y regreso del primer plano | [Coincide, corregido](research/fidelidad/cierre-duelos.md#r35) |
| R45 | Nube, sueño, avistamiento y secuencias anidadas de SC 18 y SC 19 | [Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r45) |
| R47 | Verbos tras un cambio de sala y primer paso en el bosque | [Corregido, limitación](research/fidelidad/cierre-comercio.md#r47) |
| R49 | Llamada de esgrima e intento de cerrar la puerta al salir desde depuración | [Coincide, corregido](research/fidelidad/cierre-duelos.md#r49) |
| R55 | Salida del poblado, primeros planos y devolución del recoge-plátanos | [Corregido, limitación](research/fidelidad/cierre-isla.md#r55) |
| R63 | Transiciones del mapa, la receta y el retrato de Meathook | [Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r63) |
| R79 | Oreja, explanada, devolución del control y cierre LS 201 | [Corregido, limitación](research/fidelidad/cierre-isla.md#r79) |
| R81 | Cartelas, saltos de línea y paso del mapa al rótulo aéreo | [Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r81) |
| R83 | Bandera, composición del texto y transiciones de la travesía | [Coincide, corregido](research/fidelidad/cierre-mar.md#r83) |
| R85 | Insignia, anuncio, retratos, anulación y cambios de paleta | [Corregido, limitación](research/fidelidad/cierre-taberna.md#r85) |
| R87 | Esperas de esgrima, conversaciones de los viajeros y reloj del texto | [Duelos · Coincide, corregido, limitación](research/fidelidad/cierre-duelos.md#r87)<br>[Mirador · Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r87) |
| R107 | Retrato de la gobernadora, duración de las frases y reanudación de SC 116 | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r107) |
| R109 | Mirada del navegante, entrega del collar y devolución del control | [Corregido, limitación](research/fidelidad/cierre-final.md#r109) |
| R113 | Ausencias del tendero, saludo, mostrador y primeras órdenes | [Coincide, corregido, limitación](research/fidelidad/cierre-comercio.md#r113) |
| R147 | Consulta vudú e interrupciones antes y después de reaparecer la vidente | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r147) |
| R157 | Robos, intervenciones, animaciones y llamadas del despacho | [Corregido, limitación](research/fidelidad/cierre-pueblo.md#r157) |
| R195 | Intervenciones en la aldea y última frase antes de salir al norte | [Corregido](research/fidelidad/cierre-isla.md#r195) |
| R199 | Presentación, entrada del mirador, seguimiento y primera orden | [Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r199) |

## Interacciones y progresión

| Ref. | Comprobación | Resultados y evidencia |
|---|---|---|
| R27 | Dos finales, puertas móviles, vuelta, sorteos intercalados y conversaciones alternativas | [Coincide, corregido, limitación](research/fidelidad/cierre-final.md#r27) |
| R37 | Cadencia de la entrega genérica y activación ordinaria de SC 10 | [Corregido, limitación](research/fidelidad/cierre-comercio.md#r37) |
| R39 | Cacerola y doblones, cola de órdenes y reinicio de SC 13 | [Coincide, corregido, limitación](research/fidelidad/cierre-comercio.md#r39) |
| R65 | Tinta sobre otros objetos del inventario y sobre el escenario | [Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r65) |
| R69 | Fuego y pétalo desde la interfaz de la cocina | [Coincide, limitación](research/fidelidad/cierre-mar.md#r69) |
| R95 | Montón 927 y momento de la interrupción de LeChuck | [Coincide, limitación](research/fidelidad/cierre-final.md#r95) |
| R97 | Presa, distancia de encendido, efectos y golpe de la piedra | [Corregido, limitación](research/fidelidad/cierre-isla.md#r97) |
| R103 | Selección de los hermanos, inventario, disparo, caída y discusión | [Coincide, corregido, limitación](research/fidelidad/cierre-duelos.md#r103) |
| R123 | Folletos de Stan y combinaciones a bordo y en tierra | [Coincide, corregido, limitación](research/fidelidad/cierre-comercio.md#r123) |
| R125 | Enlace de cubierta a mar, título musical y llegada a la playa | [Corregido](research/fidelidad/cierre-mar.md#r125) |
| R151 | Cámara, puerta 477 y verbos especiales de Meathook | [Coincide, corregido, limitación](research/fidelidad/cierre-comercio.md#r151) |
| R167 | Cuadro, sol, poste, clases cambiantes y combinaciones de Usar | [Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r167) |
| R169 | Acceso a la bodega, marca 321, efectos y reenvío del vino | [Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r169) |
| R175 | Quince detalles del laberinto, alcance y gestos al examinarlos | [Corregido](research/fidelidad/cierre-final.md#r175) |
| R185 | Preguntas del poblado, retirada, cámara y pérdida del barco | [Corregido, limitación](research/fidelidad/cierre-isla.md#r185) |
| R191 | Regreso con Herman, acantilado y hundimiento | [Corregido, limitación](research/fidelidad/cierre-final.md#r191) |
| R193 | Lectura de la guía en partida, caída de la fruta, trayectoria y seguimiento del mono | [Final · Coincide, corregido](research/fidelidad/cierre-final.md#r193)<br>[Conjunto · Coincide, corregido](research/fidelidad/cierre-general.md#r193) |
| R197 | Funciones localizadas, temporización, eventos, sonido y estado persistente | [Sonido · Coincide](research/fidelidad/cierre-sonidos.md#r197)<br>[Conjunto · Coincide, corregido, limitación](research/fidelidad/cierre-general.md#r197) |
| R200 | Continuidad entre capítulos, puzles, variantes de inventario y ramas de la partida | [Final · Coincide, corregido, limitación](research/fidelidad/cierre-final.md#r200)<br>[Isla · Corregido, limitación](research/fidelidad/cierre-isla.md#r200)<br>[Mar · Coincide, corregido, limitación](research/fidelidad/cierre-mar.md#r200)<br>[Mirador · Coincide, corregido, limitación](research/fidelidad/cierre-mirador.md#r200)<br>[Mêlée · Coincide, corregido, limitación](research/fidelidad/cierre-pueblo.md#r200)<br>[Sonido · Corregido](research/fidelidad/cierre-sonidos.md#r200)<br>[Taberna · Corregido](research/fidelidad/cierre-taberna.md#r200)<br>[Conjunto · Corregido, limitación](research/fidelidad/cierre-general.md#r200) |
| R202 | Pruebas de principio a fin y alcance de la comparación | [Coincide, limitación](research/fidelidad/cierre-general.md#r202) |

## Otras entradas del plan histórico

| Ref. | Comprobación | Resultados y evidencia |
|---|---|---|
| R25 | Arranque del paquete comprimido en macOS y Linux | [Fuera del alcance](research/fidelidad/cierre-general.md#r25) |
| R111 | Condiciones y efectos del inventario de prueba de F7 | [Fuera del alcance](research/fidelidad/cierre-general.md#r111) |
| R181 | Editor de conversaciones y eventos de entrada, con los créditos del juego revisados aparte | [Final · Coincide](research/fidelidad/cierre-final.md#r181)<br>[Conjunto · Fuera del alcance](research/fidelidad/cierre-general.md#r181) |

## Alcance de 1.0.0

El objetivo de esta versión era publicar el juego estable y completo con motor y lógica propios y editables. La lista se limitó a ocho requisitos funcionales.

1. Rutas alternativas de puzles. Se verificaron los seis órdenes de reclutamiento con ambos finales.
2. Diálogos. Se recuperaron las preguntas de Otis y las ramas de financiación, visitas y ofertas de Stan.
3. Bloqueos de progreso y combinaciones de acciones. Se corrigió la carga al volver a Mêlée.
4. Guardado y restauración. Los recorridos comprueban cada guardado disponible. Con `--orden` se continúa desde la copia tras reunir la tripulación, obtener la cabeza y alcanzar el acantilado.
5. Generador aleatorio compartido. Los sorteos de partidas nuevas usan ScriptRandom. Cada escena conserva su estado. Se mantienen los algoritmos antiguos para leer partidas anteriores de la calle y las cuevas.
6. Inventario e interacciones. Se probaron ambos órdenes del pétalo y el caldero, la jarra con la manteca y el cajón ya abierto.
7. El flujo de publicación requiere superar las pruebas de Windows, macOS, Linux y WebAssembly.
8. Compilación limpia sin originales. Verificada en Windows con las fuentes de 0.62.204. El ejecutable coincidió byte a byte y se completaron ambos finales.

El editor, la fidelidad audiovisual exacta, los retoques de tiempos y la limpieza estética quedaron fuera de esa versión.
