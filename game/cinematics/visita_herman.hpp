#pragma once
#include "game/cinematics/charla_herman.hpp"

namespace lookout::departure {
// LS 200, 202 y 206 esperan al primer movimiento. Las tres playas comparten el bit 361.
struct HermanVisit {
    enum Phase { Waiting, Entering, Approach, FortGreeting, FortWalk, FortComplaint, Conversation, Remain, Return, Leaving };
    Phase phase=Waiting;
    HermanTalk talk;
    bool summitSeen=false,pondSeen=false,plazaSeen=false,nearHead=false;
    bool beachSeen=false;
    bool fortReady=false,fortDone=false,fortLens=false; // Bit 137, LS 202 de esta entrada y clase del objeto 843.
    static constexpr Point shoreEntry{241,73};
    std::deque<Point> shorePath;
    int delay=-1,age=0;
    Point pos{},goal{};
    Direction facing=Front;
    static bool here(Location l){return l==Location::Fort||remoteBeach(l)||l==Location::Summit||l==Location::Pond||l==Location::Plaza;}
    bool busy()const{return phase!=Waiting&&phase!=Remain;}
    void exit(){
        phase=Waiting;delay=-1;nearHead=false;shorePath.clear();
        talk.met=false;talk.active=false;
    }
    void move(Phase next,Point to){
        phase=next;goal=to;age=0;shorePath.clear();
    }
    void shoreWalk(Phase next,const WalkMap& map,Point to){
        move(next,nearest(map,to).point);
        shorePath=route(map,pos,goal);
    }
    bool advance(){
        if(!shorePath.empty()){
            Actor actor{castaway,pos,facing,std::move(shorePath)};
            actor.step(4,2);
            pos=actor.pos;facing=actor.facing;
            shorePath=std::move(actor.path);
            return shorePath.empty();
        }
        Actor npc{castaway,pos,facing,{goal}};
        npc.step(4,2);
        pos=npc.pos;facing=npc.facing;
        return pos==goal;
    }
    void approach(const Actor& hero){
        int side=hero.pos.x<pos.x?1:-1;
        move(Approach,{hero.pos.x+30*side,hero.pos.y});
    }
    void begin(Actor& hero,Dialogue& text,Location room,const VillageVisit& tribe,bool shipLost=false){
        phase=Conversation;age=0;
        facing=hero.pos.x<pos.x?Left:Right;
        hero.facing=facing==Left?Right:Left;
        talk.picker=tribe.picker;talk.key=tribe.key;
        talk.begin(text,room,shipLost);
    }
    static int cameraCenter(const Actor& hero){
        return std::clamp(hero.pos.x,160,plaza::scene.background.width-160);
    }
    // LS 208 activa LS 209 una sola vez. La segunda espera depende del centro de cámara.
    bool plazaEntry(Actor& hero,Dialogue& text,int& pending){
        if(plazaSeen)return false;
        auto target=plaza::approach140;
        if(std::max(std::abs(hero.pos.x-target.x),std::abs(hero.pos.y-target.y))<200)nearHead=true;
        int center=cameraCenter(hero);
        if(!nearHead||center<684||!text.empty())return false;
        plazaSeen=true;nearHead=false;
        pending=0;hero.path.clear();hero.pose=0;
        pos={center-180,90};
        if(hero.pos.x<=700)approach(hero);
        else{
            move(Approach,{660,127});
            hero.path.push_back({693,127});
        }
        return true;
    }
    // LF 80, LS 202. Reintenta cada segundo si Guybrush sigue en la zona central.
    void fortEntry(const Actor& hero,bool owns,bool lens,bool occupied){
        if(phase!=Waiting||!fortReady||fortDone||!owns)return;
        if(delay<0){delay=30;return;}
        if(delay>0)--delay;
        if(delay||occupied||!hero.path.empty())return;
        if(std::abs(hero.pos.x-185)<15){delay=30;return;}
        fortDone=true;fortLens=lens;delay=-1;
        pos=fort::approach847;
        move(Approach,hero.pos.x<185?Point{211,127}:Point{179,129});
    }
    bool step(Location room,Actor& hero,Dialogue& text,VillageVisit& tribe,bool occupied,const WalkMap* shore=nullptr,bool shipLost=false){
        if(!here(room))return false;
        bool summit=room==Location::Summit;
        bool beach=remoteBeach(room);
        if(beach&&!shore)shore=&coast::scene.map;
        bool& seen=beach?beachSeen:summit?summitSeen:pondSeen;
        ++age;
        switch(phase){
        case Waiting:
            if(room==Location::Plaza||room==Location::Fort)return false;
            if(seen)return false;
            if(delay<0){if(!hero.path.empty())delay=beach?90:60;return false;}
            if(delay>0)--delay;
            if(delay||occupied||!hero.path.empty()||!text.empty())return false;
            seen=true;delay=-1;
            if(beach){
                pos=nearest(*shore,shoreEntry).point;
                int side=hero.pos.x<pos.x?1:-1;
                shoreWalk(Approach,*shore,{hero.pos.x+30*side,hero.pos.y});
            }else if(summit){pos={120,165};move(Entering,{120,141});}
            else{pos={154,190};approach(hero);}
            break;
        case Entering:if(advance())approach(hero);break;
        case Approach:
            if(room==Location::Plaza&&!hero.path.empty())hero.step(8,2);
            if(!(pos==goal||advance())||!hero.path.empty())break;
            if(room!=Location::Fort){begin(hero,text,room,tribe,shipLost);break;}
            facing=hero.pos.x<pos.x?Left:Right;
            hero.facing=facing==Left?Right:Left;
            if(talk.fortMet){
                HermanTalk::say(text,"Fort0244");
                phase=FortComplaint;
            }else{
                if(!fortLens)HermanTalk::say(text,"Fort009F");
                HermanTalk::say(text,"Fort00CE");
                phase=FortGreeting;
            }
            break;
        case FortGreeting:
            if(text.empty())move(FortWalk,hero.pos.x<185?Point{201,127}:fort::approach848);
            break;
        case FortWalk:
            if(advance()){
                facing=hero.pos.x<pos.x?Left:Right;
                HermanTalk::say(text,"Fort0122");
                HermanTalk::say(text,"Fort0176");
                phase=FortComplaint;
            }
            break;
        case FortComplaint:
            if(text.empty())begin(hero,text,room,tribe);
            break;
        case Conversation:
            if(!text.empty())break;
            if(talk.key&&!tribe.key){tribe.key=true;tribe.picker=false;}
            if(talk.active)break;
            if(!talk.immediateExit){phase=Remain;delay=450;return false;}
            depart(room,shore);
            break;
        case Remain:
            if(--delay>0)return false;
            depart(room,shore);
            break;
        case Return:if(advance())move(Leaving,{120,165});break;
        case Leaving:
            if(advance()||(room==Location::Plaza&&cameraCenter(hero)-pos.x>180))exit();
            break;
        }
        return true;
    }
    void depart(Location room,const WalkMap* shore){
        if(room==Location::Fort)move(Leaving,fort::approach847);
        else if(remoteBeach(room))shoreWalk(Leaving,*shore,shoreEntry);
        else if(room==Location::Plaza)move(Leaving,plaza::approach139);
        else if(room==Location::Summit)move(Return,{120,141});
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
    void draw(Screen& s,bool summit,const Dialogue& text,const Actions& actions,const WalkMap* shore=nullptr)const{
        bool moving=phase!=Conversation&&phase!=Remain&&phase!=FortGreeting&&phase!=FortComplaint;
        Actor guest{castaway,pos,facing,{},age};
        if(moving)guest.path.push_back(goal);
        bool speaking=!text.empty()&&text.current().pose==7;
        if(speaking&&talk.place==Location::Plaza){
            // SC 92, 1AD2. Mira a la cabeza mientras explica qué abre la llave.
            auto& phrase=text.current().text;
            if(phrase==lines.at("herman1ADD").front()||phrase==lines.at("herman1B01").front())
                guest.facing=Right;
        }
        int scale=summit?140:255,depth=0;
        if(shore){
            auto& area=shore->areas.at(nearest(*shore,pos).area);
            scale=coast::scene.actorScale(area,pos.y);depth=area.depth;
            if(speaking&&text.current().text==lines.at("herman025B").front())guest.facing=Front;
        }
        guest.render(s,0,scale,depth,speaking);
        if(phase!=Conversation&&phase!=FortGreeting&&phase!=FortComplaint)return;
        if(!text.empty()){
            if(speaking)s.speech(text.current().text,pos.x-s.camera,pos.y-(summit?30:52*scale/255),14);
            return;
        }
        for(auto& c:layoutChoices(s,talk.options())){
            int y=c.y;s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
            for(auto& row:c.rows){s.label(row,{12,y},c.contains(actions.cursor.y)?14:11);y+=9;}
        }
    }
};
}
