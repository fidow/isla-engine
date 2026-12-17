#include "game/debug_menu.hpp"
#include <cstdio>
#include <stdexcept>

// Único punto de entrada en la Parte III. El resto de la partida usa
// las mismas órdenes que el jugador, sin modificar ni recargar el estado.
struct Recorrido {
    lookout::Coast& g;
    int x=0,y=0;
    void check(bool ok,const char* message)const{
        if(!ok){
            std::fprintf(stderr,"%s. Sala %d, posición %d,%d, clic %d,%d, página %d, pendiente %d\n",
                message,int(g.location),g.hero.pos.x,g.hero.pos.y,x,y,g.cabin.page,g.landing.pending);
            throw std::runtime_error(message);
        }
    }
    void run(int ticks){
        while(ticks-->0)g.step();
        g.draw();
    }
    void key(char code){g.key(code);}
    void click(int px,int py,bool right=false){
        x=px;y=py;
        check(x>=0&&x<320&&y>=0&&y<200,"Fuera de pantalla");
        g.draw();
        g.click({x,y},right);
    }
    void world(int px,int py,bool right=false){
        g.draw();
        click(px-g.screen.camera,py,right);
    }
    void wait(){
        auto& landing=g.landing;
        for(int i=0;i<4000;++i){
            g.step();
            if(landing.stage==lookout::departure::Landing::Buried)click(160,100);
            else if(landing.atlas.visitor.talk.active&&landing.text.empty()){
                auto choices=landing.atlas.visitor.talk.options();
                check(!choices.empty()&&choices.size()<10,"Faltan respuestas a Herman");
                key(char('0'+choices.size()));
            }
            if(!landing.busy()&&g.hero.path.empty()&&!landing.gap.boarding){
                g.draw();return;
            }
        }
        check(false,"No se recuperó el control");
    }
    void go(int px,int py,int room,bool right=false){
        click(px,py,right);wait();
        if(int(g.location)!=room)std::fprintf(stderr,"Destino esperado %d\n",room);
        check(int(g.location)==room,"No se llegó al destino");
    }
    void page(int target){
        for(int i=0;i<8&&g.cabin.page!=target;++i)click(85,193);
        check(g.cabin.page==target,"Página de inventario inaccesible");
    }
};

#include "ruta_mono.hpp"

static void rutaPlaya(Recorrido& r){
    auto& g=r.g;
    const auto& a=g.landing.atlas;
    const auto& gap=g.landing.gap;
    r.wait();
    r.check(!g.landing.fruit()&&!gap.held&&!gap.oars&&!a.water.flowing&&!a.shot.used,"Estado de llegada");
    r.world(300,50);r.wait();
    r.go(28,27,3);r.go(119,59,80);
    r.go(146,127,80,true);
    r.key('s');r.go(202,109,80);
    r.key('p');r.go(182,123,80);
    r.key('p');r.go(196,132,80);
    r.check(gap.held==2&&a.powder&&a.cannonball,"Equipo del fuerte");
    r.go(315,120,3);r.go(316,123,4);r.go(116,131,15);
    r.key('p');r.world(118,124);r.wait();
    r.check(a.notes&16,"Piedra de mechero");
    r.page(6);r.key('u');r.click(170,165);r.world(200,114);r.wait();
    r.check(a.water.primed&&!a.powder,"Carga de la presa");
    r.key('u');r.click(170,174);r.page(2);r.go(170,193,4);
    r.check(a.water.flowing,"Apertura del cauce");
    r.go(221,157,40);r.go(178,132,40,true);
    r.check(gap.held==3,"Dos cuerdas");
    r.go(110,139,4);r.go(116,131,15);
    r.key('u');r.world(125,40);r.wait();
    for(int i=0;i<2;++i){r.key('s');r.world(232,94);r.wait();}
    r.check(a.art.angle==4,"Apuntar al platanero");
    r.world(269,45);r.wait();
    r.key('s');r.world(210,98);r.wait();
    r.check(g.landing.bunch==lookout::departure::Landing::Bunch::OnSand&&!a.home.withHerman,"Impacto en la playa");
    r.world(90,139);r.wait();r.world(245,134);r.wait();
    r.world(164,139);r.wait();
    r.go(132,196,2);r.go(148,100,18);
    r.page(2);r.key('u');r.click(170,166);r.go(106,100,18);
    r.go(132,85,18);
    r.page(2);r.key('u');r.click(170,157);r.go(139,71,18);
    r.key('p');r.go(180,54,18);
    r.check(gap.oars&&gap.first&&gap.second,"Recuperar los remos");
    r.go(16,137,2);r.go(151,148,20);
    r.world(208,92,true);r.wait();
    r.check(g.landing.fruit()==3,"Recoger los tres plátanos de la playa");
    r.world(145,116,true);r.wait();
    r.check(gap.rowing&&gap.equipped,"Embarcar con los remos");
    r.go(151,148,20);
}

static void rutaGuia(Recorrido& r){
    using L=lookout::Location;
    using Tribe=lookout::departure::VillageVisit;
    auto& g=r.g;
    const auto& a=g.landing.atlas;
    const auto& t=a.tribe;
    for(int n=0;n<5&&g.hero.pos.x<550;++n)r.go(315,129,12);
    r.world(660,55,true);r.wait();
    r.check(a.gate.held,"Tirar de la nariz");
    r.go(204,132,12);
    r.check(a.gate.latched,"El mono mantiene el paso abierto");
    r.world(810,52);r.wait();
    r.world(216,112,true);r.wait();
    r.check(t.idol,"Recoger el miniídolo");
    r.go(1,134,69);r.go(6,130,12);
    for(int i=0;i<6&&g.location==L::Plaza;++i){
        r.click(2,129);r.wait();
    }
    // Al llegar a pie, la barca sigue en la playa inicial.
    r.check(g.location==L::East&&a.dock==L::Beach,"Regresar al este a pie");
    r.go(14,167,4);r.go(132,196,2);r.go(151,148,20);
    r.world(145,116,true);r.wait();
    r.go(302,2,5);r.go(61,3,6);r.go(266,157,132);r.go(100,40,6,true);
    r.go(116,51,25);
    for(int i=0;i<4&&!t.west;++i)r.go(8,137,25);
    r.click(301,139);
    for(int i=0;i<1800&&t.phase!=Tribe::Choose;++i)g.step();
    r.check(t.phase==Tribe::Choose,"Ofrecer el ídolo a los aldeanos");
    r.key('1');
    for(int i=0;i<1800&&!t.offering();++i)g.step();
    r.check(t.offering(),"Esperar la petición de regalo");
    r.page(3);r.click(165,174);r.wait();
    r.check(t.accepted&&!t.idol&&!t.key,"Entregar el ídolo antes de hablar con Herman");

    // Volver a la aldea para conseguir la cabeza antes que la llave.
    for(int n=0;n<5&&g.location==L::Village;++n){
        g.draw();
        if(g.screen.camera+319>=550)r.world(550,90);
        else r.click(310,135);
        r.wait();
    }
    r.check(g.location==L::North,"Salir del poblado");
    r.click(116,51);
    for(char answer:std::string("122111111111")){
        for(int i=0;i<2000&&(!t.choosing()||!g.landing.text.empty());++i)g.step();
        r.check(t.choosing()&&g.landing.text.empty(),"Conversar sobre el favor");
        r.key(answer);
    }
    r.wait();
    r.check(t.hostsPresent(),"Prometer ayuda a los aldeanos");
    r.page(1);r.key('g');r.click(166,165);r.world(355,116);r.wait();
    r.check(t.guide&&!t.key&&!a.gate.opened,"Recibir la cabeza antes de la llave");
    auto restored=lookout::loadGame(lookout::saveGame(g));
    r.check(restored&&restored->landing.atlas.tribe.guide&&!restored->landing.atlas.tribe.key,
            "Restaurar la cabeza del navegante sin llave");
}

int main(){
    using namespace lookout::debug;
    auto partida=create(destinations[PartThree]);
    if(!partida)return 1;
    Recorrido r{*partida};
    try{
        rutaPlaya(r);
        rutaMono(r);
        rutaGuia(r);
        std::puts("OK recorrido de Isla Mono");
    }catch(const std::runtime_error&){return 1;}
}
