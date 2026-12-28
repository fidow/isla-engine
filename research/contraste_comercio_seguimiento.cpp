// SC 64 en el bosque, subida por el fondo y apertura del paso hacia Carla.
#include "game/partida.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    for(const auto& leg:store::Trail::legs){
        store::Trail guide;
        guide.start();
        while(guide.room()!=leg.room)guide.nextLeg();
        int ticks=0;
        while(guide.room()&&ticks<2000){
            guide.step(30,{});
            ++ticks;
        }
        std::cout<<leg.room<<' '<<ticks<<'\n';
    }
    for(int room:{218,215,217}){
        store::Trail guide;
        woods::State forest;
        guide.start();
        while(guide.room()!=room)guide.nextLeg();
        const auto& scene=*findRoom(room,forest);
        std::array<Color,256> indices{};
        for(int i=0;i<256;++i)indices[i]=i;
        Screen screen(indices.data(),scene.mask,font,prologue::smallFont,prologue::smallHeight);
        for(int tick=1;tick<=300&&guide.room()==room;++tick){
            guide.step(room,forest);
            if(!guide.departing)continue;
            screen.pixels.fill(127);
            guide.draw(screen,scene,room);
            std::cout<<room<<' '<<tick<<' '<<guide.departing;
            for(int p=0;p<320*144;++p)if(screen.pixels[p]!=127)
                std::cout<<' '<<p<<' '<<screen.pixels[p];
            std::cout<<'\n';
        }
    }
    for(bool music:{false,true}){
        auto scene=std::make_unique<Coast>();
        scene->key('v');
        scene->location=Location(209);
        scene->hero.pos={111,125};
        scene->hero.path.clear();
        scene->shop.away=true;
        scene->trail.start();
        scene->trail.index=10;
        scene->trail.music=music;
        for(int tick=0;tick<200&&!scene->signTicks;++tick)scene->step();
        if(!scene->signTicks)return 1;
        for(int tick=0;tick<=84;++tick){
            if(tick)scene->step();
            const auto& actor=scene->trail.guide;
            std::cout<<"209 "<<tick<<' '<<music<<' '<<scene->forest.ravineOpen<<' '
                     <<actor.pos.x<<' '<<actor.pos.y<<' '<<actor.facing<<'\n';
        }
    }
}
