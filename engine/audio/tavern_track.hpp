#pragma once
#include "engine/audio/music.hpp"
#include "engine/core/inflate.hpp"
#include <cstdint>
#include <cstring>
#include <vector>

namespace isla::audio {
// El primer bloque de isla.hd contiene una vuelta estéreo sin la pausa de
// entrada. El juego conserva el reloj, las pausas y los cambios de escena.
struct TavernTrack {
    const Score* score=nullptr;
    std::vector<std::int16_t> pcm;

    bool load(std::span<const unsigned char>& data,const Score& original){
        if(data.size()<16||std::memcmp(data.data(),"ISLABND1",8)!=0)return false;
        auto get32=[&](size_t pos){
            return unsigned(data[pos])|(unsigned(data[pos+1])<<8)|
                   (unsigned(data[pos+2])<<16)|(unsigned(data[pos+3])<<24);
        };
        const size_t frames=get32(8),size=get32(12);
        // Redondear el periodo medio, sin acumular el redondeo de la
        // interrupción que corresponde a la primera vuelta de la partitura.
        const auto divisor=1193182LL*original.tempo;
        const auto duration=original.period*256LL*2521*sampleRate;
        if(!original.loop||divisor<=0||!frames||frames>60*sampleRate||
           frames!=size_t((duration+divisor/2)/divisor)||size>data.size()-16)return false;
        std::vector<unsigned char> planes(4*frames);
        if(!inflatePixels(data.subspan(16,size),planes))return false;
        // Deshacer la predicción de tools/detalle.py en cada canal, en
        // aritmética modular. El paquete siempre usa orden little endian.
        std::vector<std::int16_t> decoded(2*frames);
        for(size_t c=0;c<2;++c){
            std::uint16_t second=0,first=0,value=0;
            const auto* low=planes.data()+2*c*frames;
            const auto* high=low+frames;
            for(size_t i=0;i<frames;++i){
                second+=low[i]|(high[i]<<8);
                first+=second;
                value+=first;
                decoded[2*i+c]=static_cast<std::int16_t>(value);
            }
        }
        pcm.swap(decoded);
        score=&original;
        data=data.subspan(16+size);
        return true;
    }
};
}
