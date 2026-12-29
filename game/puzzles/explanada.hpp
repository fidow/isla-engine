#pragma once
#include "game/cinematics/luces_cueva.hpp"
#include "game/puzzles/pinchos.hpp"
#include "game/dialogues/respuestas.hpp"

namespace lookout::departure {
struct PlazaGate {
    using L=Location;
    enum Phase { Idle, Opening, Closing, Copying, Ear, Mouth, Down, Up, Mushrooms, HandlingIdol, PreviewMouth, ClimbNose, LeaveNose, AlignNose };
    Phase phase=Idle;
    Pinchos pinchos;
    bool opened=false,mushrooms=false;
    bool held=false,latched=false,signedArt=false;
    // SC 43, 0180–0187. Ocho cesiones antes de colocar al mono en 139.
    static constexpr int arrivalDelay=isla::ScriptClock::cycles(8);
    int frame=0,arrival=0,followTick=-1;
    Actor ape{monkey,{208,134},Right,{}};
    static bool here(L l){return l==L::HellHall||l==L::Plaza||l==L::Sanctuary;}
    bool busy()const{return phase!=Idle;}
    static void say(Dialogue& text,const char* key,int page=-1){VillageVisit::say(text,key,0,page);}
    const Hotspot* hit(L l,Point p,const VillageVisit& tribe)const{
        const Hotspot* fallback=nullptr;
        for(auto& o:findRoom(int(l))->objects){
            if(!o.contains(p))continue;
            int id=o.id;
            if(l==L::HellHall)return &o;
            if(l==L::Sanctuary){
                if(id==738&&(tribe.idol||tribe.accepted))continue;
                if(id==742)fallback=&o;
                else return &o;
            }else{
                // SC 93, 00C3. El objeto 62 se activa al recibir la llave.
                // Donde coinciden, la nariz tapa el tótem y este tapa al mono.
                if(id==62&&latched&&(tribe.key||tribe.keyReturned)&&!fallback)fallback=&o;
                if(id==143)fallback=&o;
                if(id==149&&!held&&!latched)return &o;
                if(id==160&&latched)fallback=&o;
                if(id==138||id==139||id==958||id==141||id==142||id==144||(id>=157&&id<=159))return &o;
            }
        }
        return fallback;
    }
    void begin(Phase p){phase=p;frame=0;}
    // SC 91. Las pausas de guion se reanudan cuando el contador baja de cero.
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int turnDelay=isla::ScriptClock::delay(120);
    static constexpr int keyStarts[]={0,26*cycle,32*cycle,39*cycle,39*cycle+turnDelay,43*cycle+turnDelay};
    static constexpr int mouthDelay=isla::ScriptClock::delay(30);
    static constexpr int earDuration=48*cycle+turnDelay+mouthDelay;
    static constexpr int mouthDuration=mouthDelay+6*cycle;
    static std::pair<int,int> keyPose(int tick){
        int index=0;
        while(index<5&&tick>=keyStarts[index+1])++index;
        return {6+index,(tick-keyStarts[index])/cycle};
    }
    // El bucle 0083 de SC 91 coincide con LS 200 de la sala 12.
    int mouthTile()const{
        // LS 201 y LS 200. La prueba visual no revoca el acceso ya ganado.
        if(phase==PreviewMouth){
            int step=frame/cycle;
            return step<6?155-step:151+step-6;
        }
        if(opened)return 156;
        if(phase!=Mouth||frame<mouthDelay)return 0;
        return 151+(frame-mouthDelay)/cycle;
    }
    bool passage(L& l,Actor& hero,int& pending,Dialogue& text,int cameraCenter=-1,
                 isla::RoomWalk* motion=nullptr){
        if(phase==PreviewMouth){
            if(++frame>=12*cycle)begin(Idle);
            return true;
        }
        if(phase==Ear){
            if(++frame==earDuration){
                l=L::Plaza;
                hero.pos=nearest(plaza::scene.map,{876,80}).point;
                hero.facing=Left;begin(Mouth);
            }
            return true;
        }
        if(phase==Mouth){
            if(++frame>=mouthDuration){opened=true;begin(Idle);}
            return true;
        }
        if(l!=L::HellHall)return false;
        if(phase==Down||phase==Up){
            if(++frame>=40){
                if(phase==Up){
                    l=L::Plaza;hero.pos=nearest(plaza::scene.map,{808,92}).point;
                    hero.facing=Front;
                }else{
                    hero.pos=nearest(hall::scene.map,hall::approach731).point;
                    hero.facing=Front;
                }
                begin(Idle);
            }
            return true;
        }
        // LS 203. Var[2] es el centro de la cámara del ciclo anterior.
        // Primero acaba la marcha, después se espera el fin del barrido.
        if(phase==Idle&&!mushrooms&&(cameraCenter<0?hero.pos.x>=248:cameraCenter>160)){
            pending=0;
            if(motion)motion->go(hero,hall::scene,{300,120});
            else hero.walk(hall::scene.map,{300,120});
            begin(Mushrooms);
        }
        if(phase==Mushrooms){
            if(motion&&motion->moving(hero)){motion->step(hero,hall::scene);return true;}
            if(!hero.path.empty()){hero.step(8,2);return true;}
            if(!frame)hero.facing=Right;
            if(cameraCenter>=0&&cameraCenter!=296)return true;
            constexpr int turn=cycle+isla::ScriptClock::delay(30);
            if(++frame==turn)hero.facing=Front;
            if(frame==turn+cycle){
                // LS 203, 002C–006A. Un ciclo de impresión antes de la espera.
                const auto& line=lines.at("hallMushrooms").front();
                int length=Screen::speechCharacters(prologue::smallFont,line,Screen::fixedSpeechWidth(164));
                text.say(Voice::Player,line,0,cycle+isla::TextSpeed::ticks(length));
            }
            if(frame>turn+cycle&&text.empty()){mushrooms=true;begin(Idle);}
            return true;
        }
        return false;
    }
    // LS 203 y 205 empiezan juntos. En el cierre se consumen 7 u 8 unidades
    // en un ciclo, de modo que el décimo ya supera las 60 de la pausa.
    static constexpr int copyWait=10*cycle;
    static constexpr int lift=6*cycle,noseUp=lift+4*cycle,pull=noseUp+9*cycle;
    static constexpr int copyDone=pull+3*cycle;
    // El traje 74 sigue en la acción 9 al terminar LS 205. Su pista
    // de siete celdas no se vuelve a iniciar al recuperar el control.
    static constexpr int swingPeriod=7*cycle;
    int swingTick=0;
    Actor climber()const{
        int pose=latched||frame>=pull?9:frame>=lift?8:6;
        int age=latched?swingTick:frame-(pose==9?pull:pose==8?lift:0);
        // OC 149 está en (677,109). El paseo llega al borde de la caja.
        return Actor{climbing,latched?grip:ape.pos,Left,{},5*(age/cycle),pose};
    }
    static constexpr Point grip{676,111};
    isla::RoomWalk heroWalk,apeWalk;
    int waitHero=0;
    bool turnedApe=false;
    // LS 202 mantiene el encuadre si ya se ve la apertura de la verja.
    static constexpr int noseCenter=624;
    bool step(Actor& hero,int& pending,bool follows,const WalkMap& map,int cameraCenter=-1){
        if(held&&phase==Idle&&!hero.path.empty()){
            // El clic se ejecuta tras LS 202. Este sale al ciclo siguiente
            // y LS 204 cede otra vez antes de que LS 203 detenga la marcha.
            Point goal=hero.path.back();
            heroWalk.reset(hero,plaza::scene);
            heroWalk.go(hero,map,goal);
            pending=0;begin(LeaveNose);
        }
        if(latched)swingTick=(swingTick+1)%swingPeriod;
        if(follows&&!latched&&(phase==Idle||phase==Opening||phase==AlignNose||phase==LeaveNose||phase==Closing)){
            if(arrival>0)--arrival;
            else GroveVisit::follow(ape,hero,apeWalk,followTick,plaza::scene,map,true);
        }
        if(!busy())return false;
        ++frame;
        if(phase==Opening&&frame==cycle&&cameraCenter>=0&&cameraCenter<noseCenter)begin(AlignNose);
        else if(phase==AlignNose&&frame%cycle==0&&cameraCenter>=noseCenter){
            begin(Opening);frame=cycle;
        }else if(phase==Opening&&frame>=4*cycle){held=true;begin(Idle);}
        else if(phase==LeaveNose){
            heroWalk.step(hero,plaza::scene,map);
            if(frame>=3*cycle){
                heroWalk.reset(hero,plaza::scene);
                held=false;hero.pose=0;begin(Closing);
            }
        }
        else if(phase==Closing){
            if(!follows&&frame>=2*cycle){begin(Idle);return true;}
            if(frame<copyWait)return true;
            heroWalk.reset(hero,plaza::scene);
            apeWalk.reset(ape,plaza::scene);
            heroWalk.go(hero,map,{699,126},Left);
            apeWalk.go(ape,map,plaza::approach149,Front);
            waitHero=0;turnedApe=false;
            begin(Copying);
        }else if(phase==Copying){
            heroWalk.step(hero,plaza::scene,map);
            apeWalk.step(ape,plaza::scene,map);
            if(!hero.path.empty())return true;
            if(waitHero++<2*cycle||apeWalk.moving(ape))return true;
            if(!turnedApe){
                turnedApe=true;
                apeWalk.go(ape,map,ape.pos,Left);
                if(apeWalk.moving(ape))return true;
            }
            begin(ClimbNose);
        }else if(phase==ClimbNose&&frame>=copyDone){
            latched=true;swingTick=copyDone-pull;begin(Idle);
        }
        return true;
    }
    // SC 2, 016A y 032C–039A. Los nueve ídolos tienen clase 144.
    // La animación solo precede a una orden que el objeto sabe ejecutar.
    static bool idol(int id){return (id>=734&&id<=741)||id==743;}
    static bool moves(int id){return idol(id)&&id!=740&&id!=743;}
    bool beginIdol(int id,Verb verb,Actor& hero){
        if(!idol(id))return false;
        for(const auto& obj:sanctuary::scene.objects)if(obj.id==id){
            hero.facing=Direction(obj.facing);
            break;
        }
        if(verb!=Verb::Take&&!(moves(id)&&(verb==Verb::Push||verb==Verb::Pull)))return false;
        hero.pose=11;hero.tick=0;
        begin(HandlingIdol);
        return true;
    }
    bool handling(Actor& hero){
        // delay(20) a 60 Hz. La pose 3 de reposo se aplica antes de OC.
        if(++frame<isla::ScriptClock::delay(20)){++hero.tick;return true;}
        hero.pose=0;hero.tick=0;
        begin(Idle);
        return false;
    }
    static bool answersGreeting(int id){
        return id==62||id==138||(id>=141&&id<=144)||Pinchos::accepts(id)||(id>=734&&id<=744);
    }
    void interact(int id,Verb order,Actor& hero,Dialogue& text,VillageVisit& tribe,int item=0){
        bool look=order==Verb::Look,take=order==Verb::Take;
        if(id==149){
            if(order==Verb::Pull&&!held){hero.pose=12;hero.tick=0;begin(Opening);}
            else if(order==Verb::Push||look)say(text,"plazaNose",look?1:0);
            else if(order==Verb::Use&&(item==842||item==582))say(text,"plazaNose",2);
            else refusal(text,order);
        }else if(id==958&&look)say(text,"plazaSign");
        else if(id==138&&look)say(text,"plazaHead");
        else if(id==62&&look)say(text,"plazaMonkey",0);
        else if((id==141||id==142)&&look)say(text,id==141?"plazaBones":"plazaOops");
        else if((id==143||id==144)&&look){
            if(!signedArt)say(text,"plazaArtist",0);
            signedArt=true;say(text,"plazaArtist",id-142);
        }else if(Pinchos::accepts(id)&&look)say(text,"plazaNames",pinchos.look(id));
        else if(id==738&&!tribe.idol&&!tribe.accepted){
            if(take){tribe.idol=true;say(text,"sanctuarySmall",2);}
            else if(look){say(text,"sanctuarySmall",0);say(text,"sanctuarySmall",1);}
            else if(order==Verb::Push||order==Verb::Pull)say(text,"sanctuarySmall",3);
            else refusal(text,order);
        }else if(id==742){
            if(look)say(text,"sanctuaryHead",0);
            else if(order==Verb::Use&&item==277&&tribe.key)say(text,"sanctuaryHead",1);
            else refusal(text,order);
        }else if(id==744&&look)say(text,"sanctuaryEar");
        else if(idol(id)){
            if(look||take)say(text,look?"sanctuaryLook":"sanctuaryTake");
            else if((order==Verb::Pull||order==Verb::Push)&&moves(id))say(text,"sanctuaryMove");
            else refusal(text,order);
        }else if(answersGreeting(id))refusal(text,order);
    }
    void draw(Screen& s,L l,const Actor& hero,const Actions& actions,const Dialogue& text,
              const VillageVisit& tribe,bool follows,const CaveLighting& lights,bool holding,bool visitorBusy=false,Actor::OverlayTime guideTime=0)const{
        auto& room=*findRoom(int(l));
        s.palette=room.colors;
        CaveLighting::Frame colorFrame(s,lights,l==L::HellHall);
        s.mask=room.mask;s.background(room.background,0);
        auto tile=[&](int id){
            auto& [pic,origin]=(l==L::Plaza?plaza::layers:sanctuary::layers).at(id);
            s.tile(pic,origin,0);
        };
        if(l==L::HellHall){
            if(phase==Down||phase==Up){
                int y=phase==Down?33+16*(frame/8):82-16*(frame/8);
                Actor{stairs,{phase==Down?71:64,y},Back,{},5*(frame%8),phase==Down?7:6}.render(s,0,255,false);
                return;
            }
        }else if(l==L::Sanctuary){
            if(tribe.idol||tribe.accepted)tile(738);
        }else{
            if(int mouth=mouthTile())tile(mouth);
            tile(held||latched||phase==AlignNose||(phase==Opening&&frame>=cycle)||(phase==ClimbNose&&frame>=noseUp)?148:149);
            if(held||latched)tile(147);
            else if(phase==Opening&&frame>=cycle)tile(144+frame/cycle);
            else if(phase==Closing&&frame<2*cycle)tile(146-frame/cycle);
            else if(phase==ClimbNose&&frame>=pull)tile(145+(frame-pull)/cycle);
            if(latched||phase==ClimbNose)climber().render(s,0,255,false);
            else if(follows&&!arrival)ape.render(s,0,255,false);
        }
        const auto& area=room.map.areas.at(nearest(room.map,hero.pos).area);
        int scale=room.actorScale(area,hero.pos.y);
        if(phase==Ear){
            auto [pose,age]=keyPose(frame);
            // La acción 11 solo cambia la cabeza. Conserva el cuerpo del
            // último paso de la acción 10 y deja que la pista 11 termine.
            if(pose==11){
                Actor body{earKey,hero.pos,Front,{},15,10};
                body.render(s,0,scale,area.depth,false,nullptr,11,0,5*age);
            }else Actor{earKey,hero.pos,Front,{},5*age,pose}.render(s,0,scale,area.depth);
        }else if(phase==Opening&&frame<cycle){
            auto raised=hero;
            raised.pos.y-=5;
            raised.render(s,0,scale,area.depth,false);
        }else if(l==L::HellHall&&holding)
            hero.render(s,0,scale,area.depth,!text.empty(),&navigator,hero.path.empty()?13+Right:17,0,guideTime);
        else hero.render(s,0,scale,area.depth,!text.empty()&&text.current().voice==Voice::Player&&text.current().pose!=7);
        if(visitorBusy&&(text.empty()||text.current().pose==7))return;
        if(!text.empty()&&text.current().voice==Voice::Other&&l==L::Plaza&&latched)
            s.actorSpeech(text.current().text,grip,15);
        else if(!text.empty())s.actorSpeech(text.current().text,hero.pos,15);
        if(!text.blocksInput()&&!busy())actions.draw(s,hit(l,{actions.cursor.x+s.camera,actions.cursor.y},tribe),
            l==L::HellHall?ActionColors{4,4,4,14,12}:ActionColors{});
    }
};
}
