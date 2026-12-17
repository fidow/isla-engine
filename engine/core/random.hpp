#pragma once
#include <cstdint>

namespace isla {
// Dos registros de 32 bits avanzan a ritmos distintos antes de cada sorteo.
struct ScriptRandom {
    std::uint32_t first=0xa943de35u,second=0x37a9ed27u;
    static std::uint32_t advance(std::uint32_t word,int steps){
        while(steps--){
            auto bit=((word>>29)^(word>>30))&1u;
            word=(word<<1)|bit;
        }
        return word;
    }
    // El intérprete recibe el máximo inclusivo. El motor usa el número de opciones.
    int operator()(int count){
        first=advance(first,8);second=advance(second,13);
        auto sample=(first+second)&0xffffu;
        return int((std::uint64_t(sample)*count)>>16);
    }
    bool operator==(const ScriptRandom&)const=default;
};
}
