#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout {
// SC 3. Las órdenes especiales del loro y la distancia tienen respuesta propia.
inline void refusal(Dialogue& pages,const char* key){
    for(const auto& line:replies::lines.at(key))pages.say(Voice::Player,line);
}
inline void refusal(Dialogue& pages,Verb verb){
    using enum Verb;
    switch(verb){
        case Walk:return;
        case Look:return refusal(pages,"look");
        case Open:return refusal(pages,"open");
        case Push:case Pull:return refusal(pages,"move");
        case Take:return refusal(pages,"take");
        default:return refusal(pages,"other");
    }
}
}
