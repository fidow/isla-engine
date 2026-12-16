#pragma once
#include "game/cinematics/mono.hpp"

namespace lookout::departure {
// Sala 25. Los sufijos de los textos corresponden a los desplazamientos de LS 213.
struct VillageFavor {
    enum Topic { Opening, Request, Who, Remedy, Details, Caves, Secret, Finished };
    enum Fact { Boat=1, Money=2, Potion=4, Place=8, Entrance=16, Promise=32, Theft=64, Repeated=128 };
    int facts=0;
    int topic=Opening;
    bool shipLost=false;
    bool knows(Fact f)const{return (facts&f)!=0;}
    bool ready()const{return knows(Potion)&&knows(Place);}
    bool valid()const{
        return facts>=0&&facts<256&&(!knows(Entrance)||knows(Place))&&(!knows(Theft)||knows(Potion))
            &&(!knows(Promise)||ready())&&(!knows(Repeated)||knows(Promise));
    }
    static void line(Dialogue& d,int actor,const char* id){
        for(auto& page:lines.at(std::string("favor")+id))
            d.say(actor?Voice::Other:Voice::Player,page,actor);
    }
    static void opening(Dialogue& d,int i){
        d.say(i==4?Voice::Player:Voice::Other,lines.at("villageFavor").at(i),i==4?0:5);
    }
    void start(Dialogue& d,bool lost){
        shipLost=lost;
        if(!knows(Promise)){topic=Opening;opening(d,0);return;}
        topic=Finished;
        line(d,0,"Again0007");
        if(knows(Repeated))line(d,5,"Again0102");
        else{
            facts|=Repeated;
            line(d,5,"Again0033");line(d,0,"Again0070");line(d,5,"Again00A6");line(d,3,"Again00F3");
        }
    }
    std::vector<const FavorChoice*> menu()const{
        std::vector<const FavorChoice*> visible;
        int state=facts|(shipLost?256:0);
        for(const auto& option:favorGraph.at(topic))
            if((state&option.need)==option.need&&!(state&option.exclude))visible.push_back(&option);
        return visible;
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> out;
        for(auto option:menu())out.emplace_back(option->label);
        return out;
    }
    void choose(int i,Dialogue& d){
        auto choices=menu();
        if(!d.empty()||i<0||i>=int(choices.size()))return;
        const auto& choice=*choices[i];
        d.say(Voice::Player,choice.label);
        for(const auto& page:choice.reply)
            d.say(page.actor?Voice::Other:Voice::Player,page.text,page.actor);
        facts|=choice.mark;
        topic=choice.next;
    }
};
}
