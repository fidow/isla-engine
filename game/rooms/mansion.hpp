#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/cocina.hpp"
#include "engine/dialogue/dialogue.hpp"
#include <istream>
#include <ostream>

namespace lookout::estate {
struct Estate {
    static constexpr int petal=670;
    // EN 36, 000D. La silueta 968 se reconoce en los regresos a la calle.
    bool yardVisited=false;
    bool asleep=false,open=false,vase=false,study=false,upstairs=false;
    bool raided=false,vaseGone=false,showLoot=false;
    bool seasoned=false,fishSeasoned=false;
    // OC 331 y 378 renombran la ración. Solo OC 331 añade la clase 134.
    static constexpr int meatLabel=1,fishLabel=2;
    int topping=0;
    enum class Phase { Idle, Feed, Notice, Bark };
    Phase phase=Phase::Idle;
    // OC 475 suspende SC 156 durante LS 201. Al leer el cartel ya se
    // ha reanudado, incluso si se tarda en cerrar el aviso.
    bool freezesScripts()const{return phase==Phase::Feed;}
    int tick=0;
    ScriptRandom ambient;
    struct TrackState {int delay=0,frame=-1;};
    std::array<TrackState,std::size(idle)> tracks{};
    // LS 201 deja la acción 11 en las capas que LS 202 aún no ha sustituido.
    int afterMeal=-1;
    int random(int n){
        return ambient(n);
    }
    int rest(){return ScriptClock::delay(20+random(21));}
    void restartDogs(){afterMeal=-1;for(auto& t:tracks)t={rest(),-1};}
    Estate(){restartDogs();}
    void leaveYard(){
        start(Phase::Idle);
        tracks={};afterMeal=-1;
        answerPosition={};answerInk=15;
    }
    void writeDogs(std::ostream& out)const{
        out<<"/D:v3:"<<ambient.first<<':'<<ambient.second;
        for(auto t:tracks)out<<':'<<t.delay<<':'<<t.frame;
        if(afterMeal>=0)out<<":m"<<afterMeal;
    }
    bool readDogs(std::istream& in){
        if(in.get()!='/'||in.get()!='D'||in.get()!=':')return false;
        const bool legacy=in.peek()!='v';
        long long first,second;
        if(legacy){
            if(!(in>>first)||first<0||first>4294967295LL)return false;
            ambient={};
            if(first&&first!=0x80000000LL)ambient.first=unsigned(first);
        }else{
            if(in.get()!='v'||in.get()!='3'||in.get()!=':'||!(in>>first)||in.get()!=':'||!(in>>second))return false;
            auto valid=[](long long n){return n>0&&n<=4294967295LL&&n!=0x80000000LL;};
            if(!valid(first)||!valid(second))return false;
            ambient={unsigned(first),unsigned(second)};
        }
        for(size_t i=0;i<tracks.size();++i){
            auto& t=tracks[i];
            int last=(legacy?2:3)*idle[i].ticks-1;
            if(in.get()!=':'||!(in>>t.delay)||in.get()!=':'||!(in>>t.frame)||
               t.delay<0||t.delay>(legacy?20:21)||t.frame< -1||t.frame>last||
               (t.frame<0&&!t.delay)||(t.delay&&t.frame!=-1&&t.frame!=last))return false;
            if(legacy&&t.frame>=0)t.frame=t.frame==last?3*idle[i].ticks-1:t.frame*3/2;
        }
        afterMeal=-1;
        if(!legacy&&in.peek()==':'){
            in.get();
            if(in.get()!='m'||!(in>>afterMeal)||afterMeal<0||afterMeal>=ScriptClock::delay(40))return false;
            for(auto t:tracks){
                int first=afterMeal+(t.frame<0?t.delay:-t.frame);
                if(first<ScriptClock::delay(20)||first>ScriptClock::delay(40)||first%ScriptClock::cycles(1))return false;
            }
        }
        return in.peek()==' ';
    }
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
    void start(Phase action){
        phase=action;tick=0;
        if(action==Phase::Bark)firstBark=TextSpeed::ticks(int(lines.at("bark").front().size()));
    }
    // LS 201 combina cesiones y retardos. LS 204 espera primero el «Woof.» de Guybrush.
    static constexpr int release=ScriptClock::cycles(6),meal=release+ScriptClock::cycles(12);
    static constexpr int chew=meal+ScriptClock::delay(60),finish=chew+ScriptClock::delay(60);
    static constexpr int sleep=finish+ScriptClock::delay(120),unlock=sleep+ScriptClock::cycles(15);
    static constexpr int noticeAt=unlock+ScriptClock::delay(60),repeat=ScriptClock::cycles(2),answers=15;
    int firstBark=0;
    Point answerPosition{};
    int answerInk=15;
    void removeMeat(Kitchen& food){
        food.place[Kitchen::Meat]=Kitchen::Counter;
        food.cooked[Kitchen::Meat]=false;
        topping&=~meatLabel;
    }
    void resolve(Kitchen& food){
        removeMeat(food);
        asleep=seasoned;
        seasoned=false;
        if(!asleep)restartDogs();
        start(asleep?Phase::Notice:Phase::Idle);
    }
    void skip(Kitchen& food){
        if(phase==Phase::Feed)resolve(food);
        else start(Phase::Idle);
    }
    void answer(){
        answerPosition={54+random(61),97+random(15)};
        answerInk=random(3)?15:7;
    }
    void step(Kitchen& food){
        if(phase==Phase::Notice)return;
        if(afterMeal>=0&&++afterMeal>=ScriptClock::delay(40))afterMeal=-1;
        if(phase==Phase::Feed){
            ++tick;
            if(tick==release)removeMeat(food);
            if(tick==sleep&&!seasoned){resolve(food);afterMeal=0;return;}
            if(tick==unlock)asleep=true;
            if(tick==noticeAt+ScriptClock::cycles(1)){resolve(food);return;}
            if(tick>=meal)return;
        }
        if(phase==Phase::Bark){
            ++tick;
            if(tick>=firstBark+answers*repeat)start(Phase::Idle);
            else if(tick>=firstBark&&(tick-firstBark)%repeat==0)answer();
        }
        if(asleep)return;
        for(size_t i=0;i<tracks.size();++i){
            auto& t=tracks[i];
            if(t.delay){if(!--t.delay)t.frame=0;}
            else if(++t.frame>=ScriptClock::cycles(idle[i].ticks)){
                --t.frame;t.delay=rest();
            }
        }
    }
    Actor dogPack()const{
        Actor pack{dogs,{68,142},Front,{}};
        if(!asleep&&phase==Phase::Feed&&tick>=meal){
            int startTick=meal;
            pack.pose=9;
            if(tick>=sleep){pack.pose=13;startTick=sleep;}
            else if(tick>=finish){pack.pose=11;startTick=finish;}
            else if(tick>=chew){pack.pose=10;startTick=chew;}
            pack.tick=(tick-startTick)/ScriptClock::cycles(1)*5;
        }
        return pack;
    }
    std::array<int,16> idleLayers()const{
        // LS 202 anima cada grupo de capas con su propio reloj.
        std::array<int,16> layers;
        layers.fill(-1);
        auto apply=[&](int pose,int frame,bool animatedOnly){
            for(auto& track:dogs.actions.at(4*pose+Front)){
                if(track.frames.empty()||(animatedOnly&&track.frames.size()==1))continue;
                int size=int(track.frames.size());
                int at=track.loop?frame%size:std::min(frame,size-1);
                while(at>0&&track.frames[at]==-4)--at;
                int index=track.frames[at];
                if(index==-3)index=-1; // 7B avanza el contador y oculta la capa.
                if(index>=-1)layers.at(track.layer)=index;
            }
        };
        if(afterMeal<0)apply(1,0,false);
        else apply(11,(sleep-finish+afterMeal)/ScriptClock::cycles(1),false);
        for(size_t i=0;i<tracks.size();++i)
            if(tracks[i].frame>=0)apply(idle[i].pose,tracks[i].frame/ScriptClock::cycles(1),true);
        return layers;
    }
    void drawDogs(Screen& screen)const{
        if(open)screen.tile(door,{104,80},0);
        auto pack=dogPack();
        if(asleep||pack.pose){
            pack.render(screen,0,255,false);
            return;
        }
        Point offset{};
        for(int cell:idleLayers())if(cell>=0)
            screen.draw(dogs.atlas,dogs.cells.at(cell).positioned(offset),pack.pos,false,255,0,false);
    }
    void drawFoyer(Screen& screen)const{
        if(open)screen.tile(foyer::img633,{72,48},0);
        if(study)screen.tile(foyer::img632,{168,48},0);
        if(upstairs)screen.tile(foyer::img634,{536,8},0);
        if(raided)screen.tile(foyer::img885,{248,32},0);
        if(vase||vaseGone)screen.tile(foyer::img630,{208,64},0);
    }
    void overlay(Screen& screen,Point hero)const{
        if(phase==Phase::Notice||(phase==Phase::Feed&&tick>=noticeAt)){
            screen.tile(notice,{56,8},0);
            if(phase==Phase::Feed)return;
            for(auto& row:labels){
                auto& text=lines.at(row.key).front();
                int x=row.x-(row.x==154?screen.textWidth(text)/2:0);
                screen.label(text,{x,row.y},row.ink);
            }
        }else if(phase==Phase::Bark){
            if(tick<firstBark)screen.actorSpeech(lines.at("bark").front(),hero,15);
            else screen.fixedSpeech(lines.at("answer").front(),answerPosition.x,answerPosition.y,answerInk);
        }
    }
};
}
