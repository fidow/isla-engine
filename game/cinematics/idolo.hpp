#pragma once
#include "game/rooms/carcel.hpp"
#include "game/rooms/mansion.hpp"
#include "game/cinematics/ruidos.hpp"

namespace lookout::estate {
struct Theft {
    enum class Beat { Return, Dive, Pan, Order, Cheer, Break, Land, Noise };
    struct Part {Beat beat;int ticks;const char* command;int camera;};
    using enum Beat;
    static constexpr Part sequence[]={
        {Return,56,"fileReady",150},{Dive,20,"",150},{Noise,60,"",150},{Pan,0,"",160},
        {Order,112,"shred",160},{Order,112,"clown",160},{Cheer,55,"cheer",160},
        {Pan,0,"",210},{Order,112,"fire",210},{Pan,0,"",260},
        {Order,112,"hooves",260},{Noise,30,"",260},{Order,112,"lock",260},
        {Order,80,"take",260},{Pan,0,"",320},{Noise,90,"",320},{Break,44,"",320},{Land,1,"",320}
    };
    OfficeEffects fx;
    int index=-1,tick=0;
    bool active()const{return index>=0;}
    void start(){index=tick=0;fx=OfficeEffects{};}
    void finish(jail::Prison& prison,Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects){
        fx.stop(effects,true);
        index=-1;
        prison.idol=true;
        prison.file=false;
        yard.open=false;
        yard.showLoot=false;
        hero.pos=nearest(foyer::damaged,{460,120}).point;
        hero.facing=Front;
        hero.path.clear();
        screen.camera=320;
    }
    void step(jail::Prison& prison,Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects){
        auto cue=sequence[index];
        if(cue.beat==Land){finish(prison,yard,hero,screen,effects);return;}
        if(cue.beat==Pan){
            for(int i=0;i<2;++i){
                fx.step(screen.camera,effects);
                if(fx.pan(++tick,cue.camera,screen.camera,effects)){tick=0;++index;break;}
            }
            return;
        }
        if(cue.beat==Noise){
            if(cue.camera==320&&!tick)yard.open=false;
            if(tick==(cue.camera==150?30:0))fx.start();
            if(cue.camera==320&&tick==60)fx.stop(effects);
            fx.step(screen.camera,effects);
            fx.step(screen.camera,effects);
            if(cue.camera==260&&tick+1==cue.ticks)fx.stop(effects);
        }
        screen.camera+=std::clamp(cue.camera-screen.camera,-3,3);
        if(++tick>=cue.ticks){tick=0;++index;}
    }
    void draw(Screen& screen,const Actor& hero)const{
        auto cue=sequence[index];
        switch(cue.beat){
        case Return:
            hero.render(screen,0,255,false,true);
            screen.speech(jail::lines.at(cue.command).front(),hero.pos.x-screen.camera,62,15);
            break;
        case Dive:{
            Actor a{foyer::fall,{280,116},Front,{}};
            a.pose=7;a.tick=tick*3;a.render(screen,0,255,false);
            break;
        }
        case Order:{
            auto& parts=jail::lines.at(cue.command);
            std::u32string title=parts.front();
            for(size_t i=1;i<parts.size()&&tick>=32*int(i);++i)title+=U" "+parts[i];
            screen.speech(title,160,148,tick>=cue.ticks-15?11:14);
            break;
        }
        case Cheer:screen.speech(jail::lines.at(cue.command).front(),160,50,4);break;
        case Break:{
            screen.tile(foyer::img887,{544,16},0);
            Actor a{foyer::windowJump,{547,28},Front,{}};
            a.pose=tick<34?6:7;a.tick=(tick<34?tick:tick-34)*3;
            a.render(screen,0,255,false);
            break;
        }
        default:break;
        }
    }
};
}
