# Catalejo del fuerte y vistas desde las alturas

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#grieta-presa-y-óptica).

Las referencias de [cobertura](cobertura.csv) remiten a los listados de la edición VGA española. Los desplazamientos de guion se expresan en hexadecimal. Los nombres, las descripciones y las doce entradas de las vistas están en [playa.json](../game/dialogues/playa.json).

## Sala 80 · OC 843

En [0080.json](../game/rooms/0080.json), la zona de clic mide 32 × 8 píxeles desde (224,120). El punto de llegada es (223,126). La entrada 843 del directorio `0O` de `000.LFL` contiene la máscara inicial `0x008060`, con las clases 6, 7 y 16 activas. La lectura sigue el mismo criterio de numeración que [distancia.py](distancia.py).

| Acción | Evidencia | Resultado |
| --- | --- | --- |
| Secundaria | 002C | Selecciona Mirar, verbo 9. |
| Coger | 0032 | El objeto pasa al inventario. La imagen 843 cubre la zona que ocupaba en el fondo. |
| Abrir | 0036–0076 | La prueba 134 exige la clase 6. Cambia el nombre a lente, quita la clase 6 y añade la 2. Si ya era lente, deriva a SC 3. |
| Usar | 0077–00B5 | Con un guion de sala en la variable 242, le pasa el segundo objeto. Fuera de esas salas el catalejo muestra `opticUse` y la lente delega en SC 3. |
| Mirar | 00B6–0159 | El catalejo intacto usa la vista de sala o muestra el aviso de dos páginas. La lente tiene una descripción propia. |

[Atlas](../game/rooms/archipielago.hpp) distingue el catalejo en el suelo, el catalejo recogido, la lente en el suelo y la lente recogida. Abrir cambia el nombre y la forma sin cambiar el propietario. Usar puede recogerlo antes de la acción por la clase 7, según SC 2 en 020D–023D.

## Salas 11 y 16 · SC 154

La entrada de la cumbre en 001F y la de la terraza en 0079 asignan 154 a la variable 242. Sus guiones de salida la borran. SC 154 comprueba la clase 6 y conduce al personaje al objeto 123 en la cumbre o al 248 en la terraza. La vista se representa mediante el actor y sus frases sobre la misma sala.

La variable 241 empieza en 2 según SC 1 en 07D8. Las filas siguen el orden de las ramas 009E–037E. El bit 436 cambia las tres primeras descripciones si el barco se ha hundido.

| Vista | Claves habituales | Con el bit 436 activo |
| --- | --- | --- |
| 1 | `scopeOcean`, `scopeShipRight` | `scopeOcean`, `scopeDebrisRight` |
| 2 | `scopeShip` | `scopeDebris` |
| 3 | `scopeShipLeft`, `scopeTreeRight` | `scopeDebrisLeft`, `scopeTreeRight` |
| 4 | `scopeTree` | Igual |
| 5 | `scopeJungleTree` | Igual |
| 6 | `scopeJungle` | Igual |
| 7 | `scopeLookout` | Igual |

[Telescope](../game/cinematics/catalejo.hpp) usa el [traje 100](../assets/animations/0100.json) y su [atlas de imágenes](../assets/sprites/0100.png). Las acciones 6 y 7 levantan y bajan el catalejo. En la terraza, las vistas 3 a 5 añaden las acciones 8 y 9. En la cumbre el listado pide las acciones 10 y 11, ausentes de los datos extraídos. El motor mantiene el último cuadro de la acción 6 durante esas esperas.

## Giro en la terraza

En la sala 16, Empujar y Tirar llaman a LS 200 con argumentos opuestos. OC 248 usa +1 en 0035 y −1 en 003C. OC 249 usa −1 en 00A0 y +1 en 00A7. Los bloques 0043 y 00AE consultan los bits 514 y 515 para repetir el sentido con el verbo predeterminado. LS 200 actualiza los bits antes de comprobar los topes. Si la nueva posición queda fuera de 1 a 7 conserva el ángulo y muestra el aviso de 004D.

El motor guarda el ángulo y el último sentido en el campo opcional `ART`. La secuencia de [TerraceArt](../game/rooms/archipielago.hpp) inicia la acción 10 del protagonista, espera seis pasos, actualiza el traje 58 y espera tres pasos para volver al reposo. Se midieron las tres cesiones de LS 200 en el planificador original.

La [prueba de Chromium](../tests/terraza.py) compara el dibujo con el atlas de sprites, excluyendo el centro que puede tapar el protagonista y la zona del texto. [La prueba nativa](../tests/debug.cpp) recorre las siete vistas y verifica las páginas y el guardado.

## Límites

La partida arranca con la vista 2. La terraza y la cumbre leen el bit 436 a través de `home.withHerman`, que se guarda como `HERMAN`. La prueba nativa contrasta las siete posiciones de la terraza en ambos estados y recupera la vista central en las dos salas tras cargar. Se puede activar el estado desde F8. El [hundimiento](fidelidad/finales.md) se activa con el lanzamiento en el ángulo 2. La sala 15 asigna 200 a la variable 242 en 00B5 y la borra al salir en 0008. Su guion local LS 200 para la lente se explica en [óptica](optica.md).
