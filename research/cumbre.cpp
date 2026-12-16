// Simula la secuencia completa a partir de la llegada al extremo de la cornisa.
// Compilar con las mismas cabeceras que tests/debug.cpp, sin enlazar SDL.
#include "game/cinematics/cumbre.hpp"
#include <cstdio>
int main(){
    using namespace lookout::departure;
    using namespace isla;
    SummitScene peak;
    Actor hero{hiker,{343,121},Front,{}};
    Dialogue text;
    for(int t=1;t<=300;++t){
        if(!peak.step(hero,text))return 1;
        Point p=peak.position(hero.pos);
        std::printf("%d,%d,%d,%d\n",t,p.x,p.y,int(peak.broken));
        if(peak.broken){
            if(text.empty()||text.current().text!=lines.at("rubberTree").front())return 2;
            if(peak.step(hero,text))return 3;
            return 0;
        }
    }
    return 4;
}
