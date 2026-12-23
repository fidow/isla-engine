# Registros de objeto sin instrucciones locales

En 0.55.0 hay 466 registros OC sin instrucciones, distribuidos en 56 salas. En cada uno, la longitud declarada corresponde a la cabecera completa, la tabla de verbos no contiene entradas y el nombre termina en el último byte. El identificador, nombre CP850, posición, tamaño, objeto padre, punto de aproximación, orientación y verbos coinciden con los JSON de game/rooms.

Se han comprobado el identificador, tipo y longitud de cada registro OI correspondiente. Los 444 que tienen datos gráficos disponen de un PNG verificable del tamaño declarado. Los otros 22 solo contienen la cabecera de ocho bytes. La [comparación independiente](planos-vga.md) añadió en 0.61.0 la comprobación de los índices de píxel. El [contraste de los planos](fidelidad/planos.md) y la [revisión de las imágenes sin vínculo](fidelidad/sueltos.md) separan los estados ejecutados de la verificación de los datos.

El informe enumera 197 objetos con referencias directas desde instrucciones de su misma sala de archivo. La búsqueda detecta operaciones como drawObject o setState con identificador literal. No resuelve expresiones calculadas ni llamadas desde otras salas. Ejemplo comprobado en el poblado, LS 212 alterna 964 y 965 y LS 205 limpia sus estados. La cobertura de estos dos guiones se registra por separado. El estado «datos verificados» acredita el [contraste del registro con los discos](bloques.md). La comprobación de cada uso sigue en el guion que lo invoca.

Ejecutar desde la raíz con Python y Pillow.

    python research/cobertura.py --check
    python research/lotes.py --check
    python research/objetos-sin-codigo.py --check

Para regenerar el informe tras editar una sala, omite --check en el último comando. El inventario informa de las propiedades que se apartan de la copia original sin modificar los archivos del juego.
