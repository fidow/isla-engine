# Los dos robos de la mansión

[Resultados de los dos robos, cámaras y voces](cierre-pueblo.md#r157).

R157 y el jarrón de R200. Los tiempos se indican en ciclos del planificador original con intervalo 6. Un ciclo corresponde a tres pasos de Isla Engine a 30 Hz. Las direcciones de guion se expresan en hexadecimal.

## Qué se corrigió y cómo se comparó

- **Pared del vestíbulo.** Faltaba la imagen 996 en (248,32). [La prueba de composición](../objetos_dos.py) usa las rutinas VGA de la copia local para componer los fragmentos de 996, 885 y los actores 8 y 9. El traje 122 tapa por completo la imagen inicial. LS 203 activa el efecto 34 en el ciclo 13 y modifica la pared en el 18. Coinciden los 185.472 píxeles RGB de 32 recortes.
- **Movimientos.** En [diez tramos](../despacho_dos.py) de LS 203–206, 213 y 216, la trayectoria libre y la proyectada sobre el suelo requieren órdenes distintas. Coinciden 103 posiciones con orientación y el número de ciclos de cada tramo. En dos llegadas, la orden siguiente reposiciona o gira al actor en ese mismo ciclo. La prueba excluye esas dos poses intermedias. Se desactiva la zona 15 tras abrirse la pared.
- **Cámaras, órdenes y ruidos.** El planificador de la copia ejecuta 489 casos de LS 207, 208, 218, 219 y 220. Son 96 pares de registros iniciales por cada una de cinco variantes y nueve barridos. Coinciden los plazos, los registros tras los sorteos, las posiciones y los bordes de la cámara [indicados en la nota](../despacho.md). Se cubren los nueve ruidos, incluido el sorteo cuyo valor se descarta antes del efecto 34. En las órdenes de dos y tres partes se recuperó la pausa de cada palabra, la preposición y el cambio final de color.
- **Ventana.** En LS 215 el actor 12 desaparece en el ciclo 6, el actor 8 cambia de pose en el 29 y sale en el 35. El motor lo hacía en los pasos 6, 44 y 50. Ahora se observa en los pasos 18, 87 y 105. Saltar la búsqueda conduce a la misma rotura que verla completa. Un segundo Esc para abreviar la rotura sigue siendo una comodidad de Isla Engine.
- **Pausas.** Las esperas de 60, 120 y 180 unidades en LS 210 y 211 duran 11, 21 y 31 ciclos. Los dos tramos de LS 214 duran dos ciclos cada uno. LS 213, de 0081 a 008E, ocupa 13 ciclos.

## Cobertura de las llamadas y los objetos

[El cotejo de guiones](../despacho.py) conserva los parámetros de LS 200–202, las órdenes, textos e inventario del primer robo y los guiones auxiliares. Se adoptó la rama de máquina 2 para el primer plano. Los cinco actores se colocan por la fórmula de [LS 200](../despacho.md#desplazamiento-con-la-cámara). [El segundo cotejo](../idolo.py) comprueba LS 211–212 y la ventana, las cinco explicaciones y las tres rondas de SC 116. Para la salida del vestíbulo y la escena submarina véanse las [pruebas del pueblo](pueblo.md).

[Escenas](../../tests/escenas.cpp) ejecuta en C++ los tres estados de LS 206 y 210. Si el jarrón está en el vestíbulo se pierde, si está en el inventario vuelve a la sala y si se destruyó en la cocina se omite la visita. Esc no deshace un cambio de propietario ya realizado. Se prueban las dos búsquedas y el regreso al vestíbulo. [El ensayo de audio web](../../tests/audio_despacho.py) comprueba la salida audible de ambos robos, el efecto de la ventana y el silencio tras Esc. LS 209 detiene 27, 11 y 26. El salto manual detiene además los otros efectos de la búsqueda.

## Reproducción y límites

Desde la raíz, tras compilar las pruebas nativas en Windows y empaquetar la web, con la copia local para las cuatro primeras órdenes.

```powershell
python research/despacho.py --check
python research/idolo.py --check
python research/despacho_dos.py build/isla-windows-x64/Release/prueba_escenas.exe
python research/objetos_dos.py build/isla-windows-x64/Release/prueba_escenas.exe
python tests/audio_despacho.py
```

La sonda de LS 208 responde que el efecto ya terminó en la primera consulta de los sonidos sin parada explícita. Esto aísla los intervalos de guion. La duración del sonido se mide [por separado](sonidos.md). El historial de sorteos previo, la lectura de cada frase, el instante de una pulsación y la mezcla en altavoces reales pueden variar. Los recortes prueban la reconstrucción de capas en estados preparados. No hay una grabación continua sincronizada de ambos robos con todos los guiones concurrentes.
