#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"

namespace lookout::prologue {
// SC 149. Los tiempos se cuentan desde el inicio del tema 110 a 30 Hz.
inline void drawBackdrop(Screen& s,int tick,int islandTick,int titleTick,bool reduceFlashes=false){
    s.palette=scene.colors;
    s.mask=scene.mask;
    if(tick<cameraAt){
        s.camera=0;
        s.background({},0);
        return;
    }

    // setCameraAt indica el centro de la pantalla en la sala de 640 píxeles.
    s.camera=tick<islandTick?320:0;
    s.background(scene.background,0);
    if(tick<islandTick){
        if(reduceFlashes||tick<logoAt)return;
        // LS 204. Var[294] recorre el logo de diez en diez. Cada ciclo
        // dura cinco unidades a 60 Hz hasta que terminan los once LS 203.
        constexpr Point stars[]={{354,67},{393,67},{374,116},{389,116},{415,77},
                                 {446,103},{478,78},{511,111},{529,67},{561,125},{591,67}};
        const int cycle=(tick-logoAt)*2/5;
        for(Point p:stars){
            // LS 203 empieza cuando Var[294] supera la X del destello.
            const int first=(p.x-320)/10+1;
            const int age=cycle-first;
            if(age>=0&&age<18)
                Actor{shine,p,Front,{},age*5,2}.render(s,0,255,0);
        }
        return;
    }

    // SC 149, 0190. La máscara local de OC 113 también tapa las nubes.
    if(tick>=titleTick)s.tile(img113,{48,24},0);
    if(s.mode4)return; // SC 149, 00F7: en este modo no arranca LS 202.
    // LS 202. Tras LS 204 se restauran seis unidades por ciclo. Los
    // actores 7 a 9 avanzan un píxel cada tres ciclos detrás de la isla.
    const int drift=(tick-islandTick)/9;
    for(int i=0;i<3;++i)
        Actor{clouds,{123+120*i-drift,84},Front,{},0,4+i}.render(s,0,255,1);
}
}
