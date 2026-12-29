#pragma once
#include "engine/graphics/screen.hpp"
#include <functional>
#include <optional>
#include <span>
namespace isla {
enum class Verb { Open,Close,Push,Pull,Walk,Take,Talk,Give,Use,Look,TurnOn,TurnOff };
struct Button { Verb verb; const char32_t* label; char key; };
inline constexpr Button verbs[]={
    {Verb::Open,U"Abrir",'o'}, {Verb::Close,U"Cerrar",'c'},
    {Verb::Push,U"Empujar",'s'}, {Verb::Pull,U"Tirar",'y'},
    {Verb::Walk,U"Ir a",'w'}, {Verb::Take,U"Coger",'p'},
    {Verb::Talk,U"Hablar a",'t'}, {Verb::Give,U"Dar",'g'},
    {Verb::Use,U"Usar",'u'}, {Verb::Look,U"Mirar",'l'},
    {Verb::TurnOn,U"Encender",'n'}, {Verb::TurnOff,U"Apagar",'f'}
};
struct InventorySlot {
    int id;
    std::u32string name;
    Point origin;
    int end;
    int height=9;
    bool contains(Point p)const{
        return p.x>=(origin.x==261?255:origin.x)&&p.x<end&&p.y>=origin.y&&p.y<origin.y+height;
    }
};
struct ActionColors { int verb=2,selected=2,title=3,hover=14,issued=11; };
struct Actions {
    Verb selected=Verb::Walk;
    Point cursor{-1,-1};
    std::u32string firstItem,link,inventoryTarget;
    int sourceObject=0;
    std::function<bool(int)> allowed;
    std::function<std::optional<Verb>(int)> suggest;
    int inventoryId=0;
    // SC 4 guarda la frase enviada mientras SC 2 acerca al actor.
    std::u32string issued;
    static Point origin(int index){
        constexpr int x[]={2,48,100};
        return {x[index/4],153+9*(index%4)};
    }
    // SC 22. Los doce rótulos tienen ocho filas activas. La separación
    // vertical y el espacio al final de cada palabra no admiten clics.
    using Widths=std::array<int,12>;
    static constexpr Widths verbWidths{26,36,42,26,18,30,43,18,24,28,47,36};
    static int hit(Point p,const Widths& widths=verbWidths){
        if(p.x<2||p.x>=150||p.y<153||p.y>=189||(p.y-153)%9==8)return -1;
        const int index=(p.x>=100?8:p.x>=48?4:0)+(p.y-153)/9;
        return p.x-origin(index).x<widths[index]?index:-1;
    }
    std::u32string sentence(std::u32string_view target,std::u32string_view item={},std::u32string_view link={})const{
        std::u32string line=verbs[int(selected)].label;
        for(auto part:{item,link,target})if(!part.empty()){
            line+=U' ';
            line+=part;
        }
        return line;
    }
    std::u32string title(const Hotspot* obj)const{
        std::u32string_view target;
        if(!inventoryTarget.empty()){
            if(selected!=Verb::Walk&&(!allowed||allowed(inventoryId)))target=inventoryTarget;
        }else if(obj&&obj->id!=sourceObject&&(!allowed||allowed(obj->id)))target=obj->name;
        return sentence(target,firstItem,link);
    }
    void drawCommand(Screen& screen,std::u32string_view title,ActionColors colors={},
                     std::optional<Verb> hint={})const{
        const int hover=hit(cursor);
        for(int i=0;i<12;++i){
            auto& btn=verbs[i];
            screen.label(btn.label,origin(i),hover==i?colors.hover:hint==btn.verb?14:selected==btn.verb?colors.selected:colors.verb);
        }
        if(!issued.empty())title=issued;
        screen.label(title,{(320-screen.textWidth(title))/2,144},issued.empty()?colors.title:colors.issued);
    }
    void draw(Screen& screen,const Hotspot* obj,ActionColors colors={})const{
        int id=inventoryTarget.empty()?(obj?obj->id:0):inventoryId;
        std::optional<Verb> hint;
        if(id&&suggest&&(!allowed||allowed(id)))hint=suggest(id);
        drawCommand(screen,title(obj),colors,hint);
    }
};
}
