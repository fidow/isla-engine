#pragma once
#include <array>
#include <deque>
#include <span>
#include <string_view>

namespace lookout::departure {
// OC 494 y 872. El embarque tiene prioridad sobre la noticia del secuestro.
enum class Destination { Town, Kidnapping, Boarding };
constexpr Destination destination(bool trials,bool letter,bool ship,bool otis,bool carla,bool meathook){
    if(!trials)return Destination::Town;
    if(ship&&otis&&carla&&meathook)return Destination::Boarding;
    return letter?Destination::Town:Destination::Kidnapping;
}

// OC 859–861. El orden de entrega se conserva en las dos páginas de inventario.
struct Leaflet {
    int id;
    const char32_t* label;
    const char* title;
};
inline constexpr std::array<Leaflet,3> leaflets{{
    {859,U"folleto de Stan I","leaflet1"},
    {860,U"folleto de Stan II","leaflet2"},
    {861,U"folleto de Stan III","leaflet3"}
}};
inline constexpr auto navigationLeaflet=leaflets[1];

// LS 200. La vista consume cada intervención cuando ha mostrado todas sus páginas.
// Las fases sin texto esperan la animación correspondiente antes de avanzar.
struct Boarding {
    enum class Phase { Idle, Handover, OtisArrives, AskOtis, OtisReply, CarlaArrives,
                       AskCarla, CarlaReply, MeathookArrives, Crew, Title, Crossing, Deck };
    enum class Speaker { Guybrush, Stan, Otis, Carla, Meathook, Narrator };
    struct Line { Speaker speaker; std::string_view key; };
    static constexpr std::array<std::string_view,4> otis{"friend","liar","join","tillie"};
    static constexpr std::array<std::string_view,4> carla{"attitude","carla","store","cow"};
    static constexpr std::array<int,10> leftBehind{402,410,630,586,331,373,374,375,376,377};
    Phase phase=Phase::Idle;
    std::deque<Line> lines;
    // LS 200 0A33 salta a 0A82 sin instalar el salto de 0A5C.
    bool carlaOverride=false;
    bool protectedReply()const{
        return !carlaOverride&&phase>=Phase::CarlaReply&&phase<=Phase::Crew;
    }
    std::span<const std::string_view> options()const{
        if(!lines.empty())return {};
        if(phase==Phase::AskOtis)return otis;
        if(phase==Phase::AskCarla)return carla;
        return {};
    }
    void start(){
        using enum Speaker;
        if(phase!=Phase::Idle)return;
        phase=Phase::Handover;
        for(auto key:{"welcome","offers","noDeal","course","beauty","elegant","floating","moment",
                      "changedMind","keep","refund","sell","deal","right","bye","luck","enjoy",
                      "leaving","manual","gift","stans"}){
            std::string_view name=key;
            bool caption=name=="elegant"||name=="floating"||name=="moment";
            lines.push_back({caption?Narrator:Stan,name});
        }
        lines.push_back({Guybrush,"warranty"});
    }
    bool choose(int index){
        using enum Speaker;
        auto choices=options();
        if(index<0||index>=int(choices.size()))return false;
        lines.push_back({Guybrush,choices[index]});
        if(phase==Phase::AskOtis){
            phase=Phase::OtisReply;
            if(index==1||index==3){
                lines.push_back({Otis,"stop"});
                lines.push_back({Otis,"help"});
            }else lines.push_back({Otis,"opportunity"});
        }else{
            phase=Phase::CarlaReply;
            carlaOverride=index!=3;
            lines.push_back({Carla,index==3?"retort":"warning"});
            lines.push_back({Carla,"junk"});
            lines.push_back({Carla,"berth"});
        }
        return true;
    }
    void advance(){
        using enum Phase;
        using enum Speaker;
        if(!lines.empty()){
            lines.pop_front();
            if(!lines.empty())return;
        }
        switch(phase){
            case Handover:phase=OtisArrives;break;
            case OtisArrives:phase=AskOtis;lines={{Otis,"otis"}};break;
            case OtisReply:phase=CarlaArrives;break;
            case CarlaArrives:phase=AskCarla;lines={{Guybrush,"money"},{Carla,"pay"}};break;
            case CarlaReply:phase=MeathookArrives;break;
            case MeathookArrives:
                phase=Crew;
                lines={{Meathook,"boy"},{Meathook,"luggage"},{Carla,"happening"},
                       {Otis,"whereShip"},{Meathook,"whereCrew"},{Guybrush,"hard"}};
                break;
            case Crew:phase=Title;break;
            case Title:phase=Crossing;lines={{Narrator,"sailing"},{Narrator,"plan"}};break;
            case Crossing:phase=Deck;break;
            default:break;
        }
    }
    void skip(){
        if(protectedReply())return;
        using enum Phase;
        switch(phase){
            case Handover:case OtisArrives:phase=AskOtis;break;
            case OtisReply:phase=CarlaArrives;break;
            case CarlaReply:case MeathookArrives:case Crew:phase=Title;break;
            case Title:case Crossing:phase=Deck;break;
            default:return;
        }
        lines.clear();
    }
};
}
