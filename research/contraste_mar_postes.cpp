// Sonda para contraste_mar_postes.py. Usa los detectores de la sala jugable.
#include "game/debug.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    for(bool far:{false,true}){
        shore::Pole pole;
        pole.far=far;
        for(int y=0;y<144;++y){
            for(int x=0;x<320;++x){
                auto obj=shore::hit({x,y},far);
                int id=obj?obj->id:0;
                std::cout << id << ' ' << pole.needsDescent(id,y) << '\n';
            }
        }
    }
}
