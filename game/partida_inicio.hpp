#pragma once
#include "game/rooms/costa.hpp"
#include <sstream>

namespace lookout {
// La velocidad seleccionada al comenzar cada página determina su duración.
// Guardar los tiempos permite reconstruir la corrutina sin serializar punteros.
inline std::string saveOpening(const Coast& game){
    std::ostringstream out;
    out<<"ISLA 23 "<<int(game.location)<<" @OPENING "<<game.openingSteps<<' '
       <<game.openingSkipped<<' '<<game.chapterTicks<<' '<<game.openingDurations.size();
    for(int ticks:game.openingDurations)out<<' '<<ticks;
    out<<'\n';
    return out.str();
}

inline bool readOpening(std::istream& in,int room,Coast& game){
    std::string tag;
    bool skipped;
    int steps,chapter,count;
    if(!(in>>tag>>steps>>skipped>>chapter>>count)||tag!="@OPENING"
       ||steps<0||count<0||chapter<0||chapter>chapterDuration())return false;
    bool title=room==int(Location::Chapter);
    if((!title&&room!=int(Location::Lookout))||title!=(chapter>0)
       ||(!title&&skipped))return false;
    size_t pages=0;
    for(const auto& part:opening)pages+=part.size();
    if(size_t(count)>pages)return false;
    std::vector<int> durations(count);
    for(auto& duration:durations)if(!(in>>duration)||duration<1)return false;
    if(in>>tag)return false;
    for(int t=0;t<steps;++t){
        if(game.openingScene.done())return false;
        size_t n=game.openingDurations.size();
        game.step();
        if(game.openingDurations.size()==n)continue;
        if(n>=durations.size())return false;
        int chars=0;
        for(const auto& line:game.openingLines())chars+=int(line.size());
        bool valid=false;
        for(int inc=0;inc<=9;++inc)
            if(isla::ScriptClock::message(chars,inc)==durations[n])valid=true;
        if(!valid)return false;
        game.openingDurations[n]=game.remaining=durations[n];
    }
    if(game.openingDurations!=durations)return false;
    if(skipped){
        if(game.openingScene.done())return false;
        game.skip();
    }
    if(int(game.location)!=room)return false;
    if(title)while(game.chapterTicks>chapter)game.step();
    return true;
}
}
