# Cruces, servicio de mesas y conversaciones de la taberna

[Cacerola y puerta de la cocina](cierre-taberna.md#r59) · [giro de la lámpara, mesas simultáneas y guardado](cierre-taberna.md#r145) · [cruces de los actores](cierre-taberna.md#r171).

Se ejecutaron rutinas y fragmentos de guion de la copia local con posiciones y registros de partida preparados. Los tiempos se cuentan desde la orden indicada. Un ciclo del planificador con intervalo 6 dura tres pasos del motor a 30 Hz.

## R59 y R145. Sala 28 y entrada en la cocina

- **Cruce de personajes, corregido y probado.** LS 204 coloca al actor 3 en (440,132). Al completar las pruebas, LS 205 coloca al cocinero sentado en (428,125). Antes se pintaban como parte del fondo. La rutina B83E ordena por la altura de los pies y resuelve los empates por número de actor. En diez casos coinciden las listas, incluidos los dos empates. Con Y=110 Guybrush queda detrás y con Y=140 delante. [La comparación de imágenes](../objetos_dos.py) cubre seis vistas de 320 × 144 con la máscara de sala, 276.480 píxeles RGB iguales. Se fuerza la altura para ambos empates manteniendo el plano de su proyección. Los otros cuatro casos de orden incluyen simultáneamente al cocinero, a los jefes y a Guybrush.
- **Puerta 323, corregida y probada.** Las rutinas BD0C y B81C proyectan (595,125) sobre (593,127) con la zona 10 cerrada. Desde (550,120) se llega en seis ciclos. LS 218 habilita la zona 10, apunta a (660,120) y termina en (638,116) tras otros seis. [La prueba C++](../../tests/taberna.cpp) coteja los doce pasos de marcha con los de [la sonda](../taberna_dos.py). El cambio de sala retira el acceso temporal.
- **Mesas, corregidas y probadas.** Desde la salida hasta volver a la cocina coinciden 3.436 muestras de posición y orientación para los 29 destinos de LS 216. El cocinero se proyecta en la puerta antes de dirigirse a una mesa. Al volver se conserva la última zona usada incluso en bordes compartidos. En 725 llamadas a 70A0, 25 posiciones por objeto, la distancia es el máximo de los dos desplazamientos absolutos. En 261 se cumple la comparación estricta con cinco. La marcha continúa durante la conversación con los jefes. Al llegar, LS 216 espera la conclusión de LS 220 antes de regresar. Se mantiene una segunda ranura activa durante seis consultas para comprobar la espera.
- **Temporizadores simultáneos, corregidos y probados.** Se ejecutaron LS 211 y 212 en dos ranuras reales. Con 1.800 unidades de espera ordinaria vence primero LS 212 en el ciclo 102, quedan 1.188 unidades de la ordinaria. Si solo le quedan 60 vence primero LS 211 en el 11 y quedan 234 en la primera pausa de LS 212. El primer intento corto tarda 306 pasos, los reintentos 153. La cancelación de ambos consta en LS 216, 0017. [El guardado](../../game/partida.hpp) preserva ambos contadores, reinicio y trayectoria. Se comprueba también la restauración de los formatos anteriores con una sola espera corta o con la marcha anterior.
- **Avisos, corregidos y probados.** LS 214 tarda 18 pasos en comenzar el aviso y cede otro ciclo en 0041. En LS 215 las tres marcas medidas son 12, 27 y 33 pasos desde el alto. Se conservan las ramas por X=310 y X=520. [Pueblo](../../tests/pueblo.cpp) y [taberna en Chromium](../../tests/taberna.py) cubren el acceso, la espera, la interrupción y la recarga.

**Límite de R145.** Los 29 recorridos preparan una elección específica cada vez. Las mediciones no fijan la semilla al pulsar una puerta en una partida anterior ni el instante de un clic de hardware en mitad del cruce. Las comparaciones separan la salida ordinaria, las posiciones de desvío, las demoras y las dos ramas del aviso. No se grabó el aviso completo desde cada posición posible.

**Conversación del cocinero sentado, corregida y probada.** [Las diez rutas y los tres ritmos de lectura](../cocinero.md#correspondencia-en-el-motor) cubren SC 59, SC 14, los cambios de marcas y la clase 13. [La comparación](../reloj_cocinero.py) separa las lecturas sin intervención de los saltos de diálogo probados en C++.

## R43 y R85. Salas 79, 81 y 82

[La inspección de los tres guiones](../retratos.py) comprueba las 21 esperas a LS 200, los tres bloques de entrada, las dos retiradas de 897, los recursos de los gestos y la salida hacia la sala 28. [La ejecución de las pausas](../taberna_dos.py) confirma tres ciclos de entrada, tres para el parpadeo de Mancomb y cuatro para Esteban y el vendedor. Al retirar primero 849 se añade un ciclo.

[El segundo ensayo](../ordenes_dos.py) despacha las instrucciones de salto de los 14 bloques de anulación y comprueba el destino de cada una. En los nueve bucles de menú con sorteo se inyecta la elección tras 20 ciclos. Con registros iniciales A943DE35 y 37A9ED27, resultan F048F7F2 y 4CA96459. La espera del nombre de Mancomb (07E3) es un décimo bucle sin sorteo. En SC 90 se contrastan por separado la oferta normal, Esc antes de la activación del rótulo y Esc con LS 202 ya activo. El [rótulo](../publicidad.md) aparece en el paso 24 de la segunda frase, alterna cada 18 y conserva su fase si ya estaba activo.

En Isla Engine, [la prueba nativa](../../tests/taberna.cpp) explora 402 estados de menú y 67 opciones distintas. Comprueba los cortes de frase, los clics repetidos durante la espera, el segundo ofrecimiento, el regreso a las opciones, los gestos y la retirada de 897. [Retratos](../../tests/retratos.py) y [publicidad](../../tests/publicidad.py) comprueban las regiones dibujadas, el texto y Esc en Chromium. La comprobación de los cambios de sala incluye la [disolución del fondo](mirador.md).

**Comparación directa de R43 y R85.** [El planificador y el dibujante VGA](../activaciones_retratos.py) ejecutan los tres retratos desde 000B y resuelven las llamadas anidadas a SC 17, SC 32 y los guiones locales. Las opciones se entregan a SC 14, instalado por cada conversación. En 15 rutas de Esteban, 897 permanece a cero. LS 201 termina de inmediato y solo LS 202 escribe en 897 para apagarlo. En 71 rutas del vendedor no se ejecuta LS 201 ni se alteran 854 o 857. Al forzar esos estados se detectan las retiradas de 897 y la alternancia 857/854 cada dos ciclos. F8 permite inspeccionarlos en Isla Engine.

**Corregido y probado.** Las cinco composiciones de 320 × 144 de [los retratos](../retratos.md) muestran que la capa de ojos 841 persiste en el menú de Mancomb y al retirarse 837. Se recuperaron los 82 píxeles que el motor perdía. Las otras dos salas coinciden con sus fondos al volver al reposo. También se retiró el sorteo al esperar en 07E3 y se limitó la réplica 123 del vendedor al primer menú tras la oferta, incluso si se responde 120 o 121.

**Límites de R43 y R85.** El ensayo de las 14 anulaciones parte de la instrucción de salto. La ejecución de SC 89 y SC 90 añade cinco puntos concretos de Esc por la rutina 11AA. Las señales de duración de los mensajes y la entrada del verbo se preparan en memoria. No se simulan otros guiones del mundo en paralelo, el teclado físico durante cada carácter ni el monitor. Por eso la ausencia de activación indirecta de 897 y de LS 201 del vendedor se limita a las rutas ejecutadas.

## Cómo repetirlo

Se necesitan los discos y el ejecutable de la copia local para las sondas. Los ejecutables de prueba y la versión de navegador se construyen solo con los recursos de Isla Engine. Las pruebas web usan el servidor local en el puerto 8138.

```powershell
python research/comensales.py
python research/cortina.py
python research/retratos.py
python research/activaciones_retratos.py
python research/ordenes_dos.py
python research/taberna_dos.py build/isla-windows-x64/Release/prueba_taberna.exe
python research/objetos_dos.py build/isla-windows-x64/Release/prueba_escenas.exe
python tests/taberna.py
python tests/retratos.py
python tests/publicidad.py
```

## Voces de la taberna y coros de los jefes

**Comparación directa.** Ejecutar `python -B research/voces_taberna.py build/isla-windows-x64/Release/prueba_taberna.exe` con las dependencias indicadas arriba. [La sonda](../voces_taberna.py) despacha en 64FE las órdenes de los bloques originales, incluida la selección de la fuente 2 en SC 17. Para hablar con Guybrush copia cada rótulo de la opción a una ranura activa y ejecuta SC 14, 00F7, que lee el verbo. Al continuar una frase, A2CC conserva el índice del siguiente carácter. Se comprueba la máscara de texto de la copia local. La [traza del motor](../../tests/voces_taberna.hpp) se obtiene con `--voces` a partir de las conversaciones jugables y las dos entregas de pescado. **Coinciden 185 mensajes y 229.810 píxeles** de texto y contorno, incluidos los índices de color, los saltos y los pasos del contador de lectura. Se cuenta una vez cada combinación de bloque, hablante, desplazamiento de cámara y texto.

| Bloque | Muestras | Píxeles | Resultado |
|---|---:|---:|---|
| SC 88, Mancomb | 66 | 90.110 | 43 páginas de Mancomb en (80,8) y 23 de Guybrush en (240,8). |
| SC 89, Esteban | 51 | 73.873 | 34 páginas de Esteban en (240,8) y 17 de Guybrush en (80,8). |
| SC 90, vendedor | 19 | 33.790 | 14 páginas del vendedor en (184,34) y cinco de Guybrush en (80,8). Incluye la oferta adicional al interrumpir. |
| LS 222, perro | 43 | 24.611 | 35 páginas del perro y ocho de Guybrush. La primera visita coloca la voz en (210,60) tras el barrido. Las visitas posteriores usan (280,60). |
| LS 220, coros | 3 | 4.554 | Cada coro conserva tres impresiones sucesivas con tintas 9, 14 y 13. |
| OC 350, darle pescado al perro | 2 | 1.620 | Ladrido en (280,60) y respuesta del protagonista en (240,55) con los pies en (285,135). |
| OC 332, ofrecer pescado a los jefes | 1 | 1.252 | El actor 3 responde desde (440,132), que da (120,52) en pantalla con el borde de cámara en 320. |

**Corregido y cubierto.** Las dos entregas empleaban las posiciones fijas de las conversaciones normales. OC 350 y OC 332 omiten la preparación de LS 222 y LS 220. La sonda también detectó que en LS 222, 0091, el motor pintaba 27 píxeles de la exclamación final de «¡A-oooooooo!» entre las columnas 317 y 319. ADDF–ADFE avanza sin dibujar el glifo si su extremo supera el límite. Tras la corrección coinciden los 501 píxeles de esta frase.

Para los coros, [el planificador](../reloj_barco.py) mide por separado las cesiones y saltos. En 05F8, 061A y 0641 se componen las tres líneas del anuncio de las pruebas. Se borran en el paso 27 y la frase siguiente empieza en el 63. El brindis de 0892 y la risa de 0FAD empiezan en los pasos 0, 12 y 24 y se borran en 9, 21 y 33. Ambos bucles terminan en 36. La prueba nativa coteja las repeticiones y los intervalos vacíos.

**Límites de la comparación.** La página «Perdón.» de SC 88, 0603, da 42 pasos en la copia original. La condición de 05FC requiere el verbo 123. Las siete asignaciones de 012D–036C solo ofrecen los verbos 120, 121, 122 y 124. Se documenta y se excluye del recuento por carecer de una elección jugable en ese menú. El resto de la medición compara la impresión sobre un fondo de prueba. El tiempo que una persona pasa eligiendo, el puntero y las transiciones de fondo se observan por separado en las pruebas funcionales de Chromium.
