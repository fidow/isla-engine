#pragma once
#include "game/debug_inspector.hpp"

namespace lookout::debug {
inline void inspectIsland(const Coast& g,Inspector& out){
    const auto& beach=g.landing;
    const auto& atlas=beach.atlas;
    out.page(U"Isla Mono");
    out.add(U"Plátanos en la bolsa",beach.fruit());
    out.add(U"Plátanos entregados",beach.visit.fed);
    out.add(U"El mono te sigue",beach.visit.following);
    out.add(U"Giro de la estatua",atlas.art.angle);
    out.add(U"Pólvora en la presa",atlas.water.primed);
    out.add(U"Río con agua",atlas.water.flowing);
    out.add(U"Remos en la bolsa",beach.gap.oars);
    out.add(U"Remos en la barca",beach.gap.equipped);
    out.add(U"Remando",beach.gap.rowing);

    const auto& tribe=atlas.tribe;
    out.page(U"Aldea y santuario");
    out.add(U"Encuentros en la aldea",tribe.encounters);
    out.add(U"Agujero descubierto",tribe.hole);
    out.add(U"Fuga de la choza",tribe.escaped);
    out.add(U"Paso del mono abierto",atlas.gate.latched);
    out.add(U"Miniídolo en la bolsa",tribe.idol);
    out.add(U"Ofrenda aceptada",tribe.accepted);
    out.add(U"Recoge-plátanos",tribe.picker);
    out.add(U"Llave de la cabeza",tribe.key);
    out.add(U"Boca abierta",atlas.gate.opened);

    const auto& caves=atlas.caves;
    const auto& nav=atlas.navigatorTalk;
    out.page(U"Catacumbas");
    out.add(U"Cabeza de navegante",tribe.guide);
    out.add(U"Guía en uso",caves.equipped);
    out.add(U"Tramos superados",caves.progress);
    out.add(U"Pieza oeste",caves.left);
    out.add(U"Pieza este",caves.right);
    out.add(U"Entrada",caves.entry);
    out.add(U"Destino del guía",caves.target);
    out.add(U"Permiso para el collar",nav.allowed());
    out.add(U"Collar puesto",nav.worn);

    const auto& cargo=atlas.cargo;
    const auto& magnet=atlas.magnet;
    out.page(U"Barco fantasma");
    out.add(U"Pluma fantasma",cargo.feather);
    out.add(U"Cosquillas",cargo.tickles);
    out.add(U"Jarra de grog",cargo.jug);
    out.add(U"Llave fantasma",magnet.key);
    out.add(U"Escotilla abierta",magnet.hatch);
    out.add(U"Manteca",magnet.grease);
    out.add(U"Puerta engrasada",atlas.ghosts.oiled);
    out.add(U"Herramientas",magnet.tools);
    out.add(U"Raíz en la bolsa",cargo.root);

    const auto& home=atlas.home;
    const auto& wedding=atlas.wedding;
    out.page(U"Regreso y boda");
    out.add(U"Regreso con Herman",home.withHerman);
    out.add(U"Botella de raíz",home.bottle);
    out.add(U"Lugar de boda conocido",home.church);
    out.add(U"Despedida de Bob",home.learned);
    out.add(U"Muelle despejado",wedding.pierClear);
    out.add(U"Calle despejada",wedding.streetClear);
    out.add(U"Iglesia abierta",wedding.door);
    out.add(U"Elaine revelada",wedding.revealed);

    const auto& end=wedding.finale;
    using F=departure::Finale;
    out.page(U"Desenlace");
    out.add(U"Secuencia activa",end.active());
    out.add(U"Espera una respuesta",end.prompt());
    out.add(U"Sala del duelo",end.active()?Inspector::number(end.site):U"-");
    out.add(U"Monedas recogidas",end.coinsTaken);
    out.add(U"Cerveza de raíz",end.beer);
    out.add(U"Tripulación varada",end.crewStranded);
    out.add(U"Fuegos artificiales",end.stage==F::Fireworks);
    out.add(U"Créditos en curso",end.stage==F::Credits);
    out.add(U"Juego terminado",end.stage==F::Complete);
}
}
