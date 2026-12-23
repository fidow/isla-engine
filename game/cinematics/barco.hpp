#pragma once
#include "engine/core/sequence.hpp"
#include "engine/animation/actor.hpp"
#include "engine/animation/walk.hpp"
#include "recursos.hpp"
#include "game/cinematics/cartelas.hpp"
namespace lookout::ship {
inline void drawRiverCard(Screen& screen,int turn,std::u32string_view line,int y){
    screen.palette=riverColors;
    if(turn<1){
        screen.pixels.fill(0xff000000);
        if(turn==0)drawNarration(screen,line,{5,5},11);
    }else{
        screen.background(river,0);
        if(!line.empty())drawNarration(screen,line,{20,y},11,300);
    }
}

// Las dos cartelas del río esperan al guion. En el camarote el tiempo
// depende de las letras que realmente se dibujan en cada línea.
inline int messageTime(int turn,std::u32string_view text,Point at){
    if(turn<2)return ScriptClock::delay(turn?480:120);
    int center=std::clamp(at.x,80,240);
    int width=2*std::min(center,318-center)-1;
    int count=0;
    for(auto& row:Screen::speechLines(font,text,width))count+=int(row.size());
    return isla::TextSpeed::ticks(count)+ScriptClock::cycles(1);
}

// SC_0117. La primera salida al muelle interrumpe la exploración.
struct Interlude {
    Actor lechuck{captain,{121,116},Left},mate{officer,{380,116},Left};
    int turn=-1,remaining=0;
    std::u32string line;
    Sequence sequence=play();
    Sequence play(){
        co_yield ScriptClock::delay(60);
        for(turn=0;turn<int(dialogue.size());++turn){
            if(turn==1)co_yield ScriptClock::cycles(1); // 0039, tras cargar el río e iniciar el tema.
            if(turn==2){
                co_yield ScriptClock::delay(60);
                mate.path.push_back({210,116});
                while(!mate.path.empty())co_yield 1;
            }
            if(turn==5)lechuck.path.push_back({157,116});
            if(turn==14)mate.path.push_back({270,116});
            if(turn==15)lechuck.path.push_back({121,116});
            if(turn==16)co_yield ScriptClock::delay(60);
            int age=0;
            constexpr int pause=ScriptClock::delay(30);
            for(auto& text:dialogue.at(turn).pages){
                line=text;
                remaining=messageTime(turn,text,speakerPosition());
                while(remaining>0){
                    if(turn==11){
                        if(age==pause)mate.path.push_back({242,116});
                        if(age==2*pause)lechuck.path.push_back({200,116});
                    }
                    ++age;
                    co_yield 1;
                    --remaining;
                }
            }
            line.clear();
            if(turn==11){
                while(age<=2*pause){
                    if(age==pause)mate.path.push_back({242,116});
                    if(age==2*pause)lechuck.path.push_back({200,116});
                    ++age;
                    co_yield 1;
                }
            }
            while(!mate.path.empty()||!lechuck.path.empty())co_yield 1;
            if(turn==11||turn==14)mate.facing=Left;
        }
        mate.path.push_back({340,116});
        while(!mate.path.empty())co_yield 1;
    }
    Point speakerPosition()const{
        if(turn==15)return {121,110}; // Pos(121,30)
        return dialogue.at(turn).actor==9?lechuck.pos:mate.pos;
    }
    isla::WalkCycle mateWalk,captainWalk;
    void step(){mateWalk.step(mate);captainWalk.step(lechuck);sequence.advance();}
    void draw(Screen& screen)const{
        screen.camera=0;
        if(turn<2)drawRiverCard(screen,turn,line,60);
        else{
            screen.palette=cabinColors;
            screen.background(cabin,0);
            int speaker=line.empty()?0:dialogue.at(turn).actor;
            lechuck.render(screen,0,255,false,speaker==9);
            mate.render(screen,0,255,false,speaker==6);
            if(speaker)screen.actorSpeech(line,speakerPosition(),speaker==9?11:3);
        }
    }
};

// SC 118. El primer reclutamiento da paso a la escena del escondrijo.
struct Hideout {
    Actor lechuck{captain,{121,116},Left},mate{officer,{380,116},Left};
    int turn=-1,remaining=0;
    std::u32string line;
    Sequence sequence=play();
    Sequence play(){
        co_yield ScriptClock::delay(120);
        for(turn=0;turn<int(hideout.size());++turn){
            switch(turn){
            case 1:co_yield ScriptClock::cycles(1)+ScriptClock::delay(60);break;
            case 2:mate.path={{210,116}};break;
            case 4:co_yield ScriptClock::delay(60);lechuck.path={{175,130}};break;
            case 5:lechuck.pose=8;lechuck.tick=0;co_yield ScriptClock::cycles(16);break;
            case 6:
                lechuck.pose=6;lechuck.tick=0;co_yield ScriptClock::cycles(27);
                lechuck.pose=7;lechuck.tick=0;co_yield ScriptClock::cycles(16);
                lechuck.pose=0;lechuck.pos.x+=3;lechuck.facing=Right;co_yield ScriptClock::delay(180);break;
            case 7:lechuck.path={{175,116}};break;
            case 13:lechuck.path={{121,116}};break;
            case 14:co_yield ScriptClock::delay(60);mate.path={{260,116}};break;
            case 17:lechuck.path={{140,116}};break;
            }
            if(turn!=10)while(!mate.path.empty()||!lechuck.path.empty())co_yield 1;
            if(turn==14)co_yield ScriptClock::delay(30);
            mate.facing=Left;lechuck.facing=turn<4?Left:turn<=5?Front:Right;
            for(const auto& text:hideout.at(turn).pages){
                line=text;
                if(turn==9){
                    // 02BE no espera al texto. El segundo paseo se solapa
                    // con la primera página del oficial, como en 02DA.
                    co_yield ScriptClock::delay(30);
                    mate.path={{242,116}};
                    co_yield ScriptClock::delay(30);
                    lechuck.path={{200,116}};
                    while(!mate.path.empty())co_yield 1;
                    continue;
                }
                remaining=messageTime(turn,text,hideout.at(turn).actor==9?lechuck.pos:mate.pos);
                while(remaining>0){co_yield 1;--remaining;}
            }
            line.clear();
        }
        mate.path={{340,116}};
        while(!mate.path.empty())co_yield 1;
    }
    isla::WalkCycle mateWalk,captainWalk;
    void step(){mateWalk.step(mate);captainWalk.step(lechuck);sequence.advance();}
    bool skipRiverCard(){
        // 00DB salta a 00E4. El siguiente bloque de omisión empieza en 00E9.
        if(turn!=1||line.empty()||remaining<=0)return false;
        remaining=0;
        return true;
    }
    void draw(Screen& screen)const{
        screen.camera=0;
        if(turn<2)drawRiverCard(screen,turn,line,40);
        else{
            screen.palette=cabinColors;
            screen.background(cabin,0);
            int speaker=line.empty()?0:hideout.at(turn).actor;
            auto suit=lechuck.pose?&disguise:turn<6?&estate::foyer::sheriff:&captain;
            lechuck.render(screen,0,255,false,speaker==9,suit);
            mate.render(screen,0,255,false,speaker==6);
            if(speaker)screen.actorSpeech(line,speaker==9?lechuck.pos:mate.pos,speaker==9?11:3);
        }
    }
};
}
