# El claro del circo · sala 52

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#claro-y-bosque).

`python research/claro.py` coteja los bloques de LF 52 en DISK05.LEC, las zonas BX y las posiciones de los objetos de `game/rooms/0052.json`. También comprueba el reloj de SC 1 en LF 10. Los desplazamientos de guion corresponden a los listados de `src/salas/DISK_0005/LE/LF_0052/RO`.

## Banderines

EN 0000–004D condiciona seis cambios de color al modo de vídeo 4. En 004E asigna la marca 16 a la zona 7. Desde 0052 arranca LS 202, 201 y 203, y en 005B y 0061 dos instancias de LS 200 con argumentos 624 y 627. Los objetos son de 24 × 16 píxeles. En (72, 0) se repite 624, 625, 626, 625. En (136, 16) se repite 627, 628, 629, 628. Las dos instancias arrancan en la primera imagen cada vez que se entra.

LS 200 dibuja en 001B y 003D. Tras cada dibujo cede una vez en 0022 o 0044. Luego sortea un entero de 0 a 2 en 0023 o 0045 y espera ese múltiplo de `VAR_TIMER_NEXT` en 0030 o 0052. El segundo dibujo recupera el cuadro intermedio al volver del tercero.

SC 1 fija el intervalo en 6 en 0760. Si cada ciclo consume seis unidades a 60 Hz, equivale a tres pasos a 30 Hz. Para interpretar el retardo se ha contrastado la referencia local de ScummVM, funciones `o5_delayVariable` y `decreaseScriptDelay` de `motor/engines/scumm/script_v5.cpp` y `script.cpp`. La espera cede incluso para cero y se reanuda al bajar de cero. En ese modelo, tras los tres pasos iniciales quedan 3, 6 o 9 pasos hasta el cambio de imagen. El cuadro dura por tanto 6, 9 o 12 pasos. El planificador de la copia local ha reproducido esos tres intervalos en 180 ciclos. El generador local compartido por ambos banderines conserva el orden de los sorteos simultáneos, primero 624 y después 627. Coinciden las 120 extracciones con los registros iniciales fijados. No se ha sincronizado el estado de otros guiones de una partida previa.

## Recorrido y salida

- LS 201 espera a que X supere 228 para mover la cámara al centro 366. Cuando X baja de 228 vuelve a 160 y quita la clase 6 del objeto 867. En 228 conserva el objetivo anterior. El fondo mide 496 píxeles y la vista de 320 recorta el desplazamiento a 176.
- LS 202 comprueba la zona 6. Si al detectarla X supera 200, en 0018–001C detiene al actor y cancela la frase de acción. En ambos casos espera a que el actor deje la zona antes de repetir la comprobación.
- LS 203 usa velocidad (8, 2) en las zonas hasta la 7 y (16, 8) a partir de la 8. EX 0000 restablece (8, 2). El código propio aplica esos límites cada tres pasos y ajusta cada desplazamiento con la escala. La marca 16 de la zona 7 cambia la orientación durante el tramo vertical.
- OC 621, con aproximación (82, 80), entra en la sala 51 al caminar si el bit 103 está apagado (002A). Si está encendido responde «Esos locos hermanos Spaguetti siguen allí dentro.» (0034). Mirar da «Creo que está pasando algo allí dentro.» (0069). Ambas cadenas contienen `all\xA1`.
- OC 623 tiene aproximación (515, 136), fuera del fondo. La acción de caminar en 001E lleva a la sala 85 por el objeto 867 con destino (−1, −1).
