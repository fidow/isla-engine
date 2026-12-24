#pragma once
#include "game/debug_melee.hpp"
#include "game/debug_isla.hpp"

namespace lookout::debug {
struct Navigator {
    std::unique_ptr<Coast> original;
    bool pausedBefore=false,open=false,error=false;
    bool inventory=false,mode4=false;
    std::optional<Inspector> inspector;
    static constexpr int inspectButton=25,previousPage=26,nextPage=27;
    void inspect(const Coast& g){
        if(inspector){inspector.reset();return;}
        auto& snapshot=inspector.emplace();
        snapshot.scene(g,active());
        snapshot.ship(g);
        inspectMelee(g,snapshot);
        inspectIsland(g,snapshot);
    }
    void changePanel(){
        inspector.reset();
        if(!active())return;
        inventory=!inventory;
        row=0;
    }
    static constexpr int tabs=14;
    static constexpr int boundaries[]={8,44,84,117,144,177,212,241,277,312};
    static_assert(std::size(destinations)==tabs*6);
    static_assert(std::size(boundaries)==tabs-4);
    int tab=0,row=0,current=0;
    std::string slot;
    int count()const{return std::min(6,int(std::size(destinations))-tab*6);}
    bool active()const{return bool(original);}
    bool jump(std::unique_ptr<Coast>& scene,bool& paused,int index){
        if(index<0||index>=int(std::size(destinations)))return false;
        auto next=create(destinations[index]);
        if(!next){error=open=true;return false;}
        if(!active()){
            original=std::move(scene);
            pausedBefore=paused;
        }
        inspector.reset();
        scene=std::move(next);
        inventory=false;
        current=index;
        tab=index/6;row=index%6;
        error=open=paused=false;
        return true;
    }
    void resume(std::unique_ptr<Coast>& scene,bool& paused){
        if(active()){
            scene=std::move(original);
            paused=pausedBefore;
            slot.clear();
        }
        inspector.reset();
        inventory=error=open=false;
    }
    int hit(Point p)const{
        if(inspector){
            if(p.x>=232&&p.x<312&&p.y>=3&&p.y<22)return 17;
            if(p.y<175||p.y>=197||p.x<8||p.x>=312)return -1;
            return p.x<98?previousPage:p.x>=222?nextPage:inspectButton;
        }
        if(p.x>=8&&p.x<108&&p.y>=3&&p.y<21)return 23;
        if(active()&&p.x>=114&&p.x<223&&p.y>=3&&p.y<21)return 15;
        if(inventory&&p.y>=24&&p.y<42)return -1;
        if(p.x<8||p.x>=312)return -1;
        if(!inventory&&p.x<63&&p.y>=155&&p.y<173)return 22;
        if(!inventory&&p.x>=63&&p.x<111&&p.y>=155&&p.y<173)return 21;
        if(!inventory&&p.x>=111&&p.x<164&&p.y>=155&&p.y<173)return 20;
        if(!inventory&&p.x>=164&&p.x<229&&p.y>=155&&p.y<173)return 19;
        if(!inventory&&p.x>=229&&p.y>=155&&p.y<173)return 18;
        if(p.y>=45&&p.y<(inventory?171:153))return (p.y-45)/18;
        if(p.y>=24&&p.y<42)for(int i=0;i<tabs-5;++i)if(p.x<boundaries[i+1])return 6+i;
        if(p.y>=3&&p.y<21&&p.x>=232)return 17;
        if(p.y>=175&&p.y<197)return p.x<66?24:p.x>=228?inspectButton:16;
        return -1;
    }
    static std::u32string number(int n){
        auto value=std::to_string(n);
        return {value.begin(),value.end()};
    }
    void draw(Coast& g)const{
        auto& s=g.screen;
        auto previous=s.palette;
        s.palette=palette;
        auto rect=[&](int x,int y,int w,int h,unsigned color){
            for(int i=y;i<y+h;++i)std::fill_n(s.pixels.begin()+320*i+x,w,color);
        };
        if(!open){
            if(g.location==Location::Maze&&g.hero.path.empty())g.landing.atlas.caves.hint(s,g.hero.pos);
            // Dejar libre la primera línea para los diálogos y las indicaciones.
            auto& text=g.landing.text;
            auto stage=g.landing.atlas.wedding.finale.stage;
            // En el retrato final la voz de Guybrush comienza en (220,8).
            bool portrait=stage>=departure::Finale::Portrait&&stage<departure::Finale::Credits&&
                          !text.empty()&&text.current().voice==Voice::Player&&!text.current().text.empty();
            bool topUsed=(g.location==Location::Maze&&!text.empty())||portrait||
                         g.carla.phase==duel::carla::Visit::Phase::Greeting;
            int y=topUsed?189:0;
            rect(270,y,50,11,0xff121931);
            s.label(U"DBG  F8",{273,y+1},14);
            s.palette=previous;
            return;
        }
        s.pixels.fill(0xff0a1021);
        if(inspector){
            const auto& page=inspector->pages.at(inspector->index);
            rect(8,3,222,19,0xff214452);
            s.label(page.title,{14,8},14);
            auto count=number(inspector->index+1)+U"/"+number(int(inspector->pages.size()));
            s.label(count,{224-s.textWidth(count),8},11);
            s.label(U"Cerrar  F8",{238,8},15);
            int y=32;
            for(const auto& item:page.fields){
                rect(8,y-3,304,15,0xff141e36);
                s.label(item.name,{14,y},15);
                s.label(item.value,{204,y},item.ink);
                y+=16;
            }
            rect(8,175,88,21,0xff304879);
            rect(98,175,122,21,0xff214452);
            rect(222,175,90,21,0xff304879);
            s.label(U"< Anterior",{16,181},15);
            s.label(U"Menú  V / Esc",{112,181},14);
            s.label(U"Siguiente >",{230,181},15);
            s.palette=previous;
            return;
        }
        rect(8,3,100,17,0xff214452);
        s.label(mode4?U"C  Modo 4":U"C  VGA",{14,7},14);
        s.label(U"Cerrar  F8",{238,7},15);
        if(active()){
            rect(114,3,109,17,0xff214452);
            s.label(inventory?U"Destinos  I":U"Objetos  I",{127,7},14);
        }
        if(inventory){
            rect(8,24,304,17,0xff304879);
            s.label(U"Añadir al inventario de prueba",{14,28},15);
            auto items=grants(g);
            for(int i=0;i<int(items.size());++i){
                int y=45+i*18;
                rect(8,y,304,17,i==row?0xff324368:0xff141e36);
                s.label(number(i+1),{16,y+4},14);
                s.label(items[i].label,{36,y+4},15);
                auto action=items[i].preview?(items[i].owned?U"Espera":U"Probar")
                          :items[i].toggle?(items[i].owned?U"Apagar":U"Encender")
                                           :(items[i].owned?U"Ya tienes":U"+ Añadir");
                s.label(action,{242,y+4},items[i].owned?11:14);
            }
            if(items.size()>6)s.label(U"Saldo: "+number(g.purse.balance),{213,28},11);
            else s.label(U"Saldo: "+number(g.purse.balance)+U"   F8 para jugar",{12,159},11);
        }else{
        constexpr std::u32string_view chapters[]{U"Mêlée",U"Equipo",U"Viaje",U"Isla",U"Rutas",U"Aldea",U"Ídolo",U"Llave",U"Lava"};
        for(int i=0;i<tabs-5;++i){
            int x=boundaries[i],w=boundaries[i+1]-x-1;
            rect(x,24,w,17,i==tab?0xff304879:0xff162442);
            if(i==tab)rect(x,39,w,2,0xffffd36d);
            s.label(chapters[i],{x+std::max(1,(w-s.textWidth(chapters[i]))/2),28},i==tab?14:15);
        }
        rect(8,155,54,17,tab==13?0xff304879:0xff162442);
        s.label(U"Final",{19,159},tab==13?14:15);
        rect(63,155,47,17,tab==12?0xff304879:0xff162442);
        s.label(U"Boda",{74,159},tab==12?14:15);
        rect(111,155,52,17,tab==11?0xff304879:0xff162442);
        s.label(U"Ra\u00edz",{123,159},tab==11?14:15);
        rect(164,155,64,17,tab==10?0xff304879:0xff162442);
        s.label(U"Capit\u00e1n",{171,159},tab==10?14:15);
        rect(229,155,83,17,tab==9?0xff304879:0xff162442);
        s.label(U"Fantasmas",{240,159},tab==9?14:15);
        for(int i=0;i<count();++i){
            auto& d=destinations[tab*6+i];
            int y=45+i*18;
            rect(8,y,304,17,i==row?0xff324368:0xff141e36);
            if(i==row)rect(8,y,3,17,0xffffd36d);
            s.label(number(i+1),{16,y+4},14);
            s.label(d.title,{36,y+4},15);
            s.label(U"Sala "+number(d.stop==FinalMap?85:d.room==Location::LastYard?59:d.room==Location::ReturnStreet?35:d.room==Location::ReturnHigh?34:int(d.room)),{250,y+4},11);
        }
        if(error)s.label(U"Error",{14,181},14);
        }
        rect(8,175,56,21,0xff304879);
        s.label(s.lights?U"L Luz":U"L Sin luz",{11,181},s.lights?14:15);
        rect(66,175,160,21,0xff214452);
        s.label(active()?U"Volver a mi partida   F9":U"Continuar partida   Esc",{70,181},15);
        rect(228,175,84,21,0xff304879);
        s.label(U"Variables V",{233,181},11);
        s.palette=previous;
    }
};
}
