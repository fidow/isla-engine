// Toma las semillas de una entrada real y vuelca lo que muestra RoomReveal.
#include "engine/graphics/room_reveal.hpp"
#include <iostream>

int main(){
    using namespace isla;
    Font font{};
    Screen screen(nullptr,{},font);
    ScriptRandom random;
    while(std::cin>>random.first>>random.second){
        RoomReveal reveal;
        reveal.next=RoomReveal::Style::Dissolve;
        reveal.begin(random);
        std::cout<<random.first<<' '<<random.second;
        for(auto n:reveal.offset)std::cout<<' '<<int(n);
        for(auto n:reveal.order)std::cout<<' '<<int(n);
        std::cout<<'\n';
        for(int i=0;i<RoomReveal::steps;++i){
            reveal.step();
            screen.pixels.fill(0xffffffffu);
            reveal.cover(screen,144);
            std::cout<<reveal.passes<<' ';
            for(int y=0;y<Screen::height;++y){
                for(int x=0;x<Screen::width;++x){
                    const auto pixel=screen.pixels[y*Screen::width+x];
                    if(y>=144){
                        if(pixel!=0xffffffffu)return 1;
                        continue;
                    }
                    const int top=(y&~3)*Screen::width+(x&~7);
                    if(pixel!=screen.pixels[top])return 2;
                    if(!(x%8)&&!(y%4))std::cout<<(pixel==0xffffffffu?'1':'0');
                }
            }
            std::cout<<'\n';
        }
        if(reveal.active())return 3;
    }
}
