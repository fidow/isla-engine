#pragma once
#include "game/cinematics/brillo.hpp"
#include "game/cinematics/sonidos_barco.hpp"
#include "game/dialogues/respuestas.hpp"

namespace lookout::departure {
struct FeatherPuzzle {
    using L=Location;
    bool feather=false,jug=false;
    bool crate=false,root=false;
    // OC 781. El guion interroga el fin de AD 53 una vez por ciclo.
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1),pause=Clock::delay(30);
    static constexpr int workLength=Clock::delay(300)+2*pause;
    static constexpr int tuneLength=(crateMusic.length*30+crateMusic.rate*cycle-1)/(crateMusic.rate*cycle)*cycle;
    int work=0,fanfare=0;
    bool hammering()const{return work>2*pause&&work<=workLength;}
    int tickles=0,animation=0,chicken=0;
    // LF 73, LS 201. El guion continúa mientras Guybrush anda o habla.
    enum BunkPhase { Watching,Tucked,Stretching,Settling };
    static constexpr int breath=Clock::cycles(12),stretch=Clock::cycles(8),poll=Clock::delay(120),settle=Clock::delay(60);
    BunkPhase bunkPhase=Watching;
    int bunkTicks=breath;
    bool restoreBunks(int phase,int ticks){
        constexpr int limits[]={breath,stretch+poll,stretch,settle};
        if(tickles==2||phase<Watching||phase>Settling||ticks<1||ticks>limits[phase])return false;
        bunkPhase=BunkPhase(phase);bunkTicks=ticks;
        return true;
    }
    void stepBunks(L room,int x){
        if(room!=L::Bunks||tickles==2){bunkPhase=Watching;bunkTicks=breath;return;}
        --bunkTicks;
        if(bunkPhase==Watching ? bunkTicks%cycle!=0 : bunkTicks>0)return;
        switch(bunkPhase){
        case Watching:
            if(x<120){bunkPhase=Tucked;bunkTicks=stretch+poll;}
            else if(!bunkTicks)bunkTicks=breath;
            break;
        case Tucked:
            if(x>120){bunkPhase=Stretching;bunkTicks=stretch;}
            else bunkTicks=poll;
            break;
        case Stretching:bunkPhase=Settling;bunkTicks=settle;break;
        case Settling:bunkPhase=Watching;bunkTicks=breath;break;
        }
    }
    int bunkOverlay()const{
        if(animation||tickles==2||bunkPhase==Watching)return 0;
        return bunkPhase==Tucked?7:9;
    }
    int bunkFrame(int tick)const{
        if(animation)return (Clock::cycles(tickles?20:10)-animation)/cycle*5;
        if(tickles==2)return tick;
        if(bunkPhase==Watching)return (breath-bunkTicks)/cycle*5;
        int age=bunkPhase==Tucked?stretch+poll-bunkTicks:bunkPhase==Stretching?stretch-bunkTicks:stretch;
        return age/cycle*5;
    }
    Actor bunkActor(int tick)const{
        // La pose 6 de EN desactiva la capa 1. Las poses 7 y 9 no la modifican.
        int pose=animation?(tickles?11:10):tickles==2?13:6;
        return Actor{sleeper,{96,60},Front,{},bunkFrame(tick),pose};
    }
    static bool here(L l){return l==L::Bunks||l==L::Hull;}
    bool busy()const{return animation>0||work>0||fanfare>0;}
    bool valid()const{return tickles>=0&&tickles<=2&&(!tickles||feather)&&(!jug||tickles==2);}
    static void enter(Actor& h,L& room,L next,Point at,Direction facing){
        room=next;
        h.path.clear();h.pose=0;h.facing=facing;
        auto& map=findRoom(int(next))->map;
        h.pos=(here(next)?scriptFloor(map,at):nearest(map,at)).point;
    }
    const Hotspot* hit(L l,Point p)const{
        for(auto& o:findRoom(int(l))->objects){
            if(!o.contains(p))continue;
            if(o.id==762&&(tickles!=2||jug))continue;
            if((o.id==764||o.id==765)&&(tickles==2||bunkPhase==Tucked||bunkPhase==Stretching))continue;
            if(o.id==780&&feather)continue;
            if(o.id==783||o.id>784)continue;
            return &o;
        }
        return nullptr;
    }
    void click(Point p,L l,bool secondary,Actor& h,Actions& actions,int& pending,Verb& order,int& item){
        auto o=hit(l,p);
        order=actions.selected;actions.selected=Verb::Walk;
        if(!o||order!=Verb::Use)item=0;
        if(o){
            pending=o->id;
            if(secondary){
                order=pending==760||pending==761||pending==782?Verb::Walk:pending==784?Verb::Open:Verb::Look;
                item=0;
            }
            // CAE2 ajusta la rampa del pasadizo 782 a (74,104).
            p=scriptFloor(findRoom(int(l))->map,o->approach).point;
        }
        h.walk(findRoom(int(l))->map,p);
    }
    void finish(Actor& h,L& room,int id,Verb order,int used,Dialogue& d){
        auto say=[&](const char* key,int line=0){VillageVisit::say(d,key,0,line);};
        bool walk=order==Verb::Walk||order==Verb::Use;
        bool look=order==Verb::Look,take=order==Verb::Take;
        if(order==Verb::Use&&used==780&&feather){
            if(id==764&&tickles<2){animation=Clock::cycles(tickles?20:10);chicken=0;}
            if(id==763)say("hullFeather",0);
            return;
        }
        switch(id){
        case 760:case 761:case 782:
            // OC 760 y 761 comparten la respuesta. OC 782, al otro lado,
            // termina en silencio. Solo la escalera admite también Usar.
            h.facing=id==760?Right:Left;
            if(order==Verb::Open||order==Verb::Close){
                if(id!=782)say("crewOpening");
            }else if(order==Verb::Walk||(id==761&&order==Verb::Use)){
                if(id==760)enter(h,room,L::Hull,{74,98},Right);
                else if(id==761)enter(h,room,L::GhostDeck,{385,122},Left);
                else enter(h,room,L::Bunks,{267,103},Left);
            }else refusal(d,order);
            break;
        case 762:
            if(take&&tickles==2)jug=true;
            else if(look||order==Verb::Open||order==Verb::Close)say("crewJug",look?2:order==Verb::Open?0:1);
            break;
        case 763:if(look)say("crewSleeping");break;
        case 764:if(look)say("crewFeet");break;
        case 765:if(look||take)say("crewBottle",take?1:0);break;
        case 776:if(look)say("hullPigs");break;
        case 777:case 778:case 779:
            if(look)say("hullBirds",id==779?1:0);
            else if(order!=Verb::Walk){chicken=id;animation=Clock::cycles(7);}
            break;
        case 780:if(take)feather=true;else if(look)say("hullFeather",2);break;
        case 781:
            if(crate&&look){
                if(root)say("hullCrate",1);
                else {say("hullCrate",0);root=true;}
            }else if(crate&&order==Verb::Close)crate=false;
            else if(crate&&(order==Verb::Open||order==Verb::Use||order==Verb::Push||order==Verb::Pull))say("hullCrate",8);
            else if(used==749&&order==Verb::Use){say("hullCrate",5);work=workLength+1;}
            else if(root&&look)say("hullCrate",4);
            else if(look){say("hullCrate",2);say("hullCrate",3);}
            else if(order==Verb::Open||order==Verb::Push||order==Verb::Pull){say("hullCrate",6);say("hullCrate",7);}
            break;
        case 784:if(look||walk||order==Verb::Open)say("hullHatch",look?0:walk?2:1);break;
        }
    }
    bool step(Dialogue& d){
        if(fanfare){--fanfare;return true;}
        if(work){
            if(d.empty()){
                --work;
                if(work==pause)crate=true;
                if(!work)fanfare=tuneLength;
            }
            return true;
        }
        if(!animation)return false;
        if(--animation==0){
            if(!chicken)++tickles;
            else if(!feather){feather=true;VillageVisit::say(d,"hullCluck",0,7);}
            chicken=0;
        }
        return true;
    }
    void draw(Screen& s,L l,const Actor& h,const Actions& actions,const Dialogue& d,int tick,bool hatch,const GhostShimmer& shimmer,const ShipSounds& ambient)const{
        auto& r=*findRoom(int(l));
        s.camera=std::clamp(h.pos.x-160,0,r.background.width-320);
        s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        auto layer=[&](int id){
            auto& [pic,origin]=(l==L::Hull?hull::layers:bunks::layers).at(id);
            s.tile(pic,origin,0);
        };
        if(l==L::Bunks){
            bunkActor(tick).render(s,0,255,false,false,nullptr,bunkOverlay());
            if(tickles==2&&!jug)layer(762);
        }else{
            for(int row=0;row<2;++row)if(auto id=ambient.animal(row))layer(id);
            for(int i=0;i<3;++i)if(ambient.birds[i])layer(777+i);
            if(feather)layer(780);
            if(hatch)layer(784);
            if(crate)layer(781);
            int age=ambient.pigPoseAge();
            Actor{pigs,{255,143},Front,{},std::max(0,age)/cycle*5,age>=0?6:0}.render(s,0,255,false);
        }
        shimmer.draw(s,h,!d.empty());
        if(hammering()&&d.empty()){
            s.fixedSpeech(lines.at("brig200")[ambient.word],h.pos.x-s.camera+ambient.offset.x,
                     h.pos.y-40+ambient.offset.y,ambient.ink);
        }else if(chicken){
            constexpr Point birds[]={{174,111},{185,123},{213,115}};
            auto p=birds[chicken-777];
            s.fixedSpeech(lines.at("hullCluck")[(Clock::cycles(7)-animation)/cycle],p.x-s.camera,p.y,11);
        }else{
            if(!d.empty())s.actorSpeech(d.current().text,h.pos,15);
            if(!d.blocksInput()&&!busy())actions.draw(s,hit(l,{actions.cursor.x+s.camera,actions.cursor.y}));
        }
    }
};
}
