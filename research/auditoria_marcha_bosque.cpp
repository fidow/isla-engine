// R141. Dibujar sobre los decorados la marcha de SC 64 en seis claros de LF 58.
#include "game/partida.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    for(int room:{218,215,203,202,205,217}){
        store::Trail guide;
        woods::State forest;
        guide.start();
        while(guide.room()!=room)guide.nextLeg();
        const auto& scene=*findRoom(room,forest);
        Screen screen(scene.colors,scene.mask,font,prologue::smallFont,prologue::smallHeight);
        Screen actor(scene.colors,{320,144,nullptr},font,prologue::smallFont,prologue::smallHeight);
        screen.background(scene.background,0);
        for(auto& layer:forest.get(room).layers)screen.tile(layer.image,layer.pos,0);
        auto background=screen.pixels;
        for(int tick=1;tick<=300&&guide.room()==room;++tick){
            guide.step(room,forest);
            if(tick%3||guide.room()!=room||guide.departing)continue;
            const auto& a=guide.guide;
            screen.pixels=background;
            guide.draw(screen,scene,room);
            // Delimitar la caja antes de aplicar las máscaras de los objetos.
            // Así se incluyen las últimas poses ya ocultas en la franja derecha.
            actor.pixels.fill(0);
            guide.draw(actor,scene,room);
            int l=320,t=144,r=-1,b=-1;
            for(int i=0;i<320*144;++i)if(actor.pixels[i]){
                l=std::min(l,i%320);r=std::max(r,i%320);
                t=std::min(t,i/320);b=std::max(b,i/320);
            }
            std::cout<<room<<' '<<tick<<' '<<a.pos.x<<' '<<a.pos.y<<' '
                     <<a.facing<<' '<<a.walkFrame<<' '<<l<<' '<<t<<' '<<r<<' '<<b<<' ';
            constexpr char hex[]="0123456789abcdef";
            for(int y=t;y<=b;++y)for(int x=l;x<=r;++x){
                auto color=screen.pixels[y*320+x]&0x00fcfcfc;
                for(int i=20;i>=0;i-=4)std::cout<<hex[(color>>i)&15];
            }
            std::cout<<'\n';
        }
    }
}
