#pragma once
#include "engine/core/types.hpp"
#include <array>
#include <cstddef>

namespace isla {
// El DAC de VGA recibe los seis bits altos de cada canal. Para presentar
// la misma intensidad de la captura de referencia, se repiten sus dos bits
// más altos en los dos bajos. Se conserva el alfa de la textura ARGB.
constexpr Color displayVga(Color pixel){
    return (pixel&0xfffcfcfcu)|((pixel>>6)&0x00030303u);
}

struct VideoVga {
    std::array<Color,320*200> output{};
    const Color* present(const std::array<Color,320*200>& source){
        for(std::size_t i=0;i<source.size();++i)output[i]=displayVga(source[i]);
        return output.data();
    }
};
}
