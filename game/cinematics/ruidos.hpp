#pragma once
#include "engine/animation/room_walk.hpp"
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/graphics/camera.hpp"
#include "game/rooms/isla.hpp"
#include "engine/audio/effects.hpp"

namespace lookout::estate {
// Sala 53. Los ruidos (LS 208) continúan aunque LS 210 o LS 219 oculten al actor 12.
struct OfficeEffects {
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1);
    static constexpr int pause=Clock::delay(60);
    bool running=false,noisy=false,special=false;
    int pose=0,ticks=0,sound=0;
    Point pos{};
    int gap=0,age=0,soundTicks=0;
    int panWait=0;
    // LS 220 espera el fin de la cámara y ejecuta dos delay(60).
    bool pan(int elapsed,int target,int& camera,audio::Effects& effects){
        if(elapsed==1){
            panWait=0;
            camera=camera/8*8;
        }
        if(elapsed<pause)return false;
        if(elapsed==pause)start();
        if(!panWait){
            if(!isla::FollowCamera::pan(camera,target,elapsed-pause))return false;
            panWait=elapsed;
        }
        if(elapsed-panWait==pause)stop(effects);
        return elapsed-panWait>=2*pause;
    }
    bool resume=false;
    isla::ScriptRandom rolls;
    struct Noise {int id;const audio::Effect* effect;};
    static constexpr Noise noises[]={
        {24,&sounds::effect0024},{25,&sounds::effect0025},{13,&sounds::effect0013},
        {8,&sounds::effect0008},{33,&sounds::effect0033},{34,&sounds::effect0034},
        {11,&sounds::effect0011},{26,&sounds::effect0026},{27,&sounds::effect0027}
    };
    const audio::Effect* playing=nullptr;
    int random(int limit){
        return rolls(limit+1);
    }
    void hide(){
        running=special=resume=false;
        pose=ticks=age=gap=0;
    }
    void start(){
        hide();
        running=noisy=true;
    }
    void stop(audio::Effects& effects,bool skip=false){
        hide();
        noisy=false;
        sound=soundTicks=0;
        playing=nullptr;
        if(skip){
            for(auto noise:noises)effects.stop(*noise.effect);
            return;
        }
        effects.stop(sounds::effect0027);
        effects.stop(sounds::effect0011);
        effects.stop(sounds::effect0026);
    }
    void burst(int action,int camera){
        resume=running||resume;
        running=false;
        special=true;
        pose=action;
        age=0;
        ticks=Clock::delay(20+random(20));
        gap=pause;
        pos={camera+120+random(80),201-(101+random(40))};
    }
    void play(Noise noise,audio::Effects& effects){
        sound=noise.id;
        playing=noise.effect;
        effects.play(*playing);
    }
    void stepSound(audio::Effects& effects){
        if(soundTicks>0&&--soundTicks)return;
        if(sound==11){
            // LS 208 emite el golpe tras delay(30), aunque el silbido continúe.
            play(noises[5],effects);soundTicks=cycle;
            return;
        }
        if(playing){
            if(sound==26||sound==27)effects.stop(*playing);
            else if(effects.playing(*playing)){soundTicks=cycle;return;}
            playing=nullptr;
            sound=0;
            soundTicks=Clock::delay(random(20));
            return;
        }
        play(noises[random(8)],effects);
        if(sound==11){
            // LS 208 calcula Local[1] antes del retardo fijo, sin leerlo.
            random(60);
            soundTicks=Clock::delay(30);
        }else if(sound==26||sound==27)soundTicks=Clock::delay(30+random(30));
        else soundTicks=cycle;
    }
    void step(int camera,audio::Effects& effects){
        if(noisy)stepSound(effects);
        if(!running&&!special)return;
        if(ticks>0&&--ticks){++age;return;}
        if(pose){
            pose=0;
            ticks=gap;
            return;
        }
        if(special){
            special=false;
            if(!resume)return;
            start();
        }
        // LS 207. La posición Y original es 201 menos la elevación del traje.
        pose=6+random(8);
        age=0;
        ticks=Clock::delay(20+random(20));
        gap=Clock::delay(30+random(30));
        pos={std::max(160,camera+80+random(160)),201-(111+random(80))};
    }
    void draw(Screen& screen)const{
        if(!pose)return;
        Actor mark{foyer::burst,pos,Front,{},5*(age/cycle),pose};
        // LS 207 y 219 comparten el traje 89 del actor 12.
        mark.renderMode4(screen,{{1,3},{9,3},{4,5},{12,5}},0,255,0);
    }
};

// LS 218. SC 12 muestra verbo, objeto con preposición y complemento.
// Cada sorteo ocurre al escribir la parte correspondiente de la orden.
struct OfficeOrder {
    int part=0,left=0;
    bool step(OfficeEffects& fx,int count){
        if(left&&--left)return false;
        if(part==count+1)return true;
        left=++part>count?isla::ScriptClock::delay(30):isla::ScriptClock::delay(50+fx.random(30));
        return false;
    }
    void draw(Screen& screen,const std::vector<std::u32string>& words)const{
        int count=int(words.size());
        std::u32string title=words[0];
        if(part>=2)title+=U" "+words[1];
        if(count>2&&part>=2){
            auto end=part==2?words[2].find(U' '):std::u32string::npos;
            title+=U" "+words[2].substr(0,end);
        }
        screen.label(title,{160-(screen.textWidth(title)+1)/2,144},part>count?11:3);
    }
};

// LS 203, 204, 205, 206, 213 y 216 alternan tramos libres con tramos
// sobre el suelo del vestíbulo. Este último cambia al romperse la pared.
struct OfficeWalk {
    Actor actor{guybrush,{170,97},Right,{}};
    isla::RoomWalk path;
    isla::WalkCycle straight;
    bool direct=false;
    void put(Point p,Direction face){
        actor.pos=p;actor.facing=face;actor.pose=actor.tick=0;
        actor.path.clear();actor.walkFrame=-1;actor.pausedLayers=0;actor.gesture={};
        path={};straight={};
        direct=true;
    }
    void cross(Point p){
        direct=true;
        straight={};
        actor.path={p};
        actor.walkFrame=-1;
    }
    void walk(const Room& room,Point p,int face=-1){
        direct=false;
        path.reset(actor,room);
        path.go(actor,room,p,face);
    }
    bool advance(const Room& room){
        if(!direct)path.step(actor,room);
        else straight.stepScaled(actor,[]{return 255;});
        return !path.moving(actor);
    }
    void draw(Screen& screen,const Room& room,bool talking=false,const Costume* alternate=nullptr)const{
        int depth=0,scale=255;
        if(!direct){
            const auto& zone=room.map.areas.at(path.area(actor,room));
            depth=zone.depth;scale=room.actorScale(zone,actor.pos.y);
        }
        actor.render(screen,0,scale,depth,talking,alternate);
    }
};
}
