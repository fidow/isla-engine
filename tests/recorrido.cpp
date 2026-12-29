#include "game/partida.hpp"
#include <cstdio>
#include <stdexcept>

// Una partida nueva sin saltos. Con --orden se continúa desde tres partidas guardadas.
// Registrar solo los estados observables entre entradas y ciclos del motor.
// No se añaden sondas al juego distribuido ni se fuerza un dibujo adicional.
struct Recorrido {
    lookout::Coast& g;
    bool alterna=false;
    bool observar=false;
    int ciclos=0,anterior=-1;
    int interludios=0;
    // El observador opcional solo recibe la partida principal. Las copias
    // de ensayo se ejecutan sin observar y no aportan entradas a la ruta.
    using Observador=void(*)(const Recorrido&,const char*,int,int,int);
    static inline Observador observador=nullptr;
    void evento(const char* tipo,int a=0,int b=0,int c=0)const{
        if(observar&&observador)observador(*this,tipo,a,b,c);
    }
    void dibujar(){g.draw();evento("draw");}
    void cursor(int px,int py){g.actions.cursor={px,py};evento("cursor",px,py);}
    std::string guardar(bool aplicar=false)const{
        auto data=lookout::saveGame(g);
        evento("save",aplicar,!data.empty());
        return data;
    }
    auto cargar(const std::string& data)const{
        auto copia=lookout::loadGame(data);
        evento("load",false,bool(copia));
        return copia;
    }
    void registrar(){
        if(!observar||int(g.location)==anterior)return;
        if(anterior!=-1){
            using isla::Verb;
            check(!g.pending&&g.pendingAction==Verb::Walk&&g.actions.selected==Verb::Walk,
                  "La sala nueva conserva una orden");
            check(!g.spadeSelected&&!g.usingSpade&&g.food.selected==-1&&g.food.usingItem==-1,
                  "La sala nueva conserva una selección de inventario");
            check(!g.landing.selectedItem&&!g.landing.gap.selected&&g.landing.order==Verb::Walk,
                  "La isla conserva una combinación de la sala anterior");
        }
        evento(anterior==-1?"start":"room");
        anterior=int(g.location);
        if(g.location==lookout::Location::Ship&&g.showHideout)++interludios;
        std::printf("LOCATION %d %d\n",ciclos,anterior);
    }
    void step(){g.step();++ciclos;registrar();}
    int x=0,y=0;
    void check(bool ok,const char* message)const{
        if(!ok){
            std::fprintf(stderr,"%s. Sala %d, posición %d,%d, clic %d,%d, página %d, pendiente %d\n",
                message,int(g.location),g.hero.pos.x,g.hero.pos.y,x,y,g.cabin.page,g.landing.pending);
            throw std::runtime_error(message);
        }
    }
    void run(int ticks){
        while(ticks-->0)step();
        dibujar();
    }
    int guardados=0;
    void probarGuardado(){
        if(!observar)return;
        auto data=guardar();
        if(data.empty())return;
        auto restored=cargar(data);
        check(restored&&restored->location==g.location&&restored->hero.pos==g.hero.pos,
              "Restaurar una partida antes de la siguiente orden");
        check(lookout::saveGame(*restored)==data,"Conservar los datos después de cargar");
        ++guardados;
    }
    void key(char code){probarGuardado();g.key(code);evento("key",code);registrar();}
    void click(int px,int py,bool right=false){
        x=px;y=py;
        check(x>=0&&x<320&&y>=0&&y<200,"Fuera de pantalla");
        dibujar();
        probarGuardado();
        g.click({x,y},right);evento("click",x,y,right);registrar();
    }
    void world(int px,int py,bool right=false){
        dibujar();
        click(px-g.screen.camera,py,right);
    }
    void wait(){
        auto& landing=g.landing;
        for(int i=0;i<4000;++i){
            step();
            if(landing.stage==lookout::departure::Landing::Buried)click(160,100);
            else if(landing.atlas.visitor.talk.active&&landing.text.empty()){
                auto choices=landing.atlas.visitor.talk.options();
                check(!choices.empty()&&choices.size()<10,"Faltan respuestas a Herman");
                key(char('0'+choices.size()));
            }
            if(!(g.followsIsland()&&g.followCamera.moved)&&!landing.busy()&&g.hero.path.empty()&&!landing.gap.boarding&&!g.town.busy()&&!g.highArch.moving
               &&!g.shop.door.active()&&!g.voodoo.door.active()&&!g.service.crossing){
                dibujar();return;
            }
        }
        check(false,"No se recuperó el control");
    }
    void go(int px,int py,int room,bool right=false){
        click(px,py,right);wait();
        if(int(g.location)!=room)std::fprintf(stderr,"Destino esperado %d\n",room);
        check(int(g.location)==room,"No se llegó al destino");
    }
    void melee(int px,int py){
        using L=lookout::Location;
        for(int i=0;i<16&&g.location==L::Island&&!g.voyage.active();++i){
            if(!g.road.active())click(px,py);
            for(int t=0;t<1500&&g.location==L::Island&&!g.voyage.active()&&!g.road.ready();++t)step();
            if(g.road.active()){
                auto lines=g.road.topics();
                check(g.road.ready()&&!lines.empty()&&lines.back()=="sorry","Disculparse en el camino");
                key(char('0'+lines.size()));
                for(int t=0;t<1500&&g.road.active();++t)step();
            }
        }
        check(g.location!=L::Island||g.voyage.active(),"Alcanzar el destino en Mêlée");
    }
    // Buscar siempre por el identificador de la copia. Se desplaza la lista
    // con Q y A y se pulsa la fila que ve el jugador. No se asigna el estado.
    void item(int id,char verb=0,bool secondary=false){
        auto local=[&]{
            if(!g.townList)return id;
            if(id==331)return 0;
            if(id==333)return 1;
            if(id==378)return 2;
            if(id==472)return -3;
            return id;
        };
        auto select=[&](){
            for(const auto& row:g.inventorySlots())if(row.id==local()){
                check(row.origin.x==176&&row.origin.y>=152&&row.height==8&&row.end>176,
                      "Fila de inventario VGA");
                if(verb)key(verb);
                click((row.origin.x+row.end-1)/2,row.origin.y+4,secondary);
                return true;
            }
            return false;
        };
        if(select())return;
        for(char scroll:{'q','a'}){
            for(int i=0;i<64;++i){
                int previous=g.townScroll+g.cargoScroll+g.islandScroll;
                key(scroll);
                if(select())return;
                if(previous==g.townScroll+g.cargoScroll+g.islandScroll)break;
            }
        }
        std::fprintf(stderr,"No se ve el objeto %d en la sala %d, filas",id,int(g.location));
        for(auto& row:g.inventorySlots())std::fprintf(stderr," %d",row.id);
        std::fprintf(stderr,"\n");
        check(false,"Objeto ausente del inventario");
    }
};

#include "ruta_inicio.hpp"
#include "ruta_circo.hpp"
#include "ruta_tesoro.hpp"
#include "ruta_esgrima.hpp"
#include "ruta_idolo.hpp"
#include "ruta_otis.hpp"
#include "ruta_meathook.hpp"
#include "ruta_credito.hpp"
#include "ruta_stan.hpp"
#include "ruta_barco.hpp"
#include "ruta_mono.hpp"
#include "ruta_fantasma.hpp"
#include "ruta_pistas.hpp"
#include "ruta_entradas.hpp"

static void rutaPlaya(Recorrido& r){
    auto& g=r.g;
    const auto& a=g.landing.atlas;
    const auto& gap=g.landing.gap;
    r.wait();
    r.check(!g.landing.fruit()&&!gap.held&&!gap.oars&&!a.water.flowing&&!a.shot.used,"Estado de llegada");
    r.world(300,50);r.wait();
    r.go(28,27,3);r.go(119,59,80);
    r.key('p');r.go(146,127,80);
    r.key('s');r.go(202,109,80);
    r.key('p');r.go(182,123,80);
    r.key('p');r.go(196,132,80);
    r.check(gap.held==2&&a.powder&&a.cannonball,"Equipo del fuerte");
    r.go(315,120,3);r.go(316,123,4);r.go(116,131,15);
    r.key('p');r.world(118,124);r.wait();
    r.check(a.notes&16,"Piedra de mechero");
    r.item(845,'u');r.world(200,114);r.wait();
    r.check(a.water.primed&&!a.powder,"Carga de la presa");
    r.item(163,'u');r.item(846);r.wait();
    r.check(int(g.location)==4,"Volar la presa");
    r.check(a.water.flowing,"Apertura del cauce");
    r.go(221,157,40);r.key('p');r.go(178,132,40);
    r.check(gap.held==3,"Dos cuerdas");
    r.go(110,139,4);r.go(116,131,15);
    r.key('u');r.world(125,40);r.wait();
    if(r.alterna){
        r.check(a.art.angle==2,"Apuntar al barco");
        r.world(269,45);r.wait();
        r.key('s');r.world(210,98);r.wait();
        r.check(a.home.withHerman&&a.shot.used&&!a.shot.rock&&
                g.landing.bunch==lookout::departure::Landing::Bunch::OnPalm,"Hundir el barco sin golpear la palmera");
        r.key('p');r.world(280,108);r.wait();
        r.check(a.shot.placed&&a.shot.rock>=123&&a.shot.rock<=125,"Reponer la piedra para el segundo disparo");
        r.world(90,139);r.wait();
    }
    for(int i=0;i<2;++i){r.key('s');r.world(232,94);r.wait();}
    r.check(a.art.angle==4,"Apuntar al platanero");
    r.world(269,45);r.wait();
    r.key('s');r.world(210,98);r.wait();
    r.check(g.landing.bunch==lookout::departure::Landing::Bunch::OnSand&&a.home.withHerman==r.alterna,"Impacto en la playa");
    r.world(90,139);r.wait();r.world(245,134);r.wait();
    r.world(164,139);r.wait();
    r.go(132,196,2);r.go(148,100,18);
    r.item(842,'u');r.go(106,100,18);
    r.go(132,85,18);
    r.item(582,'u');r.go(139,71,18);
    r.key('p');r.go(180,54,18);
    r.check(gap.oars&&gap.first&&gap.second,"Recuperar los remos");
    r.go(16,137,2);r.go(151,148,20);
    r.key('p');r.world(208,92);r.wait();
    r.check(g.landing.fruit()==3,"Recoger los tres plátanos de la playa");
    r.key('u');r.world(145,116);r.wait();
    r.check(gap.rowing&&gap.equipped,"Embarcar con los remos");
    if(r.alterna){
        r.go(3,83,3);r.go(106,174,130);
        r.check(!gap.rowing&&a.dock==lookout::Location::WestBeach&&!(a.notes&1),
                "Atracar al oeste antes de recoger la nota");
        r.go(289,118,130,true);
        r.check((a.notes&1)&&a.visitor.beachSeen,"Leer la nota y terminar la visita de Herman");
        r.go(100,111,3,true);
        r.check(gap.rowing&&gap.equipped,"Volver al mar desde la playa oeste");
        r.go(218,196,2);
    }
    r.go(151,148,20);
    r.check(!gap.rowing&&a.dock==lookout::Location::Beach,"Dejar la barca en la playa inicial");
}

static void rutaGuia(Recorrido& r){
    using L=lookout::Location;
    using Tribe=lookout::departure::VillageVisit;
    auto& g=r.g;
    const auto& a=g.landing.atlas;
    const auto& t=a.tribe;
    for(int n=0;n<5&&g.hero.pos.x<550;++n)r.go(315,129,12);
    r.key('y');r.world(660,55);r.wait();
    r.check(a.gate.held,"Tirar de la nariz");
    r.go(204,132,12);
    r.check(a.gate.latched,"El mono mantiene el paso abierto");
    // Al tirar desde la izquierda puede quedar la verja fuera del encuadre.
    for(int n=0;n<6&&g.screen.camera+319<810;++n)r.go(315,129,12);
    r.world(810,52);r.wait();
    r.check(g.location==L::Sanctuary&&g.hero.facing==isla::Right,"Cruzar la verja hacia los ídolos");
    r.key('p');r.world(216,112);r.wait();
    r.check(t.idol,"Recoger el miniídolo");
    r.go(1,134,69);r.go(6,130,12);
    for(int i=0;i<6&&g.location==L::Plaza;++i){
        r.click(2,129);r.wait();
    }
    // Al llegar a pie, la barca sigue en la playa inicial.
    r.check(g.location==L::East&&a.dock==L::Beach,"Regresar al este a pie");
    r.go(14,167,4);r.go(132,196,2);r.go(151,148,20);
    r.key('u');r.world(145,116);r.wait();
    r.go(302,2,5);r.go(61,3,6);r.go(266,157,132);r.go(100,40,6,true);
    r.go(116,51,25);
    for(int i=0;i<4&&!t.west;++i)r.go(8,137,25);
    r.click(301,139);
    for(int i=0;i<1800&&t.phase!=Tribe::Choose;++i)r.step();
    r.check(t.phase==Tribe::Choose,"Ofrecer el ídolo a los aldeanos");
    r.key('1');
    for(int i=0;i<1800&&!t.offering();++i)r.step();
    r.check(t.offering(),"Esperar la petición de regalo");
    r.item(738,'g');r.world(445,116);r.wait();
    r.check(t.accepted&&!t.idol&&!t.key,"Entregar el ídolo antes de hablar con Herman");

    // Volver a la aldea para conseguir la cabeza antes que la llave.
    for(int n=0;n<5&&g.location==L::Village;++n){
        r.dibujar();
        if(g.screen.camera+319>=550)r.world(550,90);
        else r.click(310,135);
        r.wait();
    }
    r.check(g.location==L::North,"Salir del poblado");
    r.click(116,51);
    for(char answer:std::string("122111111111")){
        for(int i=0;i<2000&&(!t.choosing()||!g.landing.text.empty());++i)r.step();
        r.check(t.choosing()&&g.landing.text.empty(),"Conversar sobre el favor");
        r.key(answer);
    }
    r.wait();
    r.check(t.hostsPresent(),"Prometer ayuda a los aldeanos");
    r.item(860,'g');r.world(355,116);r.wait();
    r.check(t.guide&&!t.key&&!a.gate.opened,"Recibir la cabeza antes de la llave");
    auto restored=r.cargar(r.guardar());
    r.check(restored&&restored->landing.atlas.tribe.guide&&!restored->landing.atlas.tribe.key,
            "Restaurar la cabeza del navegante sin llave");
}

static void rutaCuevas(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    const auto& a=g.landing.atlas;
    const auto& t=a.tribe;
    for(int n=0;n<5&&g.screen.camera>150;++n)r.go(8,137,25);
    r.world(181,110);r.wait();
    r.check(g.location==L::Hut,"Entrar en la choza abierta");
    r.key('p');r.go(130,105,27);
    r.check(t.picker,"Recoger el recoge-plátanos");
    r.go(230,110,25);
    for(int n=0;n<5&&g.screen.camera+319<521;++n)r.go(307,136,25);
    r.item(321,'g');r.world(521,110);r.wait();
    r.check(t.key&&!t.picker&&t.guide,"Intercambiar el recoge-plátanos por la llave");
    r.world(550,90);r.wait();
    r.check(g.location==L::North,"Regreso al mapa norte");
    r.go(266,157,132);r.go(100,111,6,true);r.go(300,196,5);
    r.go(128,117,131);r.go(309,120,5);
    r.check(!g.landing.gap.rowing&&a.dock==L::EastBeach,"Desembarcar al este");
    r.go(231,96,12);
    for(int n=0;n<6&&g.screen.camera+319<810;++n)r.go(315,129,12);
    r.world(810,52);r.wait();
    r.check(g.location==L::Sanctuary,"Entrar en el santuario");
    r.go(310,133,69);
    r.item(277,'u');r.world(366,58);r.wait();
    r.check(a.gate.opened&&g.location==L::Plaza,"Abrir la boca con la llave");
    r.world(810,51);r.wait();
    r.check(g.location==L::HellHall,"Descender al vestíbulo");
    r.go(310,118,65);
    r.check(a.gate.mushrooms,"Inspeccionar las setas");
    for(int i=0;i<8&&g.screen.camera<620;++i)r.go(310,118,65);
    r.item(311,'u');r.wait();
    r.check(a.caves.equipped,"Usar la cabeza del navegante");
    if(r.alterna)probarEntradas(r);
    r.world(944,85);r.wait();
    r.check(g.location==L::Maze,"Entrar en las catacumbas");
    if(r.alterna){
        auto entrada=pistas::buscarCueva(r,true);
        // Al entrar por la puerta fija, el navegante puede indicar esa misma
        // salida. Guardarlo antes de volver evita avanzar al siguiente tramo.
        r.item(311,'u');r.wait();
        r.check(!a.caves.equipped,"Guardar al navegante para desandar el camino");
        r.go(entrada.x,entrada.y,65);
        r.item(311,'u');r.wait();
        r.check(a.caves.equipped,"Volver a usar la cabeza del navegante");
        r.world(944,85);r.wait();
        r.check(g.location==L::Maze,"Volver al laberinto tras desandar el camino");
    }
    for(int i=0;i<6;++i){
        auto cave=pistas::buscarCueva(r);
        r.go(cave.x,cave.y,i==5?70:39);
    }
    r.check(g.location==L::Cliff,"Llegar al acantilado con las indicaciones visibles");
    auto restored=r.cargar(r.guardar());
    r.check(restored&&restored->location==L::Cliff&&restored->landing.atlas.tribe.key,
            "Restaurar el acantilado tras seis cruces");
}

static void rutaFinal(Recorrido& r){
    using namespace lookout::departure;
    auto& g=r.g;
    const auto& a=g.landing.atlas;
    const auto& home=a.home;
    const auto& wedding=a.wedding;
    const auto& last=wedding.finale;
    auto until=[&](auto condition,const char* message){
        for(int i=0;i<10000&&!condition();++i)r.step();
        r.dibujar();
        r.check(condition(),message);
    };
    auto silent=[&](){return g.landing.text.empty();};
    r.world(270,78);r.wait();
    r.check(g.location==lookout::Location::Cliff,"Desembarcar con la raíz");
    r.click(8,90);
    until([&]{return home.phase==RootReturn::Monkey&&silent();},"Entregar la raíz a los aldeanos");
    r.key('1');r.wait();
    r.check(home.bottle&&int(g.location)==25,"Conseguir la botella de seltz");
    r.world(550,90);
    for(char answer:std::string(r.alterna?"13231111311":"132311131")){
        until([&]{return (silent()||home.chatter())&&!home.options().empty();},"Hablar con Bob y la tripulación");
        r.check(int(home.options().size())>=answer-'0',"Respuesta del regreso");
        r.key(answer);
    }
    r.wait();
    r.check(home.learned&&int(g.location)==83,"Volver al muelle de Mêlée");
    auto reply=[&](Wedding::Phase phase,char option){
        until([&]{return wedding.phase==phase&&silent();},"Conversación en Mêlée");
        r.key(option);
    };
    r.click(315,92);reply(Wedding::PierTalk,'3');r.wait();
    r.go(313,90,135);
    r.click(80,100);reply(Wedding::Invitation,'3');r.wait();
    r.world(160,76);r.wait();
    r.key('o');r.world(544,95);r.wait();
    r.check(wedding.door,"Abrir la iglesia");
    r.world(544,95);
    reply(Wedding::Ceremony,'3');
    reply(Wedding::Challenge,'3');
    reply(Wedding::Governor,'2');
    reply(Wedding::Governor,'2');
    auto stage=[&](Finale::Stage wanted){
        until([&]{return last.stage==wanted&&silent();},"Avanzar en el desenlace");
    };
    stage(Finale::Retort);r.key('4');
    stage(Finale::Trapped);r.click(70,75);
    stage(Finale::Ready);r.key('p');r.click(151,107);
    r.check(last.beer,"Recoger la cerveza de raíz");
    r.key('u');r.click(190,163);r.click(117,91);
    r.check(last.stage==Finale::Spray,"Usar la cerveza contra LeChuck");
    stage(Finale::Offer);r.key('2');
    until([&]{return last.stage==Finale::HermanCut&&!silent();},"Ver el epílogo de la isla");
    r.check(g.landing.text.current().text==Finale::line(r.alterna?"hermit0057":"hermit016A"),
            "Diálogo de la tripulación en la choza o de Herman en la playa");
    stage(Finale::Lesson);r.key('2');
    stage(Finale::Complete);
    r.check(last.crewStranded==r.alterna,"Epílogo según el destino del barco");
    auto restored=r.cargar(r.guardar());
    r.check(restored&&restored->landing.atlas.wedding.finale.stage==Finale::Complete&&
            restored->landing.atlas.home.withHerman==r.alterna,"Recargar el final y el destino del barco");
}

static void rutaTripulacion(Recorrido& r,std::string_view order){
    using L=lookout::Location;
    auto& g=r.g;
    // La ruta VGA recoge el pollo antes de volver al mapa, también si Otis
    // o Carla son los primeros. Así se puede comparar la bolsa en fin_inmersion.
    r.check(g.location==L::Dock&&g.plunge.hasLetter,"Muelle con la carta de Elaine");
    for(int i=0;i<6&&g.screen.camera<688;++i){r.click(305,138);r.run(190);}
    r.click(309,96);r.run(240);
    r.click(5,130);r.run(240);r.click(10,125);r.run(240);
    rutaPollo(r);
    rutaSalirDelPueblo(r);
    r.check(g.location==L::Island&&g.voodoo.chicken,"Mapa con el pollo antes del primer recluta");
    unsigned crew=0;
    for(char recruit:order){
        if(recruit=='O'){
            r.melee(66,124);r.run(180);
            for(int i=0;i<5&&g.screen.camera<510;++i){r.click(305,138);r.run(240);}
            rutaOtis(r);
            rutaSalirDelPueblo(r);
        }else if(recruit=='C'){
            rutaReclutarCarla(r);
        }else{
            rutaMeathook(r);
        }
        crew|=recruit=='C'?1u:recruit=='M'?2u:4u;
        auto members=[](const lookout::Coast& game){
            return (game.carla.recruited?1u:0u)|(game.house.recruited?2u:0u)|(game.prison.mugs.otisFree?4u:0u);
        };
        r.check(members(g)==crew&&r.interludios==1,"Un único interludio y los reclutas previstos");
        // El mapa aparece antes de que termine el camino de vuelta desde casa de Carla.
        if(g.housePath.moving()){
            r.check(recruit=='C'&&r.guardar().empty(),"Bloquear el guardado durante el camino automático");
            for(int i=0;i<200&&g.housePath.moving();++i)r.step();
        }
        auto data=r.guardar();
        r.check(!data.empty(),"Guardar la tripulación al recuperar el control del mapa");
        auto restored=r.cargar(data);
        r.check(restored&&restored->location==L::Island&&members(*restored)==crew&&restored->hideoutSeen&&
                restored->plunge.hasLetter,"Restaurar el mapa y la tripulación después de cada incorporación");
        std::printf("CREW %d %c %u %d\n",r.ciclos,recruit,members(*restored),r.interludios);
    }
    r.check(g.location==L::Island&&g.house.recruited&&g.carla.recruited&&g.prison.mugs.otisFree,
            "Tripulación completa antes de visitar el astillero");
}

static Recorrido continuar(std::unique_ptr<lookout::Coast>& partida,const Recorrido& previo,bool cargar){
    if(cargar){
        auto copia=lookout::loadGame(previo.guardar(true));
        previo.check(bool(copia),"Cargar el siguiente tramo");
        partida=std::move(copia);
    }
    Recorrido r{*partida,previo.alterna,previo.observar};
    r.ciclos=previo.ciclos;r.anterior=previo.anterior;
    r.interludios=previo.interludios;r.guardados=previo.guardados;
    if(cargar)r.evento("load",true,true);
    return r;
}

static void jugar(bool alterna,std::string_view order,bool recargar=true){
    auto partida=std::make_unique<lookout::Coast>();
    Recorrido r{*partida,alterna,true};
    r.registrar();
    rutaInicio(r);
    rutaCirco(r);
    rutaCompras(r);
    if(alterna){rutaEsgrima(r);rutaTesoro(r);}
    else{rutaTesoro(r);rutaEsgrima(r);}
    rutaIdolo(r);
    rutaTripulacion(r,order.empty()?(alterna?"COM":"OMC"):order);
    auto barco=continuar(partida,r,recargar&&!order.empty());
    rutaConsulta(barco);
    rutaCredito(barco);
    rutaStan(barco);
    rutaBarco(barco);
    rutaPlaya(barco);
    rutaMono(barco);
    rutaGuia(barco);
    auto cuevas=continuar(partida,barco,recargar&&!order.empty());
    rutaCuevas(cuevas);
    auto final=continuar(partida,cuevas,recargar&&!order.empty());
    rutaFantasma(final);
    rutaFinal(final);
    final.evento("end");
    std::printf("Guardados verificados %d\n",final.guardados);
    std::puts(alterna?"OK regreso con Herman":"OK regreso con la tripulación");
}
#ifndef ISLA_RECORRIDO_VGA
int main(int argc,char** argv){
    std::string_view order;
    for(int i=1;i<argc;++i){
        std::string_view option=argv[i];
        if(option=="--orden"&&i+1<argc){
            order=argv[++i];
            if(order.size()!=3||order.find('M')==order.npos||order.find('O')==order.npos||order.find('C')==order.npos)return 2;
            std::printf("ORDEN %s\n",argv[i]);
        }else return 2;
    }
    try{
        jugar(true,order);
        jugar(false,order);
    }catch(const std::runtime_error&){return 1;}
}
#endif
