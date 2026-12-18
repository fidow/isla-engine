// Compara con research/escalado.py. El barrido base emplea una celda sintética.
#include "engine/graphics/screen.hpp"
#include "recursos.hpp"
#include <cstdio>
#include <string_view>
#include <memory>

int main(int argc,char** argv){
    using namespace isla;
    std::array<Byte,10*11> source{};
    for(int y=0;y<11;++y)for(int x=0;x<10;++x)source[y*10+x]=(7*x+3*y)%16;
    std::array<Byte,320*144> mask{};
    for(int y=0;y<144;++y)for(int x=0;x<320;++x)
        mask[y*320+x]=((x+3*y)%7==0);
    Color palette[256]{};
    for(int i=0;i<256;++i)palette[i]=i;
    Font font{};
    auto screen=std::make_unique<Screen>(palette,Bitmap{320,144,mask.data()},font);
    // Firmas de research/escalado.py obtenidas con la rutina original.
    constexpr unsigned reference[]={0x580e0f5a,0x154a3897,0x8112a025,0xfc2575a8,
                                    0x4d817d04,0x673a7ae5,0x2b5bbf96,0x30e07a72};
    auto append=[&](unsigned& hash,int scale){
        for(unsigned pos=0;pos<320*144;++pos)if(auto p=screen->pixels[pos]){
            hash=(hash^pos)*16777619u;
            hash=(hash^p)*16777619u;
        }
        hash=(hash^scale)*16777619u;
    };
    int index=0;
    for(auto offset:{Point{-5,-8},Point{6,3}})for(bool flip:{false,true})for(int depth:{0,1}){
        unsigned hash=2166136261u;
        for(int scale=1;scale<=255;++scale){
            screen->pixels.fill(0);
            screen->draw({10,11,source.data()},{0,0,10,11,offset.x,offset.y},{160,72},flip,scale,0,depth);
            append(hash,scale);
        }
        std::printf("%08x\n",hash);
        if(hash!=reference[index++])return 1;
    }
    // El cotejo de recursos sin editar es opcional, para permitir nuevos trajes.
    if(argc==2&&std::string_view(argv[1])=="--polea"){
        // El índice de paleta 0 es negro opaco. Distinguirlo del fondo vacío.
        palette[0]=256;
        const auto& suit=lookout::shore::pulley;
        for(bool flip:{false,true}){
            unsigned hash=2166136261u;
            for(auto cell:suit.cells)for(int scale:{40,50,119,160,237,255}){
                screen->pixels.fill(0);
                screen->draw(suit.atlas,cell,{160,72},flip,scale,0,0);
                append(hash,scale);
            }
            std::printf("%08x\n",hash);
        }
    }
}
