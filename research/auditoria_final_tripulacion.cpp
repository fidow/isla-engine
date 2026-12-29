// Estados por ciclo para auditoria_final_tripulacion.py.
#include "game/debug_menu.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::debug;

static bool run(int script,int absent,int length,int count){
    std::map<int,int> choices;
    for(int i=0;i<count;++i){
        int cycle,verb;std::cin>>cycle>>verb;
        choices[cycle]=verb;
    }
    auto game=create(destinations[GhostTalk]);
    if(!game)return false;
    auto& home=game->landing.atlas.home;
    auto& d=game->landing.text;
    auto& h=game->hero;
    home.withHerman=script==205;
    home.protests=absent;
    home.learned=true;
    d.clear();
    home.resumeCrew(h);
    isla::ScriptRandom random;
    for(int t=0;t<=length;++t){
        if(t)for(int j=0;j<3;++j){
            d.step();
            home.step(h,game->location,d,random);
        }
        if(home.phase==home.PartFour){
            std::cout<<"- "<<t<<"\n";
            return true;
        }
        if(auto pos=choices.find(t);pos!=choices.end()){
            // Local[1] es el verbo, no el índice. SC 32 reasigna las teclas.
            int verb=pos->second,choice=verb-120;
            if(home.phase==home.Rescue){
                if(verb==121)choice=0;
                if(verb>=122)choice=verb-122+int(!home.askedRescue);
            }
            if(home.phase==home.CrewMenu&&verb==122&&home.askedHead)--choice;
            game->key('1'+choice);
        }
        std::cout<<random.first<<' '<<random.second<<' ';
        home.groupActors(h,[&](int id,const Actor& a){
            std::cout<<id<<' '<<a.pos.x<<' '<<a.pos.y<<' '<<int(a.facing)<<' ';
        });
        std::cout<<0;
        if(!d.empty()&&!d.current().text.empty()){
            int who=d.current().pose;
            auto p=home.groupSpeech(who,h,d);
            auto& s=game->screen;
            auto rows=s.speechLines(prologue::smallFont,d.current().text,s.actorSpeechWidth(p));
            std::cout<<' '<<(who?who:1)<<' '<<s.actorSpeechCenter(p)<<' '<<std::max(1,p.y-80);
            bool first=true;
            for(const auto& row:rows){
                if(!first)std::cout<<" 13";
                first=false;
                for(auto letter:row)std::cout<<' '<<int(letter==U'…'?U'^':letter);
            }
        }
        std::cout<<'\n';
    }
    std::cout<<"- 0\n";
    return true;
}

int main(){
    int script,absent,length,count;
    while(std::cin>>script>>absent>>length>>count)
        if(!run(script,absent,length,count))return 1;
    return 0;
}
