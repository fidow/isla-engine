# Cruces, servicio de mesas y conversaciones de la taberna

Se ejecutaron rutinas y fragmentos de guion de la copia local con posiciones y registros de partida preparados. Los tiempos se cuentan desde la orden indicada. Un ciclo del planificador con intervalo 6 dura tres pasos del motor a 30 Hz.

## R59 y R145. Sala 28 y entrada en la cocina

- **Cruce de personajes, corregido y probado.** LS 204 coloca al actor 3 en (440,132). Al completar las pruebas, LS 205 coloca al cocinero sentado en (428,125). Antes se pintaban como parte del fondo. La rutina B83E ordena por la altura de los pies y resuelve los empates por número de actor. En diez casos coinciden las listas, incluidos los dos empates. Con Y=110 Guybrush queda detrás y con Y=140 delante. [La comparación de imágenes](../objetos_dos.py) cubre seis vistas de 320 × 144 con la máscara de sala, 276.480 píxeles RGB iguales. Se fuerza la altura para ambos empates manteniendo el plano de su proyección. Los otros cuatro casos de orden incluyen simultáneamente al cocinero, a los jefes y a Guybrush.
- **Puerta 323, corregida y probada.** Las rutinas BD0C y B81C proyectan (595,125) sobre (593,127) con la zona 10 cerrada. Desde (550,120) se llega en seis ciclos. LS 218 habilita la zona 10, apunta a (660,120) y termina en (638,116) tras otros seis. [La prueba C++](../../tests/taberna.cpp) coteja los doce pasos de marcha con los de [la sonda](../taberna_dos.py). El cambio de sala retira el acceso temporal.
- **Mesas, corregidas y probadas.** Desde la salida hasta volver a la cocina coinciden 3.436 muestras de posición y orientación para los 29 destinos de LS 216. El cocinero se proyecta en la puerta antes de dirigirse a una mesa. Al volver se conserva la última zona usada incluso en bordes compartidos. En 725 llamadas a 70A0, 25 posiciones por objeto, la distancia es el máximo de los dos desplazamientos absolutos. En 261 se cumple la comparación estricta con cinco. La marcha continúa durante la conversación con los jefes. Al llegar, LS 216 espera la conclusión de LS 220 antes de regresar. Se mantiene una segunda ranura activa durante seis consultas para comprobar la espera.
- **Temporizadores simultáneos, corregidos y probados.** Se ejecutaron LS 211 y 212 en dos ranuras reales. Con 1.800 unidades de espera ordinaria vence primero LS 212 en el ciclo 102, quedan 1.188 unidades de la ordinaria. Si solo le quedan 60 vence primero LS 211 en el 11 y quedan 234 en la primera pausa de LS 212. El primer intento corto tarda 306 pasos, los reintentos 153. La cancelación de ambos consta en LS 216, 0017. [El guardado](../../game/partida.hpp) preserva ambos contadores, reinicio y trayectoria. Se comprueba también la restauración de los formatos anteriores con una sola espera corta o con la marcha anterior.
- **Avisos, corregidos y probados.** LS 214 tarda 18 pasos en comenzar el aviso y cede otro ciclo en 0041. En LS 215 las tres marcas medidas son 12, 27 y 33 pasos desde el alto. Se conservan las ramas por X=310 y X=520. [Pueblo](../../tests/pueblo.cpp) y [taberna en Chromium](../../tests/taberna.py) cubren el acceso, la espera, la interrupción y la recarga.

**Límite de R145.** Los 29 recorridos preparan una elección específica cada vez. Las mediciones no fijan la semilla al pulsar una puerta en una partida anterior ni el instante de un clic de hardware en mitad del cruce. Las comparaciones separan la salida ordinaria, las posiciones de desvío, las demoras y las dos ramas del aviso. No se grabó el aviso completo desde cada posición posible.

## R43 y R85. Salas 79, 81 y 82

[La inspección de los tres guiones](../retratos.py) comprueba las 21 esperas a LS 200, los tres bloques de entrada, las dos retiradas de 897, los recursos de los gestos y la salida hacia la sala 28. [La ejecución de las pausas](../taberna_dos.py) confirma tres ciclos de entrada, tres para el parpadeo de Mancomb y cuatro para Esteban y el vendedor. Al retirar primero 849 se añade un ciclo.

[El segundo ensayo](../ordenes_dos.py) despacha las instrucciones de salto de los 14 bloques de anulación y comprueba el destino de cada una. En los nueve bucles de menú se inyecta la elección tras 20 ciclos. Con registros iniciales A943DE35 y 37A9ED27, resultan F048F7F2 y 4CA96459. La corrección del motor reproduce ese consumo durante la espera de respuesta. En SC 90 se contrastan por separado la oferta normal, Esc antes de la activación del rótulo y Esc con LS 202 ya activo. El [rótulo](../publicidad.md) aparece en el paso 24 de la segunda frase, alterna cada 18 y conserva su fase si ya estaba activo.

En Isla Engine, [la prueba nativa](../../tests/taberna.cpp) explora 402 estados de menú y 67 opciones distintas. Comprueba los cortes de frase, los clics repetidos durante la espera, el segundo ofrecimiento, el regreso a las opciones, los gestos y la retirada de 897. [Retratos](../../tests/retratos.py) y [publicidad](../../tests/publicidad.py) comprueban las regiones dibujadas, el texto y Esc en Chromium. La comprobación de los cambios de sala incluye la [disolución del fondo](mirador.md).

**Límites de R43 y R85.** Los saltos se ejecutan desde la orden a la que se transfiere el control al anular. La sonda no genera una interrupción de teclado durante cada carácter de cada frase. De la sala 81 se encontró la retirada de 897 en LS 202, el estado inicial cero y una LS 201 que termina de inmediato. De la sala 82 no se encontró una llamada que inicie LS 201. Sus dos imágenes tienen los mismos 1.152 índices cero. Se puede inspeccionar cada caso en F8. Una referencia indirecta sin traza de activación sigue sin confirmar. Se verifican las instrucciones de color de EN y sus recursos. La salida física del monitor en cada modo de vídeo y la coincidencia del instante exacto de Esc durante la lectura no están medidas.

## Cómo repetirlo

Se necesitan los discos y el ejecutable de la copia local para las sondas. Los ejecutables de prueba y la versión de navegador se construyen solo con los recursos de Isla Engine. Las pruebas web usan el servidor local en el puerto 8138.

```powershell
python research/comensales.py
python research/cortina.py
python research/retratos.py
python research/ordenes_dos.py
python research/taberna_dos.py build/isla-windows-x64/Release/prueba_taberna.exe
python research/objetos_dos.py build/isla-windows-x64/Release/prueba_escenas.exe
python tests/taberna.py
python tests/retratos.py
python tests/publicidad.py
```
