#pragma once
#include "game/rooms/cocina.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::estate {
struct Estate {
    static constexpr int petal=670;
    bool asleep=false,open=false,vase=false,study=false,upstairs=false;
    bool raided=false,vaseGone=false,showLoot=false;
    bool seasoned=false,fishSeasoned=false;
    // OC 331 y 378 renombran la ración. Solo OC 331 añade la clase 134.
    static constexpr int meatLabel=1,fishLabel=2;
    int topping=0;
    enum class Phase { Idle, Feed, Notice, Bark };
    Phase phase=Phase::Idle;
    int tick=0;
    unsigned seed=9501;
    struct TrackState {int delay=0,frame=0;};
    std::array<TrackState,std::size(idle)> tracks{};
    int random(int n){
        seed=1664525u*seed+1013904223u;
        return int((seed>>8)%n);
    }
    Estate(){for(auto& t:tracks)t.delay=20+random(21);}
    bool active()const{return phase!=Phase::Idle;}
    const Hotspot* hit(Point p)const{
        auto obj=scene.find(p);
        if(!obj||(!asleep&&obj->id==473))return nullptr;
        if(asleep&&obj->id==475){
            static const auto sleeping=[](){
                auto target=*scene.find({68,130});
                target.name=lines.at("asleep").front();
                return target;
            }();
            return &sleeping;
        }
        return obj;
    }
    // LS 200–202. El centro de cámara y el punto de referencia se dividen
    // por separado en grupos de ocho píxeles antes de calcular el movimiento.
    static Point foregroundPosition(int i,int scroll){
        constexpr int base[]={366,31,16,420,567},reference[]={366,160,160,420,480};
        constexpr int speed[]={5,5,5,6,3},height[]={0,61,143,157,149};
        return {base[i]-speed[i]*((scroll+160)/8-reference[i]/8),height[i]};
    }
    static void foreground(Screen& s){
        for(int i=0;i<5;++i){
            const auto& costume=i==0||i==3?foyer::nearDecor:foyer::farDecor;
            Actor piece{costume,foregroundPosition(i,s.camera),Front,{},0,6+i};
            piece.render(s,0,255,0);
        }
    }
    const Hotspot* foyerHit(Point p,bool brokenWindow=false)const{
        // LS 215 superpone la ventana rota a la puerta 634.
        if(brokenWindow)for(auto& obj:foyer::scene.objects)
            if(obj.id==887&&obj.contains(p))return &obj;
        for(auto& obj:foyer::scene.objects)
            if(obj.contains(p)&&((raided?obj.id==886:obj.id==162)||(obj.id>=630&&obj.id<=634))
               &&!((vase||vaseGone)&&obj.id==630))return &obj;
        return nullptr;
    }
    bool combine(int target,Kitchen& food,woods::State& forest){
        if(!forest.petal)return false;
        int item=target==petal?food.selected:target;
        if((target!=petal&&food.selected!=petal)||(item!=Kitchen::Meat&&item!=Kitchen::Fish)
           ||food.place[item]!=Kitchen::Bag)return false;
        if(item==Kitchen::Meat){
            seasoned=true;
            if(food.cooked[item])topping|=meatLabel;
        }else topping|=fishLabel;
        forest.petal=false;
        food.selected=food.usingItem=-1;
        return true;
    }
    std::u32string title(const Kitchen& food,int item)const{
        if(item==Kitchen::Meat&&seasoned&&(!food.cooked[item]||(topping&meatLabel)))
            return lines.at("seasoned").front();
        if(item==Kitchen::Fish&&(topping&fishLabel))return lines.at("seasonedFish").front();
        return food.title(item);
    }
    void start(Phase action){phase=action;tick=0;}
    void resolve(Kitchen& food){
        // El propietario 15 deja otra ración disponible en la cocina.
        food.place[Kitchen::Meat]=Kitchen::Counter;
        food.cooked[Kitchen::Meat]=false;
        topping&=~meatLabel;
        asleep=seasoned;
        seasoned=false;
        start(asleep?Phase::Notice:Phase::Idle);
    }
    void skip(Kitchen& food){
        if(phase==Phase::Feed)resolve(food);
        else start(Phase::Idle);
    }
    void step(Kitchen& food){
        if(phase==Phase::Notice)return;
        if(phase==Phase::Feed){
            if(++tick>=190)resolve(food);
            return;
        }
        if(phase==Phase::Bark&&++tick>=105)start(Phase::Idle);
        if(asleep)return;
        for(size_t i=0;i<tracks.size();++i){
            auto& t=tracks[i];
            if(t.delay){if(!--t.delay)t.frame=0;}
            else if(++t.frame>=idle[i].ticks){t.frame=idle[i].ticks-1;t.delay=20+random(21);}
        }
    }
    void drawDogs(Screen& screen)const{
        if(open)screen.tile(door,{104,80},0);
        Actor pack{dogs,{68,142},Front,{}};
        if(asleep||(phase==Phase::Feed&&tick>=25)){
            if(asleep){pack.pose=1;pack.tick=0;}
            else if(tick>=145){pack.pose=13;pack.tick=(tick-145)*2;}
            else if(tick>=85){pack.pose=11;pack.tick=(tick-85)*2;}
            else if(tick>=55){pack.pose=10;pack.tick=(tick-55)*2;}
            else if(tick>=25)pack.pose=9;
            if(!asleep&&tick>=145&&!seasoned){pack.pose=11;pack.tick=110;}
            pack.render(screen,0,255,false);
            return;
        }
        // LS 202 anima cada grupo de capas con su propio reloj.
        std::array<int,16> layers;
        layers.fill(-1);
        auto apply=[&](int pose,int frame,bool animatedOnly){
            for(auto& track:dogs.actions.at(4*pose+Front)){
                if(track.frames.empty()||(animatedOnly&&track.frames.size()==1))continue;
                int at=std::min(frame,int(track.frames.size())-1);
                while(at>0&&track.frames[at]<-2)--at;
                int index=track.frames[at];
                if(index>=-1)layers.at(track.layer)=index;
            }
        };
        apply(1,0,false);
        for(size_t i=0;i<tracks.size();++i)
            apply(idle[i].pose,tracks[i].frame,true);
        for(int cell:layers)if(cell>=0)
            screen.draw(dogs.atlas,dogs.cells.at(cell),pack.pos,false,255,0,false);
    }
    void drawFoyer(Screen& screen)const{
        if(open)screen.tile(foyer::img633,{72,48},0);
        if(study)screen.tile(foyer::img632,{168,48},0);
        if(upstairs)screen.tile(foyer::img634,{536,8},0);
        if(raided)screen.tile(foyer::img885,{248,32},0);
        if(vase||vaseGone)screen.tile(foyer::img630,{208,64},0);
    }
    void overlay(Screen& screen)const{
        if(phase==Phase::Notice){
            screen.tile(notice,{56,8},0);
            for(auto& row:labels){
                auto& text=lines.at(row.key).front();
                int x=row.x-(row.x==154?screen.textWidth(text)/2:0);
                screen.label(text,{x,row.y},row.ink);
            }
        }else if(phase==Phase::Bark){
            if(tick<30)screen.speech(lines.at("bark").front(),200,78,15);
            else screen.speech(lines.at("answer").front(),54+(tick/5*37)%61,97+(tick/5*7)%15,tick%10<5?7:15);
        }
    }
};
}
