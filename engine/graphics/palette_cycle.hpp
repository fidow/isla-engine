#pragma once
#include "engine/core/types.hpp"

namespace isla {
// CC, 177A4 y 177FE. Cada ciclo adelanta el primer color del intervalo.
// Las entradas siguientes recorren la paleta hacia atrás, con repetición.
template<int First,int Last>
inline void paletteCycle(Color* colors,int cursor){
    static_assert(First>0&&First<=Last&&Last<256);
    constexpr int size=Last-First+1;
    std::array<Color,size> source;
    std::copy_n(colors+First,size,source.begin());
    for(int i=0;i<size;++i)colors[First+i]=source[(cursor+size-i)%size];
}
}
