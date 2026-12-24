# Música del bar en HD

Activa **HD ×4** en el navegador o **F5** en la aplicación. Pulsa **F8 → 3** para entrar al bar. Alterna HD durante una frase para comparar los dos timbres. El cambio dura 50 ms y mantiene la posición de reproducción. La música se interrumpe cuando lo indica la escena, igual que en clásico.

La [pista estéreo](../assets/hd/taberna.wav) es una interpretación con muestras del [MIDI Roland 151](../assets/music/roland/0151.mid) de la copia local. El modo clásico sigue usando [AD 101](../assets/music/0101.json). El motor necesita únicamente el paquete `isla.hd` para activar la banda. Las herramientas de audio y los bancos de instrumentos se usan fuera del juego.

## Instrumentos y duración

[La preparación](../tools/taberna.py) lee una sola partitura y distribuye sus mensajes entre los siguientes instrumentos. Los canales se numeran desde cero. El violín utiliza arco corto hasta 53 pulsos MIDI y sostenido en las demás notas.

| Canal | Instrumento | Notas |
| --- | --- | ---: |
| 1 | Violín solista | 61 |
| 2 | Contrabajo pulsado | 63 |
| 3 | Guitarra acústica de cuerdas de acero | 205 |
| 4 | Acordeón | 51 |
| 9 | Percusión | 181 |

El script vuelve a leer las pistas separadas y compara todos los inicios y finales, alturas, canales y velocidades con el archivo de entrada. Ajusta el tempo global de los 5.387 pulsos MIDI al período medio del reloj clásico. Una vuelta pasa de 22,759 a 22,235 segundos, equivalentes a 980.572 pares de muestras a 44.100 Hz. Las pequeñas diferencias de articulación entre las dos interpretaciones se conservan.

La mezcla sitúa la guitarra a la izquierda, el acordeón a la derecha y el contrabajo en el centro. La cola de la última nota y las reflexiones de la sala cruzan el empalme. El nivel objetivo es −19,4 LUFS integrados, medido también en la salida clásica duplicada en estéreo. La pausa inicial y el fundido entre modos se aplican [durante la reproducción](../engine/audio/room_mix.hpp).

## Volver a preparar el WAV

El WAV ya está incluido para compilar y jugar. Para cambiar el timbre, el reparto o los niveles, edita `SAMPLES`, `PROGRAMS` o `mix` en [tools/taberna.py](../tools/taberna.py). Para reproducir la mezcla se usaron las siguientes herramientas locales.

- [sfizz 1.2.3](https://github.com/sfztools/sfizz/releases/tag/1.2.3) con [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) de Versilian Studios, CC0. Se utilizaron las carpetas `Strings/Solo Violin/Arco Vib`, `Strings/Solo Violin/spic` y `Strings/Solo Contrabass/Pizz` de [esta revisión](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e).
- [FluidSynth 2.6.4](https://www.fluidsynth.org/download/) con [GeneralUser GS 2.0.3](https://www.schristiancollins.com/generaluser.php) de S. Christian Collins para guitarra, acordeón y percusión.
- Python 3.12 y las dependencias del ejemplo. Los instrumentos individuales y los ejecutables externos quedan fuera del repositorio.

Con los dos programas de audio en el PATH, ejecuta desde la raíz en un entorno de Python preparado para este trabajo.

```sh
python -m pip install mido==1.3.3 numpy==1.26.4 scipy==1.15.2 pedalboard==0.9.26 pyloudnorm==0.2.0
python tools/taberna.py --vsco "/ruta/VSCO-2-CE" --soundfont "/ruta/GeneralUser-GS.sf2" --output prueba.wav
```

Puedes indicar los ejecutables mediante `--sfizz` y `--fluidsynth`. Si omites `--output` se actualiza `assets/hd/taberna.wav`. Recompila con `-DISLA_HD=ON` para renovar el paquete. El WAV es PCM estéreo de 16 bits. [El empaquetador](../tools/detalle.py) comprime los dos canales sin pérdida.

## Pruebas

- `ctest --test-dir <build> -C Release -R "audio_bar_hd|paquete_hd|^detalle$" --output-on-failure` comprueba dos vueltas, cambios de modo, entrada a mitad de pista, otras escenas y la igualdad de los bytes del WAV y de los 23 PNG tras descomprimir.
- `python tests/audio_bar_hd.py http://127.0.0.1:8138/` compara una captura estéreo de Chromium con el WAV. También comprueba el sonido clásico, el silencio, la pausa, la reanudación y la salida al mirador. Usa la dirección del servidor que tenga la compilación HD.
