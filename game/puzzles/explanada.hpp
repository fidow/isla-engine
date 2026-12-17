#pragma once
#include "game/cinematics/luces_cueva.hpp"

namespace lookout::departure {
struct PlazaGate {
    using L=Location;
    enum Phase { Idle, Opening, Closing, Copying, Ear, Mouth, Down, Up, Mushrooms };
    Phase phase=Idle;
    bool opened=false,mushrooms=false;
    bool held=false,latched=false,signedArt=false;
    int frame=0,arrival=0;
    Actor ape{monkey,{208,134},Right,{}};
    static bool here(L l){return l==L::HellHall||l==L::Plaza||l==L::Sanctuary;}
    bool busy()const{return phase!=Idle;}
    static void say(Dialogue& text,const char* key,int page=-1){VillageVisit::say(text,key,0,page);}
    const Hotspot* hit(L l,Point p,const VillageVisit& tribe)const{
        const Hotspot* fallback=nullptr;
        for(auto& o:findRoom(int(l))->objects){
            if(!o.contains(p))continue;
            int id=o.id;
            if(l==L::HellHall)return &o;
            if(l==L::Sanctuary){
                if(id==738&&(tribe.idol||tribe.accepted))continue;
                if(id==742)fallback=&o;
                else return &o;
            }else{
                if(id==62&&latched)return &o;
                if(id==149&&!latched)return &o;
                if(id==160&&latched)fallback=&o;
                if(id==138||id==139||id==958||(id>=141&&id<=144)||(id>=157&&id<=159))return &o;
            }
        }
        return fallback;
    }
    static Verb prefer(int id){
        if(id==149)return Verb::Pull;
        if(id==738)return Verb::Take;
        if(id==732||id==731||id==733||id==139||id==160)return Verb::Walk;
        return Verb::Look;
    }
    void begin(Phase p){phase=p;frame=0;}
    bool passage(L& l,Actor& hero,int& pending,Dialogue& text){
        if(phase==Ear){
            if(++frame==108){
                l=L::Plaza;
                hero.pos=nearest(plaza::scene.map,{876,80}).point;
                hero.facing=Left;begin(Mouth);
            }
            return true;
        }
        if(phase==Mouth){
            if(++frame>=27){opened=true;begin(Idle);}
            return true;
        }
        if(l!=L::HellHall)return false;
        if(phase==Down||phase==Up){
            if(++frame>=40){
                if(phase==Up){
                    l=L::Plaza;hero.pos=nearest(plaza::scene.map,{808,92}).point;
                    hero.facing=Front;
                }else{
                    hero.pos=nearest(hall::scene.map,hall::approach731).point;
                    hero.facing=Right;
                }
                begin(Idle);
            }
            return true;
        }
        if(phase==Mushrooms){
            hero.step(8,2);
            if(hero.path.empty()){
                mushrooms=true;hero.facing=Right;
                say(text,"hallMushrooms",0);begin(Idle);
            }
            return true;
        }
        if(!mushrooms&&hero.pos.x>160){
            pending=0;hero.walk(hall::scene.map,{300,120});begin(Mushrooms);return true;
        }
        return false;
    }
    void release(Actor& hero,int& pending){
        held=false;hero.path.clear();pending=0;begin(Closing);
    }
    bool step(Actor& hero,int& pending,bool follows,const WalkMap& map){
        if(held&&!hero.path.empty())release(hero,pending);
        if(!busy()){
            if(follows&&!latched){
                if(arrival>0){--arrival;return false;}
                GroveVisit::followLarge(ape,hero,map);
                ape.step(8,2);
            }
            return false;
        }
        ++frame;
        if(phase==Opening&&frame>=9){held=true;hero.pose=0;begin(Idle);}
        else if(phase==Closing&&frame>=6){
            if(!follows){begin(Idle);return true;}
            hero.walk(map,{699,126});
            ape.walk(map,plaza::approach149);
            begin(Copying);
        }else if(phase==Copying){
            if(frame<30)return true;
            hero.step(8,2);ape.step(8,2);
            if(!hero.path.empty()||!ape.path.empty())frame=30;
            else{
                hero.facing=Left;
                if(frame>=58){latched=true;begin(Idle);}
            }
        }
        return true;
    }
    void interact(int id,Verb order,Actor& hero,Dialogue& text,VillageVisit& tribe){
        bool look=order==Verb::Look,take=order==Verb::Take;
        if(id==149){
            if(order==Verb::Pull&&!held){hero.pose=12;begin(Opening);}
            else if(order==Verb::Push||look||order==Verb::Use)say(text,"plazaNose",look?1:order==Verb::Push?0:2);
        }else if(id==958&&look)say(text,"plazaSign");
        else if(id==138&&look)say(text,"plazaHead");
        else if(id==62&&look)say(text,"plazaMonkey",0);
        else if((id==141||id==142)&&look)say(text,id==141?"plazaBones":"plazaOops");
        else if((id==143||id==144)&&look){
            if(!signedArt)say(text,"plazaArtist",0);
            signedArt=true;say(text,"plazaArtist",id-142);
        }else if(id>=157&&id<=159&&look)say(text,"plazaNames",id-157);
        else if(id==738&&!tribe.idol&&!tribe.accepted){
            if(take){tribe.idol=true;say(text,"sanctuarySmall",2);}
            else if(look)say(text,"villageIdol");
        }else if(id==742&&(look||take))say(text,"sanctuaryHead",take?1:0);
        else if(id==744&&look)say(text,"sanctuaryEar");
        else if((id>=734&&id<=741)||id==743){
            if(look||take||order==Verb::Pull||order==Verb::Push)
                say(text,look?"sanctuaryLook":take?"sanctuaryTake":"sanctuaryMove");
        }
    }
    void draw(Screen& s,L l,const Actor& hero,const Actions& actions,const Dialogue& text,
              const VillageVisit& tribe,bool follows,const CaveLighting& lights,bool holding,bool visitorBusy=false,int headTick=0)const{
        auto& room=*findRoom(int(l));
        s.camera=std::clamp(hero.pos.x-160,0,room.background.width-320);
        s.palette=room.colors;
        CaveLighting::Frame colorFrame(s,lights,l==L::HellHall);
        s.mask=room.mask;s.background(room.background,0);
        auto tile=[&](int id){
            auto& [pic,origin]=(l==L::Plaza?plaza::layers:sanctuary::layers).at(id);
            s.tile(pic,origin,0);
        };
        if(l==L::HellHall){
            if(phase==Down||phase==Up){
                int y=phase==Down?33+16*(frame/8):82-16*(frame/8);
                Actor{stairs,{phase==Down?71:64,y},Back,{},5*(frame%8),phase==Down?7:6}.render(s,0,255,false);
                return;
            }
        }else if(l==L::Sanctuary){
            if(tribe.idol||tribe.accepted)tile(738);
        }else{
            if(opened)tile(156);
            else if(phase==Mouth&&frame>=15)tile(151+(frame-15)/2);
            tile(held||latched||phase==Opening||(phase==Copying&&frame>=40)?148:149);
            if(held||latched)tile(147);
            else if(phase==Opening)tile(145+frame/3);
            else if(phase==Closing)tile(146-frame/3);
            else if(phase==Copying&&frame>=49)tile(145+(frame-49)/3);
            if(latched||(phase==Copying&&frame>=31)){
                int pose=latched||frame>=49?9:frame>=37?8:6;
                Actor{climbing,plaza::approach149,Left,{},frame,pose}.render(s,0,255,false);
            }else if(follows&&!arrival)ape.render(s,0,255,false);
        }
        const auto& area=room.map.areas.at(nearest(room.map,hero.pos).area);
        int scale=room.actorScale(area,hero.pos.y);
        if(phase==Ear){
            int pose=frame<26?6:frame<32?7:frame<40?8:frame<100?9:frame<104?10:11;
            // Costume 78 sólo tiene pistas visibles orientadas al frente.
            // La última acción cambia la cabeza y conserva el cuerpo de la anterior.
            int start=pose==6?0:pose==7?26:pose==8?32:pose==9?40:pose==10?100:104;
            if(pose==11){
                s.draw(earKey.atlas,earKey.cells.at(30),hero.pos,false,255,0,false);
                s.draw(earKey.atlas,earKey.cells.at(31+frame-start),hero.pos,false,255,0,false);
            }else Actor{earKey,hero.pos,Front,{},5*(frame-start),pose}.render(s,0,255,false);
        }else if(l==L::HellHall&&holding)
            hero.render(s,0,scale,area.depth,!text.empty(),&navigator,hero.path.empty()?13+Right:17,0,headTick);
        else hero.render(s,0,scale,area.depth,!text.empty()&&text.current().pose!=7);
        if(visitorBusy&&(text.empty()||text.current().pose==7))return;
        if(!text.empty())s.speech(text.current().text,hero.pos.x-s.camera,hero.pos.y-54,15);
        else if(!busy())actions.draw(s,hit(l,{actions.cursor.x+s.camera,actions.cursor.y},tribe),
            l==L::HellHall?ActionColors{4,4,4,14}:ActionColors{});
    }
};
}
