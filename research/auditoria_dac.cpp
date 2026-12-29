// Comprueba la salida ARGB frente a niveles observados en el vídeo de la copia.
#include "engine/graphics/video_vga.hpp"
#include <cstdint>
#include <memory>
#include <iostream>

int main(){
    using namespace isla;
    auto video=std::make_unique<VideoVga>();
    auto input=std::make_unique<decltype(video->output)>();
    for(unsigned i=0;i<input->size();++i)
        (*input)[i]=(i*16777619u)^0x90abcde3u;
    auto original=std::make_unique<decltype(video->output)>(*input);
    const auto* output=video->present(*input);
    if(*input!=*original)return 1;
    for(unsigned i=0;i<input->size();++i){
        auto x=(*input)[i];
        auto y=output[i];
        if((x>>24)!=(y>>24)||displayVga(y)!=y)return 2;
        for(int shift=0;shift<24;shift+=8){
            const auto code=(x>>shift&255)/4;
            if((y>>shift&255)!=4*code+code/16)return 3;
        }
    }
    const auto test=[](unsigned x){return displayVga(0xff000000u|x*0x010101u);};
    for(unsigned x=0;x<256;++x){
        if((test(x)&0xffffff)!=0x010101u*(test(x)&255))return 4;
        std::cout<<(test(x)&255)<<" ";
    }
    std::cout<<"\n";
}
