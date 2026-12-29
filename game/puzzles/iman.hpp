#pragma once
#include "game/puzzles/pluma.hpp"
#include "engine/animation/room_walk.hpp"
namespace lookout::departure {
struct MagnetPuzzle {
    using L=Location;
    bool tools=false;
    bool key=false,unlocked=false,hatch=false,fed=false,grease=false;
    enum Phase { Free, Alarm, Search, Wait, Return, Release, Approach, Attract, Retreat, Drink };
    Phase phase=Free;
    using Clock=isla::ScriptClock;
    int clock=0;
    isla::RoomWalk cabinWalk,patrol;
    void walkCabin(Actor& hero,Point p,int facing=-1){
        if(!cabinWalk.moving(hero))cabinWalk.reset(hero,captainRoom::scene);
        cabinWalk.go(hero,captainRoom::scene,p,facing);
    }
    void useCompass(Actor& hero){
        // LS 202 congela los demás guiones antes de acercarse a la llave.
        walkCabin(hero,{181,116});
        phase=cabinWalk.moving(hero)?Approach:Attract;
        clock=0;
    }
    void enterCabin(Actor& hero,L& room){
        // OC 801. El objeto 754 fija los pies antes de andar hacia la meta.
        FeatherPuzzle::enter(hero,room,L::CaptainRoom,{288,111},Left);
        cabinWalk.reset(hero,captainRoom::scene);
        cabinWalk.go(hero,captainRoom::scene,{249,117});
    }
    Actor captain{ship::captain,{121,116},Left};
    Actor rodent{rat,{172,130},Left};
    bool busy()const{return phase!=Free;}
    // LS 201. El texto se fija al empezar a hablar, antes de que
    // el capitán cruce el camarote y al emprender su regreso.
    Point speechOrigin()const{return phase==Search||phase==Wait?Point{121,116}:Point{175,116};}
    // LS 201. El primer ciclo presenta el texto antes de descontar el
    // contador. El bloqueo corresponde a la escena, que puede acabar con
    // la segunda frase visible. Pulsar durante la búsqueda no la salta.
    void alarmLine(Dialogue& d,int n)const{
        const auto& line=lines.at("captainRoom201")[n];
        int span=Screen::fixedSpeechWidth(speechOrigin().x);
        int count=Screen::speechCharacters(prologue::smallFont,line,span);
        d.sayInterruptible(Voice::Other,line,0,0,isla::TextSpeed::ticks(count)+Clock::cycles(1));
    }
    // Sala 72, LS 202. Tres oscilaciones de cuatro posiciones y nueve
    // pasos diagonales. El objeto 759 solo se recoge al terminar el vuelo.
    Point keyPosition()const{
        if(phase!=Attract)return {149,60};
        constexpr int jitter[]={148,149,150,149};
        int cycle=clock/isla::ScriptClock::cycles(1);
        int offset=4*(cycle-12);
        return cycle<12?Point{jitter[cycle%4],60}:Point{148+offset,60+offset};
    }
    static bool here(L l){return l==L::Brig||l==L::CaptainRoom||l==L::Cellar;}
    static void say(Dialogue& d,const char* name,int i=0){VillageVisit::say(d,name,0,i);}
    const Hotspot* hit(L l,Point p)const{
        if(l==L::Brig){
            for(int id:{522,527,512,749,750})for(auto& o:brig::scene.objects)
                if(o.id==id&&o.contains(p)&&!(id==749&&tools))return &o;
            return nullptr;
        }
        for(auto& o:findRoom(int(l))->objects){
            if(o.id==759&&key)continue;
            if(o.id>=772||(o.id==770&&fed))continue;
            if(o.contains(p))return &o;
        }
        return nullptr;
    }
    void click(Point p,L l,bool secondary,Actor& h,Actions& actions,int& pending,Verb& order,int& item,auto&& walk){
        auto o=hit(l,p);
        order=actions.selected;actions.selected=Verb::Walk;
        if(!o||secondary||(order!=Verb::Use&&order!=Verb::Give))item=0;
        if(o){
            pending=o->id;
            if(secondary)order=pending==750||pending==754||pending==771?Verb::Walk:Verb::Look;
            if(o->interactAtDistance){h.path.clear();return;}
            p=o->approach;
            if(pending==759&&order==Verb::Use&&item==800){
                item=pending=0;useCompass(h);return;
            }
            if(pending==759&&order==Verb::Use&&!item){
                item=759;pending=0;actions.selected=Verb::Use;h.path.clear();return;
            }
        }
        if(l==L::CaptainRoom)walkCabin(h,p,o?o->facing:-1);
        else walk(p,o?o->facing:-1);
    }
    void finish(Actor& h,L& l,int id,Verb verb,int item,Dialogue& d){
        bool look=verb==Verb::Look,take=verb==Verb::Take,walk=verb==Verb::Walk||verb==Verb::Use;
        // OC 762. Solo el plato y el atajo de la rata admiten la jarra.
        if(l==L::Cellar&&verb==Verb::Use&&item==762&&id!=767&&id!=770){
            say(d,"crewJug",3);return;
        }
        if(id==512||id==522||id==527)
            say(d,id==512?"brig512":id==522?"brig522":"brig527",look?0:1);
        if(id==749&&(take||look)){say(d,"brig749",look?1:0);if(take)tools=true;}
        if(id==754&&walk)FeatherPuzzle::enter(h,l,L::GhostDeck,{85,116},Right);
        if(id==301)say(d,"captainRoom301",look?0:1);
        if(id==755&&look)say(d,"captainRoom755");
        if(id==758&&(look||verb==Verb::Use))say(d,"captainRoom758",look?0:1);
        if(id==759&&verb==Verb::Use&&item==800&&!key)useCompass(h);
        if(id==771&&walk)FeatherPuzzle::enter(h,l,L::Hull,{227,103},Front);
        if(id==766){
            if(look||verb==Verb::Open)say(d,"ratCellar766",look?1:0);
            if(take||verb==Verb::Use){
                if(grease){say(d,"ratCellar766",3);say(d,"ratCellar766",4);}
                else {grease=true;say(d,"ratCellar766",2);}
            }
        }
        if((id==767||id==770)&&item==762){
            if(fed)say(d,"ratCellar767",3);
            else {
                if(id==770)say(d,"ratCellar770",1);
                phase=Drink;clock=0;rodent.path={{145,126}};
            }
        }else if(id==767){
            if(look)say(d,"ratCellar767");
            if(take){say(d,"ratCellar767",1);say(d,"ratCellar767",2);}
        }else if(id==770)say(d,"ratCellar770",look?0:3);
        else if((id==768||id==769)&&look)say(d,"ratCellar768");
    }
    // LS 201 y LS 203 interrumpen la orden antes de llegar al objeto.
    bool interrupt(Actor& h,L l,Dialogue& d){
        if(l==L::CaptainRoom&&h.pos.x<180){
            cabinWalk.reset(h,captainRoom::scene);
            cabinWalk.go(h,captainRoom::scene,{250,116},Left);
            patrol.reset(captain,captainRoom::scene);
            patrol.go(captain,captainRoom::scene,captain.pos,Right);
            phase=Alarm;clock=0;return true;
        }
        if(l==L::Cellar&&!fed&&h.pos.x>150){
            h.walk(cellar::scene.map,{20,121});rodent.pose=7;
            say(d,"ratCellar203");phase=Retreat;clock=0;return true;
        }
        return false;
    }
    bool step(Actor& h,Dialogue& d,auto&& draw){
        if(!busy())return false;
        ++clock;
        switch(phase){
        case Alarm:
        case Search:
            // El cruce de X 180 ocurre al final del ciclo. LS 201 observa
            // la posición al siguiente, ordena girar y cede tres veces.
            if(cabinWalk.moving(h))cabinWalk.step(h,captainRoom::scene);
            if(patrol.moving(captain))patrol.step(captain,captainRoom::scene);
            if(phase==Alarm){
                if(clock==Clock::cycles(4)){
                    phase=Search;clock=0;
                    alarmLine(d,draw(4));
                }
                break;
            }
            if(clock==Clock::cycles(1))patrol.go(captain,captainRoom::scene,{175,116});
            if(!cabinWalk.moving(h)&&!patrol.moving(captain)&&d.empty()){phase=Wait;clock=0;}
            break;
        case Wait:
            // El primer avance de la vuelta coincide con la segunda línea.
            if(clock==Clock::delay(60)-Clock::cycles(1))patrol.go(captain,captainRoom::scene,{121,116});
            else if(patrol.moving(captain))patrol.step(captain,captainRoom::scene);
            if(clock==Clock::delay(60)){
                phase=Return;clock=0;
                alarmLine(d,4+draw(4));
            }
            break;
        case Return:
            patrol.step(captain,captainRoom::scene);
            if(!patrol.moving(captain)){captain.facing=Left;phase=Release;clock=0;}
            break;
        case Release:
            if(clock==Clock::cycles(3))phase=Free;
            break;
        case Approach:
            cabinWalk.step(h,captainRoom::scene);
            if(!cabinWalk.moving(h)){phase=Attract;clock=0;}
            break;
        case Attract:if(clock>=isla::ScriptClock::cycles(21)){key=true;phase=Free;}break;
        case Retreat:
            h.step(6,2);
            if(h.path.empty()&&d.empty()&&clock>=35){h.facing=Right;rodent.pose=0;phase=Free;}
            break;
        case Drink:
            if(!d.empty()){clock=0;break;}
            rodent.step(3,1);
            if(clock>=19)rodent.pose=8;
            if(clock>=119)rodent.pose=9;
            if(clock>=159){rodent.pose=10;fed=true;phase=Free;}
            break;
        default:break;
        }
        return true;
    }
    void draw(Screen& s,L l,const Actor& h,const Actions& actions,const Dialogue& d,int tick,bool doorOpen,const GhostShimmer& shimmer,const ShipSounds& ambient)const{
        auto& r=*findRoom(int(l));s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        bool talking=!d.empty()&&d.current().voice==Voice::Other;
        if(l==L::Brig){
            auto layer=[&](int id){auto& [pic,origin]=brig::layers.at(id);s.tile(pic,origin,0);};
            if(tools)layer(749);
            if(doorOpen)layer(750);
            layer(751+tick/2%3);
            // LS 202 repite la línea de siete letras para 8 y carece de rama para 9.
            int n=std::min(7,ambient.snores);
            if(n&&d.empty())s.fixedSpeech(std::u32string(n,U'z'),70,83,3);
        }else if(l==L::CaptainRoom){
            // LS 202, 0095. La recogida activa la imagen de la pared antes
            // de retirar al actor 5. Mientras vuela, aún se ve el fondo.
            if(key){
                auto& [pic,origin]=captainRoom::layers.at(759);
                s.tile(pic,origin,0);
            }
            captain.render(s,0,255,false,talking);
            if(!key){
                Actor{floatingKey,keyPosition(),Front,{},tick}.render(s,0,255,false);
            }
        }else{
            auto& [pic,origin]=cellar::layers.at(772+tick/2%3);s.tile(pic,origin,0);
            if(!fed)rodent.render(s,0,255,false);
        }
        shimmer.draw(s,h,!d.empty()&&!talking);
        if(!d.empty())s.actorSpeech(d.current().text,talking?speechOrigin():h.pos,talking?11:15);
        if(!busy()&&!d.blocksInput())actions.draw(s,hit(l,actions.cursor));
    }
};
}
