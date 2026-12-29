#pragma once
#include "game/cinematics/portada.hpp"
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"

namespace lookout::prologue {
// SC 149. Edición con música AD.
struct Opening {
    // SC 149, 0A20. La primera consulta después de terminar AD 110
    // conserva la fase de una unidad que dejó el barrido del logo.
    static constexpr int cycle=ScriptClock::cycles(1);
    static constexpr auto musicUnits=(theme.length*60LL+theme.rate-1)/theme.rate;
    static constexpr int length=int((musicUnits+4)/6*cycle+1);
    int tick=-1;
    ScriptRandom random;
    std::vector<int> choices;
    bool active()const{return tick>=0;}
    void start(){
        tick=0;
        choices.clear();
        for(const auto& card:cards)
            choices.push_back(card.variants.size()==1?0:random(int(card.variants.size())));
    }
    void stop(){tick=-1;}
    void step(){if(active()&&++tick>=length)stop();}
    int current(bool mode4=false,bool includeHeld=false)const{
        // El delay(120) de 0101 solo se ejecuta al arrancar las nubes.
        int at=islandAt+(mode4?0:ScriptClock::delay(120));
        for(size_t i=0;i<cards.size();++i){
            const auto& card=cards[i];
            const auto& cue=cues[i];
            at=std::max(at+cue.wait*cycle,cue.music);
            if(tick<at){
                // SC 149, 04C9–056A. Con keepText, el espacio de 055A no
                // borra la octava cartela. Sigue visible hasta 058E.
                if(includeHeld&&!mode4&&i==8)return 7;
                return -1;
            }
            at=std::max(at+card.ticks+(cue.until?cycle:0),cue.until);
            if(tick<at)return int(i);
        }
        return -1;
    }
    static int lettering(Screen& s,const Card& card,std::u32string_view text){
        const auto& face=card.font==4?departure::narrationFont:smallFont;
        int height=card.font==4?departure::narrationHeight:smallHeight;
        int y=card.y;
        while(!text.empty()){
            // A43F–A4A2. El ancho centrado es 2*(319-160-1).
            size_t end=Screen::paragraphRowEnd(face,text,318);
            auto row=text.substr(0,end);
            int x=std::max(0,160-(Screen::paragraphWidth(face,row)+1)/2);
            s.paragraph(face,row,{x,y},320,height,card.ink);
            y+=height;
            text.remove_prefix(end);
            if(!text.empty()&&text.front()==U'\n')text.remove_prefix(1);
            while(!text.empty()&&text.front()==U' ')text.remove_prefix(1);
        }
        return y;
    }
    void draw(Screen& s,bool reduced)const{
        drawBackdrop(s,tick,islandAt,titleAt,reduced);
        int i=current(s.mode4,true);
        if(i>=0)lettering(s,cards[i],cards[i].variants[choices[i]]);
    }
};
}
