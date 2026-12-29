#pragma once
#include "game/rooms/isla.hpp"

namespace lookout {
// SC 46 elige una de cinco series de acciones en el traje 18.
// SC 50, 51 y 52 modifican las entradas locales de la paleta de cada actor.
inline std::array<Byte,16> passerPalette(const Actor& actor,int variant,int shirt,int trousers,int hair){
    constexpr Byte shirts[]={240,240,240,240,240,226,226,226,226,226,236,210,245,240,255};
    constexpr Byte fabric[][3]={{244,245,246},{235,236,238},{230,232,231},{252,253,254}};
    std::array<Byte,16> colors;
    std::copy_n(actor.costume.atlas.colors,colors.size(),colors.begin());
    // BCF4–BD05. Un 255 en la tabla del actor deja el color del traje.
    if(shirts[shirt]!=255)colors[14]=shirts[shirt];
    colors[9]=fabric[trousers][0];
    colors[10]=fabric[trousers][1];
    colors[8]=fabric[trousers][2];
    if(variant!=0){
        colors[13]=colors[6]=Byte(224+hair);
        colors[5]=246;
    }
    return colors;
}
inline void drawPasser(Screen& screen,const Actor& actor,int variant,int shirt,
                       int trousers,int hair,int scale,int depth){
    auto colors=passerPalette(actor,variant,shirt,trousers,hair);
    actor.renderActions(screen,0,scale,depth,actor.costume,variant*5,colors.data());
}
}
