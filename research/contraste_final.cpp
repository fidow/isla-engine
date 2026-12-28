// Para contraste_final.py. Recorre el control de turno del juego hasta que vuelve a aceptar órdenes.
#include "game/partida.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    int from,beer,initial;
    unsigned seed;
    while(std::cin>>from>>beer>>initial>>seed){
        Finale scene;
        Dialogue dialogue;
        scene.site=from;
        scene.beer=beer;
        scene.initialYard=initial;
        scene.seed=seed;
        scene.start(Finale::Ready);
        scene.retry();
        int elapsed=0;
        while(scene.stage==Finale::Retry&&++elapsed<1500)scene.step(dialogue);
        if(scene.stage!=Finale::Ready||scene.site!=scene.destination)return 1;
        const auto hero=scene.venue(scene.site).hero;
        const auto rival=scene.opponent();
        std::cout<<scene.site<<' '<<scene.spin<<' '<<scene.seed<<' '<<hero.x<<' '<<hero.y<<' '
                 <<rival.x<<' '<<rival.y<<' '<<elapsed<<' '<<scene.flight.size()<<'\n';
    }
    return std::cin.eof()?0:2;
}
