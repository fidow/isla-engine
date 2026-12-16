#pragma once
#include "game/rooms/isla.hpp"

namespace lookout::pier {
// Sala 42, LS 205. El tiempo bajo el agua y el de la fase final avanzan a 30 Hz.
struct Air {
    static constexpr int minute=60*30;
    static constexpr int flashes=3*4*3; // Tres ciclos, cuatro colores, tres pasos por color.
    static bool panel(int ticks){return ticks>flashes;}
    static int elevation(int ticks){
        if(!panel(ticks))return 0;
        int step=(ticks-flashes-1)/2;
        if(step<23)return step+1;
        // Desde la primera cima, bajar de 22 a 13 y volver de 14 a 23.
        int cycle=(step-23)%20;
        return cycle<10?22-cycle:4+cycle;
    }
    static void draw(Screen& screen,const Actor& player,int air,int ticks,bool talking){
        const auto& suit=sea::diver;
        if(air<9*minute){
            player.render(screen,0,255,0,talking,&suit);
            return;
        }
        std::array<Byte,16> colors;
        std::copy_n(suit.atlas.colors,colors.size(),colors.begin());
        colors[4]=1;
        colors[12]=air<9*minute+30*30?11:air<9*minute+45*30?3:9;
        if(air<10*minute){
            player.renderActions(screen,0,255,0,suit,0,colors.data(),talking);
            return;
        }
        static constexpr Byte cycle[]={3,11,3,9};
        Actor diver{suit,player.pos,player.facing,{},player.tick};
        if(ticks<flashes)colors[12]=cycle[(ticks/3)%4];
        else{
            diver.facing=Front;
            diver.pose=5;
            if(panel(ticks)){
                colors[4]=2;
                colors[12]=10;
                diver.pose=9;
                diver.tick=ticks-flashes-1;
                diver.pos.y-=elevation(ticks);
            }
        }
        diver.renderActions(screen,0,255,0,suit,0,colors.data());
    }
};
}
