# La pluma del pollo fantasma

Las referencias corresponden a src/salas. El código ejecutable está en game/puzzles/pluma.hpp y game/cinematics/playa.hpp.

- LF_0077/RO/OC_0804, 0021. El paso baja a 73 por 761. LF_0073/RO/OC_0761 vuelve a cubierta por 804. OC_0760 enlaza con la sala 75 por 782 y LF_0075/RO/OC_0782 vuelve por 760.
- En 75, EN inicia los guiones 201 a 203. LS_0201 alterna las capas 785–790 y LS_0202 cambia el estado de los pollos. LS_0203 coloca al actor con traje 55 en (255,143). Se [midieron las pausas de los animales](fidelidad/sonidos.md#r105--barco-fantasma). El sonido 58 se pide al levantar un pollo en 778 o 779. Las herramientas suspenden LS 202.
- OC_0777 a OC_0779 remiten a LS_0204. La llamada de cada pollo tiene origen propio y el primer intento da 780 (00C5–00F8). OC_0780, 0035 permite recoger directamente la pluma. En 0039–0085 se distingue el pie 764 del resto del cuerpo 763.
- En 73, EN coloca el traje 50 en (96,60). LS_0201 modifica la disponibilidad de los pies y la botella al pasar por x=120. La réplica simplifica la espera al cambiar de lado. LS_0200 usa la variable 236. El primer intento reproduce el gesto 10 y el segundo reproduce el 11, activa 762 y termina con el gesto 13. OC_0762 permite recoger la jarra.
- La cola CARGO de ISLA 23 conserva la pluma, el contador de cosquillas y la jarra. Se rechazan estados de jarra sin dos cosquillas y avances sin pluma. Las partidas anteriores fuera de las nuevas salas pueden omitir esta cola.
- tests/debug.cpp recorre las cuatro formas de adquirir la pluma y restaura la partida tras cada interacción. tests/pluma.py verifica en el navegador la recogida, la carga entre cosquillas y la vuelta a cubierta.

Los textos de inspección de 781 y 784 cubren su estado cerrado. OC_0759 de la sala 72 autoriza abrir 784 y OC_0781 requiere 749 para abrir el cajón. Las dependencias se describen en [la llave fantasma](llave-fantasma.md).
