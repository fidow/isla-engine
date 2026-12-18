#pragma once
#include "engine/core/random.hpp"
#include <string>
#include <string_view>

namespace lookout {
// SC 141 modifica las posiciones de la cadena 30 antes de retirar los @.
// El vigía y el sheriff reutilizan la misma cadena durante toda la frase.
inline std::u32string mistakenName(auto&& choose){
    std::u32string name=U"Threepwood";
    name[5]=U"bdfkmntz"[choose(8)];
    switch(choose(6)){
    case 1:name[3]=name[4]=U'o';break;
    case 2:name[3]=U'a';name[4]=U'@';break;
    case 3:name[3]=U'u';name[4]=U'@';break;
    case 4:name[5]=U'@';break;
    case 5:name.replace(2,4,U"ump@");break;
    }
    switch(choose(4)){
    case 1:name[8]=U'r';break;
    case 2:name.replace(7,2,U"al");break;
    case 3:name.replace(7,2,U"in");break;
    }
    if(!choose(4))name[9]=U'k';
    std::erase(name,U'@');
    return name;
}

inline void insertSurname(std::u32string& text,std::u32string_view marker,std::u32string_view name){
    for(auto at=text.find(marker);at!=text.npos;at=text.find(marker,at+name.size()))
        text.replace(at,marker.size(),name);
}
}
