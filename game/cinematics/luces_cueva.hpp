#pragma once
#include "engine/core/script_clock.hpp"
#include "game/cinematics/aldea.hpp"

namespace lookout::departure {
// SC 169 y 170 avanzan independientemente. LS 204 reinicia el segundo
// al cruzar el umbral con el centro de la cámara del pasillo.
struct CaveLighting {
    Location previous{};
    int slow=0,fast=-1,phase=0;
    static bool underground(Location l){
        return l==Location::HellHall||l==Location::Maze||l==Location::Cliff;
    }
    void step(Location room,int cameraCenter){
        bool entering=room!=previous;
        previous=room;
        if(room!=Location::HellHall&&room!=Location::Maze){
            slow=phase=0;fast=-1;return;
        }
        if(!entering&&++phase<isla::ScriptClock::cycles(1))return;
        phase=0;
        slow=entering?0:(slow+1)%6;
        if(room==Location::Maze||cameraCenter>304||
           (cameraCenter==304&&(entering||fast>=0)))
            fast=entering?0:(fast+1)%3;
        else fast=-1;
    }
    void apply(Color* colors)const{
        constexpr int ember[3][3]={{12,12,6},{6,12,12},{12,6,12}};
        constexpr int glow[3][3]={{4,4,12},{12,4,4},{4,12,4}};
        const auto& a=ember[slow/2];
        colors[3]=colors[a[0]];colors[2]=colors[a[1]];colors[10]=colors[a[2]];
        if(fast>=0){
            const auto& b=glow[fast];
            colors[1]=colors[b[0]];colors[9]=colors[b[1]];colors[11]=colors[b[2]];
        }
    }
    // El lienzo se reutiliza para el inventario y los menús. El cambio
    // temporal incluye al actor y se revierte incluso al salir por la escalera.
    struct Frame {
        Screen& screen;
        const Color* base;
        std::array<Color,256> colors;
        Frame(Screen& s,const CaveLighting& lights,bool enabled):screen(s),base(s.palette){
            if(enabled){
                std::copy_n(base,colors.size(),colors.begin());
                lights.apply(colors.data());
                screen.palette=colors.data();
            }
        }
        ~Frame(){screen.palette=base;}
        Frame(const Frame&)=delete;
        Frame& operator=(const Frame&)=delete;
    };
};
}
