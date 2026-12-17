#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"
#include <memory>

namespace lookout::workshop {
// La prueba tiene su propia pantalla y actor. No modifica la partida ni sus guardados.
struct Preview {
    Screen screen{palette,foreground,font};
    Actor hero{guybrush,{0,0},Front};
    int index=-1,ticks=0;
    const Hotspot* target=nullptr;
    enum class Phase {Idle,Approach,Greeting,Menu,Question,Answer};
    Phase phase=Phase::Idle;
    const Placement* speaker=nullptr;
    Point meeting{};
    int choice=0;
    void finish(){
        if(phase==Phase::Approach)hero.path.clear();
        speaker=nullptr;
        phase=Phase::Idle;
    }
    void advance(){
        if(phase==Phase::Question)phase=Phase::Answer;
        else if(phase==Phase::Greeting||phase==Phase::Answer){
            if(speaker->dialogue.choices.empty())finish();
            else phase=Phase::Menu;
        }
    }
    void choose(int row){
        if(phase!=Phase::Menu||row<0)return;
        if(row==3){finish();return;}
        if(row>=int(speaker->dialogue.choices.size()))return;
        choice=row;
        phase=Phase::Question;
    }
    const Placement* hit(Point p){
        auto& cast=actors.at(index);
        if(cast.empty())return nullptr;
        std::array<Color,256> solid;
        solid.fill(0xffffffff);
        auto buffer=std::make_unique<Screen>(solid.data(),room().mask,font);
        auto& probe=*buffer;
        probe.camera=screen.camera;
        for(auto it=cast.rbegin();it!=cast.rend();++it){
            if(it->dialogue.name.empty())continue;
            drawActor(probe,*it);
            if(probe.pixels[p.y*320+p.x]||
                (std::abs(p.x+screen.camera-it->pos.x)<=6&&std::abs(p.y-it->pos.y)<=5))return &*it;
        }
        return nullptr;
    }
    void drawDialogue(){
        const auto& d=speaker->dialogue;
        if(phase==Phase::Menu){
            for(int i=0;i<int(d.choices.size());++i){
                auto text=std::u32string(1,char32_t(U'1'+i))+U". "+d.choices[i].question;
                while(screen.textWidth(text)>291)text.pop_back();
                if(text.size()<3+d.choices[i].question.size())text+=U"...";
                screen.label(text,{5,146+14*i},15);
            }
            screen.label(U"4. Terminar",{5,188},11);
            return;
        }
        bool asking=phase==Phase::Question;
        auto at=asking?hero.pos:speaker->pos;
        const auto& line=phase==Phase::Greeting?d.greeting:
            (asking?d.choices[choice].question:d.choices[choice].answer);
        screen.speech(line,at.x-screen.camera,at.y-53,asking?15:14);
        screen.label(asking?U"Guybrush":d.name,{5,149},14);
        screen.label(U"Continuar >",{5,181},11);
    }
    bool active()const{return index>=0;}
    const Room& room()const{return *rooms.at(index).second;}
    void close(){finish();index=-1;target=nullptr;hero.path.clear();}
    void open(int number=0){
        if(rooms.empty())return;
        index=(number+int(rooms.size()))%int(rooms.size());
        finish();ticks=0;
        const auto& r=room();
        const auto& entry=r.objects.front();
        hero.pos=nearest(r.map,entry.approach).point;
        hero.facing=Direction(entry.facing);
        target=nullptr;hero.path.clear();hero.tick=0;
        screen.camera=std::clamp(hero.pos.x-160,0,std::max(0,r.background.width-320));
    }
    void click(Point p){
        if(p.x<0||p.x>=320||p.y<0||p.y>=200)return;
        if(phase==Phase::Menu){
            if(p.y>=144)choose((p.y-144)/14);
            return;
        }
        if(speaker&&phase!=Phase::Approach){advance();return;}
        if(p.y>=144){
            if(p.y>=179){
                if(p.x<102)open(index-1);
                else if(p.x>=218)open(index+1);
                else close();
            }
            return;
        }
        finish();
        target=nullptr;
        if(auto actor=hit(p)){
            auto at=actor->pos;
            at.x+=hero.pos.x<=at.x?-24:24;
            auto stop=nearest(room().map,at);
            if(stop.area<0)return;
            meeting=stop.point;
            hero.walk(room().map,meeting);
            speaker=actor;
            phase=Phase::Approach;
            return;
        }
        p.x+=screen.camera;
        for(const auto& obj:room().objects){
            if(obj.id!=0&&obj.contains(p)){target=&obj;break;}
        }
        if(target&&target->interactAtDistance)hero.path.clear();
        else hero.walk(room().map,target?target->approach:p);
    }
    void step(){
        ++ticks;
        hero.step();
        if(phase==Phase::Approach&&hero.path.empty()){
            if(hero.pos!=meeting)finish();
            else {
                hero.facing=hero.pos.x<speaker->pos.x?Right:Left;
                phase=Phase::Greeting;
            }
        }
        if(target&&hero.path.empty()){
            hero.facing=Direction(target->facing);
            auto exit=exits.find({index,target->id});
            if(exit!=exits.end()){
                const auto arrival=nearest(room().map,target->approach);
                if(target->interactAtDistance||(arrival.area>=0&&hero.pos==arrival.point)){
                    open(exit->second);
                    return;
                }
            }
        }
        int goal=std::clamp(hero.pos.x-160,0,std::max(0,room().background.width-320));
        screen.camera+=std::clamp(goal-screen.camera,-6,6);
    }
    void drawActor(Screen& out,const Placement& actor){
            const auto& suit=*actor.costume;
            int side=actor.action%4,pose=actor.action/4;
            // Las poses 1 a 3 ya seleccionan base, marcha o reposo.
            Actor sample{suit,actor.pos,Direction(side),{},ticks,pose};
            sample.renderActions(out,0,255,0,suit,0,nullptr,false,0,0,{},pose>3);
    }
    void draw(){
        const auto& r=room();
        screen.palette=r.colors;screen.mask=r.mask;screen.background(r.background,0);
        for(const auto& actor:actors.at(index))drawActor(screen,actor);
        auto area=nearest(r.map,hero.pos).area;
        if(area>=0){
            const auto& a=r.map.areas.at(area);
            hero.render(screen,0,r.actorScale(a,hero.pos.y),a.depth,false);
        }
        std::fill(screen.pixels.begin()+320*144,screen.pixels.end(),0xff091d32);
        if(speaker&&phase!=Phase::Approach){drawDialogue();return;}
        screen.label(rooms[index].first,{5,148},14);
        if(speaker)screen.label(speaker->dialogue.name,{5,162},15);
        else if(target)screen.label(target->name,{5,162},15);
        else screen.label(U"Pulsa para caminar",{5,162},15);
        screen.label(U"< Anterior",{5,183},11);
        screen.label(U"Salir",{142,183},14);
        screen.label(U"Siguiente >",{228,183},11);
    }
};
}
