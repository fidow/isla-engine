#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"

namespace lookout::workshop {
// La prueba tiene su propia pantalla y actor. No modifica la partida ni sus guardados.
struct Preview {
    Screen screen{palette,foreground,font};
    Actor hero{guybrush,{0,0},Front};
    int index=-1,ticks=0;
    const Hotspot* target=nullptr;
    bool active()const{return index>=0;}
    const Room& room()const{return *rooms.at(index).second;}
    void close(){index=-1;target=nullptr;hero.path.clear();}
    void open(int number=0){
        if(rooms.empty())return;
        index=(number+int(rooms.size()))%int(rooms.size());
        ticks=0;
        const auto& r=room();
        const auto& entry=r.objects.front();
        hero.pos=nearest(r.map,entry.approach).point;
        hero.facing=Direction(entry.facing);
        target=nullptr;hero.path.clear();hero.tick=0;
        screen.camera=std::clamp(hero.pos.x-160,0,std::max(0,r.background.width-320));
    }
    void click(Point p){
        if(p.x<0||p.x>=320||p.y<0||p.y>=200)return;
        if(p.y>=144){
            if(p.y>=179){
                if(p.x<102)open(index-1);
                else if(p.x>=218)open(index+1);
                else close();
            }
            return;
        }
        p.x+=screen.camera;
        target=nullptr;
        for(const auto& obj:room().objects){
            if(obj.id!=0&&obj.contains(p)){target=&obj;break;}
        }
        if(target&&target->interactAtDistance)hero.path.clear();
        else hero.walk(room().map,target?target->approach:p);
    }
    void step(){
        ++ticks;
        hero.step();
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
    void drawActors(){
        for(const auto& actor:actors.at(index)){
            const auto& suit=*actor.costume;
            int side=actor.action%4,pose=actor.action/4;
            // Las poses 1 a 3 ya seleccionan base, marcha o reposo.
            Actor sample{suit,actor.pos,Direction(side),{},ticks,pose};
            sample.renderActions(screen,0,255,0,suit,0,nullptr,false,0,0,{},pose>3);
        }
    }
    void draw(){
        const auto& r=room();
        screen.palette=r.colors;screen.mask=r.mask;screen.background(r.background,0);
        drawActors();
        auto area=nearest(r.map,hero.pos).area;
        if(area>=0){
            const auto& a=r.map.areas.at(area);
            hero.render(screen,0,r.actorScale(a,hero.pos.y),a.depth,false);
        }
        std::fill(screen.pixels.begin()+320*144,screen.pixels.end(),0xff091d32);
        screen.label(rooms[index].first,{5,148},14);
        if(target)screen.label(target->name,{5,162},15);
        else screen.label(U"Pulsa para caminar",{5,162},15);
        screen.label(U"< Anterior",{5,183},11);
        screen.label(U"Salir",{142,183},14);
        screen.label(U"Siguiente >",{228,183},11);
    }
};
}
