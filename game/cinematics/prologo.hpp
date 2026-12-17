#pragma once
#include "game/cinematics/portada.hpp"
#include "engine/core/random.hpp"

namespace lookout::prologue {
// SC 149. Edición con música AD.
struct Opening {
    static constexpr int length=(theme.length*30+theme.rate-1)/theme.rate;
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
    int current(bool mode4=false)const{
        // El delay(120) de 0101 solo se ejecuta al arrancar las nubes.
        int at=islandAt+(mode4?0:60);
        for(size_t i=0;i<cards.size();++i){
            const auto& card=cards[i];
            at=std::max(at,musicTick(card.music));
            if(tick<at)return -1;
            at=std::max(at+card.ticks,musicTick(card.until));
            if(tick<at)return int(i);
        }
        return -1;
    }
    static int lettering(Screen& s,const Card& card,std::u32string_view text){
        const auto& face=card.font==4?departure::narrationFont:smallFont;
        int height=card.font==4?departure::narrationHeight:smallHeight;
        int y=card.y;
        while(!text.empty()){
            size_t end=std::min(text.find(U'\n'),text.size());
            while(end>1&&Screen::textWidth(face,text.substr(0,end))>314){
                auto space=text.rfind(U' ',end-1);
                end=space==text.npos?end-1:space;
            }
            auto row=text.substr(0,end);
            int x=160-Screen::textWidth(face,row)/2;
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
        int i=current(s.mode4);
        if(i>=0)lettering(s,cards[i],cards[i].variants[choices[i]]);
    }
};
}
