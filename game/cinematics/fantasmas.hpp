#pragma once
#include "game/cinematics/brillo.hpp"
#include "engine/animation/walk.hpp"

namespace lookout::departure {
struct GhostVisit {
    using L=Location;
    using Clock=isla::ScriptClock;
    enum Phase { Free, Board, Wear, Reveal, Cross, Seen, Excuse, Reply, Flee, Squeak, Approach, Inspect, Pause, Away, Resume };
    Phase phase=Free;
    bool caught=false,open=false,dog=false,drunk=false;
    int clock=0,flash=0;
    GhostShimmer shimmer;
    bool squeaked=false,oiled=false,rightOpen=false;
    bool busy()const{return phase!=Free;}
    bool hidesPanel(L room)const{return busy()&&!(room==L::Cliff&&phase==Wear);}
    bool quiet()const{return phase>=Seen&&phase<=Flee;}
    bool patrolling()const{return phase>=Squeak;}
    bool ajar()const{return phase>=Squeak&&phase<=Pause;}
    // OC 803. La clase 150 permite al actor 6 llegar directamente a
    // (421,113) sin proyectar el punto de la puerta sobre el suelo.
    Actor guard{sailor,{291,136},Left};
    isla::WalkCycle path;
    int sailorAge=0;
    static constexpr int idle=Clock::delay(180),gesture=Clock::cycles(9);
    Actor restingGuard()const{
        int age=sailorAge>=idle?sailorAge-idle:sailorAge;
        return {sailor,guard.pos,Left,{},age/Clock::cycles(1)*5,quiet()?8:sailorAge<idle?6:7};
    }
    void startPatrol(){
        phase=Squeak;clock=0;
        guard.facing=Right;guard.tick=0;guard.pose=3;
    }
    void march(Phase next,Point to,int face=-1){
        phase=next;guard.tick=guard.pose=0;
        guard.path={to};
        path.redirect(guard,face,false);
    }
    void patrol(const Dialogue& d){
        if(phase==Squeak){
            if(d.empty()||d.current().pose==6)march(Approach,{410,136});
            return;
        }
        if(phase==Pause){
            if(clock==Clock::delay(30))march(Away,{410,136});
            return;
        }
        path.stepTo(guard,[]{return 255;},{8,2},[]{return 0;});
        if(!guard.path.empty()||path.turnTicks)return;
        switch(phase){
        case Approach:
            for(const auto& door:ghostDeck::scene.objects)
                if(door.id==803){march(Inspect,door.approach,door.facing);return;}
            march(Resume,{291,136});break;
        case Inspect:
            guard.facing=Right;phase=Pause;clock=0;break;
        case Away:march(Resume,{291,136});break;
        case Resume:
            // LS 206 se reinicia justo antes de devolver los verbos.
            phase=Free;clock=sailorAge=0;squeaked=true;break;
        default:break;
        }
    }
    static auto options(){
        const auto& v=lines.at("ghostIntro");
        return std::vector<std::u32string>(v.begin()+1,v.end());
    }
    void choose(int i,Dialogue& d){
        if(phase!=Excuse||i<0||i>3)return;
        VillageVisit::say(d,"ghostIntro",0,i+1);phase=Reply;
    }
    // SC 75, 0023–0047. El primer ciclo incluye la carga de sala en la copia.
    static constexpr int pull=Clock::delay(45),lift=pull+Clock::delay(45),
                         turn=lift+Clock::delay(15),stand=turn+Clock::delay(45),
                         aboard=stand+Clock::delay(60);
    static constexpr int effectTime=Clock::cycles(20);
    void finishWear(L room,bool& worn,Dialogue& d){
        clock=flash=0;
        if(room==L::GhostDeck){
            // SC 75 sigue congelado hasta el siguiente ciclo, cuando inicia SC 69.
            phase=Reveal;
        }else{
            phase=Free;worn=true;
            d.sayInterruptible(Voice::Player,lines.at("ghostWear").at(1));
        }
    }
    void wear(Actor& h,L room,bool& worn,Dialogue& d){
        // SC 138. El actor 12 usa el traje 51 un píxel por debajo del protagonista.
        // Si las dos zonas difieren se omiten las veinte cesiones de 0061–0074.
        auto& m=room==L::GhostDeck?ghostDeck::scene.map:cliff::scene.map;
        auto point=nearest(m,{h.pos.x,h.pos.y+1});
        phase=Wear;clock=h.facing==Left?0:-Clock::cycles(2);
        flash=nearest(m,h.pos).area==point.area?effectTime:0;
        h.path.clear();h.tick=h.pose=0;
        if(h.facing!=Left)h.facing=Right;
        if(!clock&&!flash)finishWear(room,worn,d);
    }
    void board(Actor& h,L& room){
        room=L::GhostDeck;phase=Board;clock=0;flash=0;
        h.pos={271,103};h.facing=Front;h.path.clear();h.pose=0;
        dog=drunk=false;
    }
    void leave(Actor& h,L& room,bool escaped){
        room=L::Cliff;phase=Free;flash=0;
        h.pos=nearest(cliff::scene.map,escaped?Point{114,111}:Point{192,111}).point;
        h.facing=Left;h.path.clear();h.pose=0;
    }
    static const Hotspot* hit(Point p){
        for(auto& o:ghostDeck::scene.objects)
            if((o.id==801||o.id==803||o.id==804||o.id==805||o.id==806||o.id==818||o.id==995)&&o.contains(p))return &o;
        return nullptr;
    }
    void click(Point p,bool secondary,Actions& actions,int& pending,Verb& order,auto&& walk){
        auto o=hit(p);
        order=actions.selected;actions.selected=Verb::Walk;
        if(o&&secondary)order=o->id==803?(rightOpen?Verb::Close:Verb::Open):o->id==801?(open?Verb::Close:Verb::Open):(o->id==818||o->id==804)?Verb::Walk:Verb::Look;
        if(o)pending=o->id;
        walk(o?o->approach:p,o?o->facing:-1);
    }
    void finish(Actor& h,L& room,int id,Verb order,Dialogue& d){
        if(id==995){
            for(const auto& sign:ghostDeck::scene.objects)if(sign.id==id){
                auto& map=ghostDeck::scene.map;
                auto arrival=walkTarget(map,scriptFloor(map,sign.approach).point);
                if(arrival.area<0||h.pos!=arrival.point)return;
                h.facing=Direction(sign.facing);
                if(order==Verb::Look)VillageVisit::say(d,"ghostSign");
                return;
            }
        }
        if(id==818&&(order==Verb::Walk||order==Verb::Use))leave(h,room,false);
        if(id==801&&(order==Verb::Open||order==Verb::Close))open=order==Verb::Open;
        if(id==805||id==806)VillageVisit::say(d,id==805?"ghostDog":"ghostDrunk",0,order==Verb::Look?0:1);
    }
    void flee(Actor& h,Dialogue& d){
        phase=Flee;h.walk(ghostDeck::scene.map,{319,125});
        VillageVisit::say(d,"ghostRun");
    }
    bool step(Actor& h,L& room,bool& worn,Dialogue& d){
        if(phase==Wear){
            if(++clock>=flash)finishWear(room,worn,d);
            return true;
        }
        if(phase==Reveal){
            if(++clock>=Clock::cycles(1)){clock=0;phase=Free;}
            return true;
        }
        if(room!=L::GhostDeck){sailorAge=0;return false;}
        ++clock;
        if(patrolling()){patrol(d);return true;}
        if(!quiet())sailorAge=(sailorAge+1)%(idle+gesture);
        auto proximity=[&](Point p,bool& near){
            int dist=distance2(h.pos,p);
            if(dist<400)near=true;
            if(dist>900)near=false;
        };
        proximity({132,117},dog);proximity({365,104},drunk);
        switch(phase){
        default:return false;
        case Board:
            if(clock>=aboard){
                if(worn)wear(h,room,worn,d);
                else {phase=Cross;h.walk(ghostDeck::scene.map,{319,135});}
            }
            break;
        case Cross:
            h.step(4,2);
            if(h.pos.y>130&&h.pos.x<=319)h.walk(ghostDeck::scene.map,{368,140});
            if(h.pos.x>320)phase=Seen;
            break;
        case Seen:
            h.step(4,2);
            if(h.path.empty()){
                h.facing=Left;
                VillageVisit::say(d,"ghostIntro",0,0);
                phase=Reply;
            }
            break;
        case Reply:
            if(d.empty()){
                if(!caught){caught=true;phase=Excuse;}
                else flee(h,d);
            }
            break;
        case Excuse:break;
        case Flee:
            h.step(5,2);
            if(h.path.empty()){d.clear();leave(h,room,true);}
            break;
        }
        return true;
    }
    void effect(Screen& s,const Actor& h)const{
        if(flash&&clock>=0)Actor{specter,{h.pos.x,h.pos.y+1},h.facing,{},clock/Clock::cycles(1)*5,6}.render(s,0,255,false);
    }
    void draw(Screen& s,const Actor& h,const Actions& actions,const Dialogue& d,int tick)const{
        auto& r=ghostDeck::scene;
        s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        auto layer=[&](int id){auto& [pic,origin]=ghostDeck::layers.at(id);s.tile(pic,origin,0);};
        if(open)layer(801);
        if(rightOpen)layer(803);
        else if(ajar())layer(802);
        if(dog)layer(805);
        if(drunk)layer(806);
        int t=quiet()?0:tick;
        constexpr int cycle[]={0,1,2,1};
        layer(807+t%3);layer(810+cycle[t/2%4]);layer(813+cycle[t/4%4]);layer(816+t/2%2);
        auto crew=[&](bool behind){
            if((h.pos.y>=119)==behind)
                Actor{fiddler,{252,119},Front,{},t,quiet()?3:6}.render(s,0,255,false);
            if((h.pos.y>=guard.pos.y)!=behind)return;
            if(patrolling())guard.render(s,0,255,false);
            else restingGuard().render(s,0,255,false);
        };
        crew(true);
        int pose=phase==Board?(clock<pull?0:clock<lift?7:clock<turn?6:clock<stand?8:5):0;
        bool speaking=!d.empty()&&d.current().voice==Voice::Player;
        if(busy()&&!patrolling())h.render(s,0,255,true,speaking,nullptr,pose);
        else shimmer.draw(s,h,speaking);
        effect(s,h);
        crew(false);
        if(!d.empty()&&d.current().voice==Voice::Other){
            if(d.current().pose==6)s.actorSpeech(d.current().text,{291,136},11);
            else s.fixedSpeech(d.current().text,281,67,3);
        }else if(!d.empty())s.actorSpeech(d.current().text,h.pos,15);
        else if(phase==Excuse){
            for(auto& c:layoutChoices(s,options(),145,8,320)){
                int y=c.y,ink=c.overText(s,actions.cursor)?14:2;
                for(auto& row:c.rows){s.label(row,{0,y},ink);y+=c.rowHeight;}
            }
        }else if(!busy())actions.draw(s,hit({actions.cursor.x+s.camera,actions.cursor.y}));
    }
};
}
