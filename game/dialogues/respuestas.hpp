#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout {
// SC 3. Las órdenes especiales del loro y la distancia tienen respuesta propia.
inline void refusal(Dialogue& pages,const char* key){
    const auto& lines=replies::lines.at(key);
    // SC 3 termina sin esperar al lector. «dark» pertenece a SC 2.
    if(std::string_view(key)!="dark"&&lines.size()==1&&!pages.blocksInput())
        pages.sayInterruptible(Voice::Player,lines.front());
    else for(const auto& line:lines)pages.say(Voice::Player,line);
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
