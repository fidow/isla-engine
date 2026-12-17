#pragma once
#include "recursos.hpp"
#include "engine/core/random.hpp"

namespace lookout::duel {
// SC 98. Los dos actores superponen la acción de la espada a la del cuerpo.
struct Swordplay {
    struct Exchange {int feet,blade,opponent,parry;};
    isla::ScriptRandom random;
    // SC 98 conserva los pesos de las cinco variantes del segundo ataque.
    Exchange exchange(int move){return exchange(move,random);}
    static Exchange exchange(int move,isla::ScriptRandom& random){
        constexpr int parries[]={15,14,16,15,16};
        switch(move){
        case 1:return {6,14,7,parries[random(3)]};
        case 2:return {6,16,10,parries[random(5)]};
        case 3:return {11,16,11,15};
        case 4:return {11,14,8,15+random(2)};
        case 5:return {6,17,7+random(2),17};
        case 6:return {11,17,7+random(2),17};
        case 7:return {6,random(2)?14:16,7,15};
        default:return {6,16,7,13};
        }
    }
    void strike(audio::Effects& effects){strike(effects,random(4));}
    static void strike(audio::Effects& effects,int sound){
        const audio::Effect* hits[]={&sounds::effect0038,&sounds::effect0039,&sounds::effect0040,&sounds::effect0041};
        effects.play(*hits[sound]);
    }
};
}
