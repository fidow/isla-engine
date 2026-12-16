#pragma once
#include "game/cinematics/charla_herman.hpp"

namespace lookout::departure {
// LS 206 y LS 202 se activan al empezar a caminar. Cada sala tiene su propia visita.
struct HermanVisit {
    enum Phase { Waiting, Entering, Approach, Conversation, Remain, Return, Leaving };
    Phase phase=Waiting;
    HermanTalk talk;
    bool summitSeen=false,pondSeen=false;
    int delay=-1,age=0;
    Point pos{},goal{};
    Direction facing=Front;
    static bool here(Location l){return l==Location::Summit||l==Location::Pond;}
    bool busy()const{return phase!=Waiting&&phase!=Remain;}
    void exit(){
        phase=Waiting;delay=-1;
        talk.met=false;talk.active=false;
    }
    void move(Phase next,Point to){
        phase=next;goal=to;age=0;
    }
    bool advance(){
        Actor npc{castaway,pos,facing,{goal}};
        npc.step(4,2);
        pos=npc.pos;facing=npc.facing;
        return pos==goal;
    }
    void approach(const Actor& hero){
        int side=hero.pos.x<pos.x?1:-1;
        move(Approach,{hero.pos.x+30*side,hero.pos.y});
    }
    void begin(Actor& hero,Dialogue& text,Location room,const VillageVisit& tribe){
        phase=Conversation;age=0;
        facing=hero.pos.x<pos.x?Left:Right;
        hero.facing=facing==Left?Right:Left;
        talk.picker=tribe.picker;talk.key=tribe.key;
        talk.begin(text,room==Location::Pond);
    }
    bool step(Location room,Actor& hero,Dialogue& text,VillageVisit& tribe,bool occupied){
        if(!here(room))return false;
        bool summit=room==Location::Summit;
        bool& seen=summit?summitSeen:pondSeen;
        ++age;
        switch(phase){
        case Waiting:
            if(seen)return false;
            if(delay<0){if(!hero.path.empty())delay=60;return false;}
            if(delay>0)--delay;
            if(delay||occupied||!hero.path.empty()||!text.empty())return false;
            seen=true;delay=-1;
            if(summit){pos={120,165};move(Entering,{120,141});}
            else{pos={154,190};approach(hero);}
            break;
        case Entering:if(advance())approach(hero);break;
        case Approach:if(advance())begin(hero,text,room,tribe);break;
        case Conversation:
            if(!text.empty())break;
            if(talk.key&&!tribe.key){tribe.key=true;tribe.picker=false;}
            if(talk.active)break;
            if(!talk.immediateExit){phase=Remain;delay=450;return false;}
            depart(summit);
            break;
        case Remain:
            if(--delay>0)return false;
            depart(summit);
            break;
        case Return:if(advance())move(Leaving,{120,165});break;
        case Leaving:if(advance())exit();break;
        }
        return true;
    }
    void depart(bool summit){
        if(summit)move(Return,{120,141});
        else move(Leaving,{154,190});
    }
    bool click(Point p,const Screen& screen,Actor& hero,Location room,Dialogue& text,const VillageVisit& tribe){
        if(phase==Remain&&std::abs(p.x+screen.camera-pos.x)<=15&&p.y<=pos.y&&p.y>=pos.y-48){
            begin(hero,text,room,tribe);return true;
        }
        if(!busy())return false;
        if(phase==Conversation)for(auto& c:layoutChoices(screen,talk.options()))
            if(c.contains(p.y)){talk.choose(c.index,text);break;}
        return true;
    }
    void draw(Screen& s,bool summit,const Dialogue& text,const Actions& actions)const{
        bool moving=phase!=Conversation&&phase!=Remain;
        Actor guest{castaway,pos,facing,{},age};
        if(moving)guest.path.push_back(goal);
        bool speaking=!text.empty()&&text.current().pose==7;
        guest.render(s,0,summit?140:255,false,speaking);
        if(phase!=Conversation)return;
        if(!text.empty()){
            if(speaking)s.speech(text.current().text,pos.x-s.camera,pos.y-(summit?30:52),14);
            return;
        }
        for(auto& c:layoutChoices(s,talk.options())){
            int y=c.y;s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
            for(auto& row:c.rows){s.label(row,{12,y},c.contains(actions.cursor.y)?14:11);y+=9;}
        }
    }
};
}
