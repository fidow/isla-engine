// Sonda para research/cartelas_pueblo.py. Cada píxel se transmite como desplazamiento * 256 + índice.
#include "game/debug.hpp"
#include <iostream>

using namespace isla;
using namespace lookout;

static void output(Screen& s,int source,int turn,int time,int x=0,int y=0){
    std::cout<<source<<' '<<turn<<' '<<time<<' '<<x<<' '<<y;
    for(int i=0;i<int(s.pixels.size());++i)
        if(s.pixels[i]!=254)std::cout<<' '<<256*i+s.pixels[i];
    std::cout<<'\n';
    s.pixels.fill(254);
}

template<class Scene>
static bool cabin(Screen& s,Scene& scene,int source,const std::vector<ship::Turn>& script){
    std::u32string prior;
    int tick=0,pages=0;
    for(;tick<12000&&!scene.sequence.done();++tick){
        scene.step();
        if(scene.line!=prior&&!scene.line.empty()){
            int turn=scene.turn;
            const auto& line=scene.line;
            Point at{};
            if(turn<2){
                if(!turn)drawNarration(s,line,{5,5},11);
                else drawNarration(s,line,{20,source==117?60:40},11,300);
            }else{
                bool caller=script.at(turn).actor==9;
                at=source==117&&turn==15?Point{121,110}:caller?scene.lechuck.pos:scene.mate.pos;
                s.actorSpeech(line,at,caller?11:3);
            }
            output(s,source,turn,tick,at.x,at.y);
            ++pages;
        }
        prior=scene.line;
    }
    int expected=0;
    for(auto& line:script)expected+=int(line.pages.size());
    output(s,source,-1,tick-1);
    return scene.sequence.done()&&pages==expected;
}

int main(){
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen s(indices.data(),prologue::foreground,font,prologue::smallFont,9);
    s.pixels.fill(254);
    for(int i=0;i<int(departure::cards.size());++i){
        auto& card=departure::cards[i];
        for(auto& line:card.lines){
            departure::Finale::creditLine(s,i,line);
            output(s,127,i,departure::Finale::creditTime(card));
        }
    }
    int i=0;
    for(auto key:{gym::Cue::hours,gym::Cue::later}){
        auto& line=gym::lines.at(key).front();
        drawNarration(s,line,{10,10},15);
        output(s,57,i++,captionTime(line,309));
    }
    i=0;
    for(auto key:{dig::Cue::later,dig::Cue::muchLater}){
        auto& line=dig::lines.at(key).front();
        centeredCaption(s,line,8,10);
        output(s,200,i++,captionTime(line,318));
    }
    for(bool row:{false,true}){
        auto& line=departure::lines.at(row?"returnRow":"returnWalk").front();
        drawNarration(s,line,{5,5},row?12:10);
        output(s,row?168:167,0,captionTime(line,314));
    }
    centeredCaption(s,departure::Finale::line("foam0118"),120,15);
    output(s,129,0,departure::Finale::replayText);
    centeredCaption(s,departure::Finale::line("air0056"),160,15);
    output(s,134,0,departure::SkyShow::caption);
    for(int n:{1,4}){
        const auto& face=n==1?font:departure::narrationFont;
        s.paragraph(face,U"…",{5,5},320,16,15);
        output(s,n,0,Screen::paragraphWidth(face,U"…"));
    }
    ship::Interlude first;
    ship::Hideout second;
    if(!cabin(s,first,117,ship::dialogue)||!cabin(s,second,118,ship::hideout))return 2;
}
