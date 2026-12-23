// Compara el orden de cada bloque con el búfer VGA de research/barridos.py.
#include "engine/graphics/room_reveal.hpp"
#include <iostream>

int main(){
    using namespace isla;
    Font face{};
    Screen screen(nullptr,{},face);
    auto emit=[&](int h,bool opening){
        for(int y=0;y<Screen::height;++y){
            for(int x=0;x<Screen::width;++x){
                const auto color=screen.pixels[y*Screen::width+x];
                if(y>=h&&color!=0xffffffffu)return false;
                const bool changed=y<h&&(opening?color==0xffffffffu:color==0xff000000u);
                std::cout<<(changed?'1':'0');
            }
        }
        std::cout<<'\n';
        return true;
    };
    for(int h:{144,200}){
        for(int t=0;t<=RoomIris::ticks;++t){
            for(bool opening:{false,true}){
                screen.pixels.fill(0xffffffffu);
                RoomIris::cover(screen,h,t,opening);
                if(!emit(h,opening))return 1;
            }
        }
        ScriptRandom random;
        RoomReveal reveal;
        reveal.next=RoomReveal::Style::Dissolve;
        reveal.begin(random);
        for(int i=1;i<=RoomReveal::rows;++i){
            reveal.passes=i;
            screen.pixels.fill(0xffffffffu);
            reveal.cover(screen,h);
            if(!emit(h,true))return 2;
        }
    }
}
