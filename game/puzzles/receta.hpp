#pragma once
#include "game/rooms/isla.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::departure {
constexpr bool onShip(Location room){
    using enum Location;
    return room==Cabin||room==Deck||room==Mast||room==Passage||room==Galley||room==Hold;
}

// OC 87 bloquea el paso 10. Se mantiene la conexión del escritorio por 8 y 9.
inline const Room& cabinWithChest(){
    static const WalkMap map=[]{
        auto result=cabin::scene.map;
        result.areas.at(10).flags|=128;
        for(int from:{0,1})for(auto& path:result.routes.at(from)){
            if(path.next==10&&path.first!=10)path.next=from==0?8:9;
        }
        return result;
    }();
    const auto& base=cabin::scene;
    static const Room scene{base.background,base.mask,base.colors,map,base.scaling,base.objects};
    return scene;
}

struct Supplies {
    bool pantry=false,cereal=false,prize=false,identified=false;
    bool cupboard=false,moved=false,open=false,paper=false;
    bool flag=false,pan=false,locker=false,wine=false;
    bool reading=false,carryingBox=false;
    int chewing=0;
    bool busy()const{return reading||carryingBox||chewing;}
    std::string encode()const{
        std::string bits;
        for(bool item:{pantry,cereal,prize,identified,cupboard,moved,open,paper,flag,pan,locker,wine})
            bits+=item?'1':'0';
        return bits;
    }
    bool decode(std::string_view bits,bool aboard){
        if(bits.size()!=12||bits.find_first_not_of("01")!=bits.npos)return false;
        if(!aboard&&bits.find('1')!=bits.npos)return false;
        int i=0;
        for(bool* item:{&pantry,&cereal,&prize,&identified,&cupboard,&moved,&open,&paper,&flag,&pan,&locker,&wine})
            *item=bits[i++]=='1';
        return (!prize||cereal)&&(!identified||prize)&&(!cupboard||prize)&&(!moved||prize)
            &&(!open||moved)&&(!paper||moved);
    }
    void eat(){
        if(!prize&&!chewing){cereal=true;chewing=65;}
    }
    const Hotspot* hit(const Room& room,Point p,bool pen,bool ink)const{
        // La caja y el baúl se superponen con sus respectivos armarios.
        const Hotspot* parent=nullptr;
        for(auto& obj:room.objects){
            if(!obj.contains(p))continue;
            switch(obj.id){
                case 81:if(!pen)return &obj;break;
                case 88:if(pen&&!ink)return &obj;break;
                case 83:if(moved)return &obj;break;
                case 85:case 181:parent=&obj;break;
                case 87:if(cupboard&&!moved)return &obj;break;
                case 182:case 969:if(pantry&&!cereal)return &obj;break;
                case 183:if(!pan)return &obj;break;
                case 251:if(!flag)return &obj;break;
                case 94:case 176:case 82:case 89:case 90:case 93:case 96:case 97:case 107:
                case 109:case 110:case 111:case 112:case 165:case 184:case 250:
                case 261:case 262:case 266:return &obj;
            }
        }
        return parent;
    }
    void scroll(Screen& s)const{
        auto& page=recipe::scene;
        s.camera=0;s.palette=page.colors;s.mask=page.mask;s.background(page.background,0);
        int i=0;
        for(auto& line:lines.at("recipe")){
            int x=i>=4&&i<=16?74:(320-s.textWidth(line))/2;
            s.label(line,{x,25+i*8},0);
            ++i;
        }
    }
    void foreground(Screen& s,Point actor)const{
        if(!moved||actor.y>128)return;
        // Sólo los píxeles del baúl tapan al actor que está detrás.
        const auto& tile=open?cabin::img84:cabin::img83;
        const auto& bg=cabin::scene.background;
        for(int y=0;y<tile.height;++y)for(int x=0;x<tile.width;++x){
            int at=(112+y)*320+144+x;
            auto color=tile.pixels[y*tile.width+x];
            if(color!=bg.pixels[at])s.pixels[at]=s.palette[color];
        }
    }
    void draw(Screen& s,Location location,int tick)const{
        using enum Location;
        if(location==Cabin){
            if(cupboard){
                s.tile(cabin::img85,{264,80},0);
                s.tile(cabin::img86,{280,80},0);
                if(moved||carryingBox)s.tile(cabin::img87,{280,96},0);
            }
            if(moved)s.tile(open?cabin::img84:cabin::img83,{144,112},0);
        }else if(location==Galley){
            bool phase=(tick/2)%2;
            s.tile(phase?galley::img177:galley::img178,{176,96},0);
            s.tile(phase?galley::img179:galley::img180,{184,112},0);
            if(pantry){
                s.tile(galley::img181,{48,40},0);
                if(cereal)s.tile(galley::img182,{72,72},0);
            }
            if(pan)s.tile(galley::img183,{88,96},0);
        }else if(location==Hold&&locker)s.tile(hold::img96,{272,112},0);
        else if(location==Mast&&!flag)Actor{banner,{151,67},Front,{},tick,6}.render(s,0,255,false);
    }
};
}
