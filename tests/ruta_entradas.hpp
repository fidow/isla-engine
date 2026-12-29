#pragma once
#include <set>

// En copias del vestíbulo, variar solo el estado del generador. Cada caso usa el acceso
// normal y el primer clic de seguimiento. Nunca se altera la partida principal.
static void probarEntradas(Recorrido& principal){
    using namespace lookout::departure;
    using L=lookout::Location;
    using Caso=std::array<int,3>;
    std::set<Caso> pendientes;
    const auto& base=principal.g;
    const auto inicio=principal.guardar();
    principal.check(!inicio.empty(),"Guardar ante la entrada del laberinto");
    const int count=int(maze::pieces.size());
    for(int a=1;a<=count;++a)for(int b=1;b<=count;++b){
        if(!Catacombs::validPiece(a,false)||!Catacombs::validPiece(b,true)||
           Catacombs::piece(a).group!=Catacombs::piece(b).group)continue;
        bool movil=false;
        for(int mitad:{a,b})for(auto layer:Catacombs::piece(mitad).layers)
            if(Catacombs::mobile(layer.id)){
                movil=true;
                pendientes.insert({a,b,layer.id});
            }
        if(movil)pendientes.insert({a,b,538});
    }
    principal.check(!pendientes.empty(),"Hay entradas de cueva");
    isla::ScriptRandom serie;
    for(unsigned intento=1;intento<=8192&&!pendientes.empty();++intento){
        auto modelo=base.landing.atlas.caves;
        auto actor=base.hero;
        auto lugar=base.location;
        const auto estado=serie;
        serie(2);
        modelo.random=estado;
        modelo.enter(actor,lugar,base.landing.atlas.tribe.guide);
        Caso caso{modelo.left,modelo.right,modelo.entry};
        if(!pendientes.erase(caso))continue;
        auto copia=lookout::loadGame(inicio);
        principal.check(bool(copia),"Recuperar el vestíbulo");
        Recorrido r{*copia};
        auto& m=copia->landing.atlas.caves;
        r.check(!m.legacySeed,"Partida nueva con el generador de dos registros");
        m.random=estado;
        r.world(944,85);r.wait();
        r.check(copia->location==L::Maze&&Caso{m.left,m.right,m.entry}==caso&&
                m.equipped&&!m.progress,"Reproducir la entrada desde el vestíbulo");
        if(m.entry==538){
            r.check(actor.pos==isla::Point{611,53}&&!actor.path.empty()&&
                    actor.path.back()==isla::Point{585,53},"Caminar desde la cueva fija");
            r.check(copia->hero.pos==isla::Point{585,53}&&copia->hero.facing==isla::Left,
                    "Terminar el paseo hacia la izquierda");
        }
        // Reconocer la entrada por la silueta incluso si la guía señala
        // esa misma puerta. Guardar la cabeza permite desandar el camino.
        auto regreso=lookout::loadGame(inicio);
        r.check(bool(regreso),"Recuperar el vestíbulo para desandar");
        regreso->landing.atlas.caves.random=estado;
        Recorrido vuelta{*regreso};
        vuelta.alterna=true;
        vuelta.world(944,85);vuelta.wait();
        auto entrada=pistas::buscarCueva(vuelta,true);
        vuelta.item(311,'u');vuelta.wait();
        vuelta.check(!regreso->landing.atlas.caves.equipped,"Guardar al navegante");
        vuelta.go(entrada.x,entrada.y,65);
        int destino=m.nextStep(copia->hero.pos),lado=m.side;
        auto objetivo=m.door(m.target);
        r.check(objetivo&&(destino==m.target||(!m.visible(*objetivo)&&m.crossing(destino))),
                "Una puerta fuera de pantalla requiere cruzar primero");
        auto puerta=m.door(destino);
        r.check(puerta&&m.reachable(copia->hero.pos,*puerta),"Indicación alcanzable");
        // LS 206. En la pieza 14 la entrada fija también compite con los pasos.
        if(m.entry==538&&m.right==14&&(m.left==4||m.left==8)){
            r.check(destino==538&&m.destination(*puerta)==isla::Point{611,53},
                    "La entrada fija tiene prioridad sobre el paso inferior");
            r.check(m.door(906)&&m.reachable(copia->hero.pos,*m.door(906)),
                    "El paso inferior sigue disponible");
            auto antes=lookout::loadGame(lookout::saveGame(*copia));
            r.check(antes&&antes->landing.atlas.caves.target==538,
                    "Conservar la indicación de volver por la entrada");
            // Una partida anterior podía tener el paso inferior como destino.
            antes->landing.atlas.caves.target=906;
            antes->landing.atlas.caves.legacySeed=7193;
            auto anterior=lookout::loadGame(lookout::saveGame(*antes));
            r.check(anterior&&anterior->landing.atlas.caves.target==906&&
                    anterior->landing.atlas.caves.legacySeed==7193,
                    "Respetar la indicación de la partida anterior");
        }
        bool paso=m.crossing(destino);
        int x=paso?(lado?3:316):puerta->origin.x+puerta->size.x/2-lado*320;
        int y=paso?puerta->approach.y:puerta->origin.y+puerta->size.y/2;
        for(int tick=0;tick<4000&&m.searching();++tick)r.step();
        r.check(!m.searching(),"Esperar la orientación del navegante");
        r.wait();
        auto anterior=m.random;
        r.go(x,y,39);
        // Una composición sin cueva móvil obliga a repetir el sorteo.
        // El segundo intento puede regresar al grupo inicial.
        bool cambio=paso?(m.side!=lado&&(lado?m.left==caso[0]:m.right==caso[1])):
                          (m.entry!=0&&m.door(m.entry)&&m.target!=0);
        if(m.progress!=int(!paso)||!cambio||m.random==anterior)
            std::fprintf(stderr,"Intento %u, piezas %d y %d, entrada %d, destino %d\n",
                         intento,caso[0],caso[1],caso[2],destino);
        r.check(m.progress==int(!paso)&&cambio&&m.random!=anterior,"Seguir al navegante");
        auto guardado=lookout::loadGame(lookout::saveGame(*copia));
        r.check(guardado&&guardado->location==L::Maze&&guardado->hero.pos==copia->hero.pos,
                "Recuperar la posición tras el primer movimiento");
        auto& c=guardado->landing.atlas.caves;
        r.check(!c.legacySeed&&c.random==m.random&&c.left==m.left&&c.right==m.right&&c.entry==m.entry&&
                c.target==m.target&&c.side==m.side&&c.progress==m.progress&&c.equipped,
                "Recuperar el laberinto y su indicación");
        std::printf("CAVE %d %d %d %d %d\n",caso[0],caso[1],caso[2],destino,m.progress);
    }
    principal.check(pendientes.empty(),"Generar cada combinación inicial y su entrada");
}
