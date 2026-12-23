// Sonda para research/luz_entrada.py. Recibe tramas indexadas y paleta.
#include "engine/graphics/screen.hpp"
#include <iostream>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

using namespace isla;
int main(){
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    std::cin.tie(nullptr);
    std::array<Color,256> palette{};
    std::array<Byte,768> channels{};
    std::array<Byte,64000> pixels{};
    Font font{};
    Screen s(palette.data(),{},font);
    auto read=[](auto& data,size_t n){return bool(std::cin.read(reinterpret_cast<char*>(data.data()),n));};
    int height;
    while((height=std::cin.get())!=EOF){
        if(!height||height>200||!read(channels,768)||!read(pixels,320*height))return 2;
        for(int i=0;i<256;++i)palette[i]=0xff000000u|(channels[3*i]<<16)|(channels[3*i+1]<<8)|channels[3*i+2];
        Bitmap bg{320,height,pixels.data()};
        s.lights=0;
        s.background(bg,0);
        for(int i=0;i<320*height;++i)if(s.pixels[i]!=palette[0])return 3;
        s.resetLights();
        if(s.lights!=11)return 4;
        s.background(bg,0);
        std::cout.write(reinterpret_cast<const char*>(s.pixels.data()),4*320*height);
    }
}
