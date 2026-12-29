#pragma once
#include "game/rooms/isla.hpp"
#include "engine/core/script_clock.hpp"

namespace lookout::pier {
// Sala 42, LS 205. El tiempo bajo el agua y el de la fase final avanzan a 30 Hz.
struct Air {
    static constexpr int warning=ScriptClock::delay(28800);
    static constexpr int blue=warning+ScriptClock::delay(3600);
    static constexpr int cyan=blue+ScriptClock::delay(1800);
    static constexpr int red=cyan+ScriptClock::delay(900);
    static constexpr int expired=red+ScriptClock::delay(900);
    static constexpr int colorTime=ScriptClock::cycles(3);
    static constexpr int flashes=3*4*colorTime;
    static constexpr int floating=flashes+ScriptClock::cycles(1);
    static bool panel(int ticks){return ticks>=floating;}
    static int elevation(int ticks){
        if(!panel(ticks))return 0;
        int step=(ticks-floating)/ScriptClock::cycles(2);
        if(step<23)return step+1;
        // Desde la primera cima, bajar de 22 a 13 y volver de 14 a 23.
        int cycle=(step-23)%20;
        return cycle<10?22-cycle:4+cycle;
    }
    static std::array<Byte,16> palette(int air,int ticks){
        std::array<Byte,16> colors;
        std::copy_n(sea::diver.atlas.colors,colors.size(),colors.begin());
        if(air<blue)return colors;
        colors[4]=1;
        colors[12]=air<cyan?11:air<red?3:9;
        if(air<expired)return colors;
        static constexpr Byte cycle[]={3,11,3,9};
        if(ticks<flashes)colors[12]=cycle[(ticks/colorTime)%4];
        if(panel(ticks)){colors[4]=2;colors[12]=10;}
        return colors;
    }
    static void draw(Screen& screen,const Actor& player,int air,int ticks,bool talking){
        const auto& suit=sea::diver;
        if(air<blue){
            player.render(screen,0,255,0,talking,&suit);
            return;
        }
        auto colors=palette(air,ticks);
        if(air<expired){
            player.renderActions(screen,0,255,0,suit,0,colors.data(),talking);
            return;
        }
        // LS 205 reinicia la acción de reposo al cancelar la marcha.
        Actor diver{suit,player.pos,player.facing,{},5*(ticks/ScriptClock::cycles(1))};
        if(ticks>=flashes){
            diver.facing=Front;
            diver.pose=5;
            diver.tick=5*((ticks-flashes)/ScriptClock::cycles(1));
            if(panel(ticks)){
                // La acción 9 sustituye las capas 11 y 12. La capa 10 de la
                // acción 5 continúa un ciclo por delante durante la flotación.
                diver.pos.y-=elevation(ticks);
                diver.renderActions(screen,0,255,0,suit,0,colors.data(),false,9,0,{},true,
                                    Actor::OverlayTime::script(ticks-floating));
                return;
            }
        }
        diver.renderActions(screen,0,255,0,suit,0,colors.data());
    }
};
}
