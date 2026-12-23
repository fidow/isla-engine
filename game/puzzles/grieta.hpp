#pragma once
#include "game/rooms/isla.hpp"
#include "engine/navigation/grid.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::departure {
inline const WalkMap coastWater=[]{
    auto map=jungle::scene.map;
    for(int i=0;i<int(map.areas.size());++i){
        if(i<9)map.areas[i].flags|=128;
        else map.areas[i].flags&=~128;
    }
    return map;
}();

struct CrackPuzzle {
    enum Phase { Idle, Approach, Tie, Descend, Ascend, TryBranch, FirstLook };
    Phase phase=Idle;
    Point entrance=nearest(jungle::scene.map,jungle::approach32).point,goal{};
    int level=0,destination=0,frame=0,target=0;
    // Un bit por cuerda para distinguir el objeto 582 del 842.
    int held=0,first=0,second=0,selected=0;
    bool oars=false,equipped=false,rowing=false,boarding=false;
    bool mode4=false,visited=false;
    Verb order=Verb::Walk;
    void row(Actor& hero,Point p)const{
        static const MapGrid water(coastWater,320,200);
        hero.path=water.path(hero.pos,nearest(coastWater,p).point);
    }
    bool busy()const{return phase!=Idle||boarding;}
    bool gear()const{return held||oars;}
    int acquired()const{return held|first|second;}
    static int floorOf(int area){return area<5?0:area-4;}
    static const WalkMap& floorMap(int floor){
        static const auto maps=[]{
            std::array<WalkMap,3> result;
            for(int n=0;n<3;++n){
                result[n]=crack::scene.map;
                for(int i=0;i<7;++i)result[n].areas[i].flags=floorOf(i)==n?18:128;
            }
            return result;
        }();
        return maps.at(floor);
    }
    static void say(Dialogue& text,const char* key){
        for(auto& line:lines.at(key))text.say(Voice::Player,line);
    }
    void enter(Actor& hero,bool globalMode4=false){
        entrance=hero.pos;
        level=destination=target=selected=frame=0;
        order=Verb::Walk;
        phase=Idle;
        if((mode4||globalMode4)&&!visited){
            visited=true;
            phase=FirstLook;
        }
        hero.path.clear();
        hero.pos=nearest(floorMap(0),crack::approach252).point;
        hero.facing=Front;
    }
    const Hotspot* hit(Point p)const{
        for(auto& obj:crack::scene.objects){
            if(!obj.contains(p))continue;
            if(obj.id==253&&(oars||equipped))continue;
            if(obj.id==256&&first)continue;
            if(obj.id==257&&second)continue;
            if(obj.id==161||obj.id==252||obj.id==253||obj.id==256||obj.id==257)return &obj;
        }
        return nullptr;
    }
    void walk(Actor& hero){
        Point point=goal;
        if(level<destination)point=level==0?crack::approach254:crack::approach255;
        if(level>destination)point=level==2?crack::approach259:crack::approach258;
        hero.walk(floorMap(level),point);
        phase=Approach;
    }
    void click(Point p,bool secondary,Actor& hero,Actions& actions){
        if(busy())return;
        if(int button=Actions::hit(p);button>=0){actions.selected=verbs[button].verb;selected=0;return;}
        if(p.y>=144)return;
        auto obj=hit(p);
        order=actions.selected;actions.selected=Verb::Walk;
        target=obj?obj->id:0;
        if(secondary){selected=0;order=target&&target!=252?Verb::Look:Verb::Walk;}
        goal=obj?obj->approach:p;
        destination=floorOf(nearest(crack::scene.map,goal).area);
        if(target==252||target==161||target==256)destination=0;
        if(target==257)destination=1;
        if(target==253)destination=2;
        if(!obj&&order==Verb::Walk&&level==2&&(p.x<104||p.x>=192)&&p.y<80){
            destination=2;target=73;
        }
        walk(hero);
    }
    bool step(Actor& hero,Dialogue& text){
        ++frame;hero.step(8,2);
        if(phase==Idle)return false;
        if(phase==FirstLook){
            phase=Idle;
            say(text,"crackFirst");
            return false;
        }
        if(phase==TryBranch){
            if(text.empty()){target=256;goal=crack::approach256;walk(hero);}
            return false;
        }
        if(phase==Tie){
            if(frame==isla::ScriptClock::cycles(23)){
                (level?second:first)=selected;
                held&=~selected;selected=0;
                hero.pose=7;hero.tick=0;
            }
            if(frame>=isla::ScriptClock::cycles(40)){hero.pose=0;phase=Idle;}
            return false;
        }
        if(phase==Ascend||phase==Descend){
            bool down=phase==Descend;
            if(frame==isla::ScriptClock::cycles(5)){
                if(!down){
                    hero.pos=level==2?crack::approach255:crack::approach254;
                    --level;hero.pos=nearest(floorMap(level),hero.pos).point;
                }
                hero.facing=Front;hero.pose=down?9:11;hero.tick=0;
            }
            if(frame==isla::ScriptClock::cycles(down?23:22)){
                if(down){++level;hero.pos=nearest(floorMap(level),level==1?Point{127,89}:Point{146,63}).point;}
                hero.pose=10;hero.tick=0;
            }
            if(frame>=isla::ScriptClock::cycles(down?30:29)){hero.pose=0;walk(hero);}
            return false;
        }
        if(!hero.path.empty())return false;
        phase=Idle;
        if(level!=destination){
            bool down=destination>level;
            if(down&&!(level?second:first)){
                if(target==253&&selected)say(text,"crackLoop");
                else if(target==253&&order==Verb::Look)say(text,"crack253");
                else if(target)say(text,"crackReach");
                selected=0;return false;
            }
            phase=down?Descend:Ascend;
            frame=hero.tick=0;hero.pose=8;hero.facing=Back;
            return false;
        }
        hero.facing=Back;
        if(target==252&&order==Verb::Walk){
            // EX 18. Las restricciones de LS 200 solo afectan a las copias de floorMap.
            level=destination=target=selected=frame=0;
            goal={};order=Verb::Walk;
            hero.pos=entrance;hero.facing=Front;return true;
        }
        if(target==73)say(text,"crack73");
        if(order==Verb::Look){
            if(target==161)say(text,"crack161");
            if(target==253)say(text,"crack253");
            if(target==256)say(text,"crack256");
            if(target==257)say(text,"crack257");
        }
        if(target==253&&order==Verb::Take)oars=true;
        if(order==Verb::Use&&(held&selected)){
            if(target==161){
                say(text,"crackShort");
                if(!first){say(text,"crackTry");phase=TryBranch;return false;}
            }
            if(target==253)say(text,"crackLoop");
            if((target==256&&!first)||(target==257&&!second)){
                phase=Tie;frame=hero.tick=0;hero.pose=6;return false;
            }
        }
        selected=0;return false;
    }
    void draw(Screen& s,const Actor& hero,const Actions& actions,const Dialogue& text)const{
        s.background(crack::scene.background,0,mode4);
        if(first)s.tile(crack::img254,{104,80},0);
        if(second)s.tile(crack::img255,{136,64},0);
        if(oars||equipped)s.tile(crack::img253,{176,48},0);
        int scale=crack::scene.map.areas.at(level?level+4:0).scale;
        if(phase==Tie||phase==Descend||phase==Ascend){
            Actor moving=hero;
            moving.tick=5*(hero.tick/isla::ScriptClock::cycles(1));
            moving.render(s,0,scale,level==2,false,&climber);
        }else hero.render(s,0,scale,level==2,!text.empty(),&climber);
        if(!text.empty())s.speech(text.current().text,hero.pos.x,hero.pos.y-36,15);
        else if(!busy()){
            auto obj=hit(actions.cursor);
            actions.draw(s,obj);
        }
    }
};
}
