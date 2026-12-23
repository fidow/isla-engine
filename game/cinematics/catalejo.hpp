#pragma once
#include "game/puzzles/grieta.hpp"

namespace lookout::departure {
// SC 154. El ángulo de la escultura determina el paisaje de ambas alturas.
struct Telescope {
    enum Stage { Idle, Approach, Raise, Tilt, Observe, Level, Lower };
    // SC 1 fija seis unidades de 60 Hz por cesión. El motor va a 30 Hz.
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int raiseTime=12*cycle+isla::ScriptClock::delay(60),tiltTime=5*cycle+isla::ScriptClock::delay(30);
    static constexpr int levelTime=5*cycle,lowerTime=11*cycle;
    Stage stage=Idle;
    int tick=0,angle=2;
    bool summitView=false,wreck=false;
    bool busy()const{return stage!=Idle;}
    bool tilted()const{return !summitView&&angle>=3&&angle<=5;}
    void enter(Stage next){stage=next;tick=0;}
    void start(Location l,Actor& hero,Dialogue& text,bool broken,bool /*flowing*/,
               int view,bool shipSunk){
        if(busy()||!text.empty()||(l!=Location::Summit&&l!=Location::Terrace))return;
        summitView=l==Location::Summit;
        angle=std::clamp(view,1,7);
        wreck=shipSunk;
        if(summitView){
            auto map=summit::scene.map;
            if(broken)for(size_t i=6;i<map.areas.size();++i)map.areas[i].flags|=128;
            hero.walk(map,summit::approach123);
        }else hero.walk(terrace::scene.map,terrace::approach248);
        enter(Approach);
    }
    void describe(Dialogue& text){
        auto say=[&](const char* key){CrackPuzzle::say(text,key);};
        switch(angle){
            case 1:say("scopeOcean");say(wreck?"scopeDebrisRight":"scopeShipRight");break;
            case 2:say(wreck?"scopeDebris":"scopeShip");break;
            case 3:say(wreck?"scopeDebrisLeft":"scopeShipLeft");say("scopeTreeRight");break;
            case 4:say("scopeTree");break;
            case 5:say("scopeJungleTree");break;
            case 6:say("scopeJungle");break;
            case 7:say("scopeLookout");break;
        }
        enter(Observe);
    }
    void skip(Actor& hero,Dialogue& text){
        if(!busy())return;
        hero.path.clear();
        text.clear();
        enter(Idle);
    }
    void step(Actor& hero,Dialogue& text){
        if(!busy())return;
        ++tick;
        switch(stage){
            case Approach:
                hero.step();
                if(hero.path.empty()){
                    hero.facing=(summitView||angle<=3)?Right:Left;
                    enter(Raise);
                }
                break;
            case Raise:
                if(tick>=raiseTime){
                    if(tilted()||summitView)enter(Tilt);
                    else describe(text);
                }
                break;
            case Tilt:if(tick>=tiltTime)describe(text);break;
            case Observe:if(text.empty())enter(tilted()||summitView?Level:Lower);break;
            case Level:if(tick>=levelTime)enter(Lower);break;
            case Lower:if(tick>=lowerTime)enter(Idle);break;
            case Idle:break;
        }
    }
    void draw(Screen& s,const Actor& hero)const{
        if(!busy())return;
        int scale=140;
        if(!summitView){
            const auto& room=terrace::scene;
            auto area=nearest(room.map,hero.pos).area;
            scale=room.actorScale(room.map.areas.at(area),hero.pos.y);
        }
        if(stage==Approach){hero.render(s,0,scale,false);return;}
        int pose=6,frame=11;
        // El traje 100 no contiene las acciones 10 y 11 de la cumbre.
        // Durante sus esperas se conserva el último cuadro de levantar el catalejo.
        if(stage==Raise)frame=std::min(tick/cycle,11);
        else if(stage==Lower){pose=7;frame=tick/cycle;}
        else if(tilted()){
            pose=stage==Level?9:8;
            frame=stage==Observe?4:std::min(tick/cycle,4);
        }
        Actor{spyglassActor,hero.pos,hero.facing,{},frame*5,pose}.render(s,0,scale,false);
    }
};
}
