#pragma once
#include <array>
#include <istream>
#include <ostream>
#include <cstddef>

namespace lookout::shipyard {
// SC 56, tramos 01C4–0249 y 2C22–38CA. La carta de crédito se comprueba
// al entrar en la negociación. Este modelo sólo decide el precio.
class Bargain {
public:
    enum class Extra { FogLights, Anchor, Steering, SailCovers, Tachometer, Elevator, Hull };
    enum class Reply { Invalid, First, Repeated, Raised, Lowered, Sold };
private:
    int minimum=8000, previous=0;
    std::size_t next=0, concessions=0;
    std::array<bool,7> included{true,true,true,true,true,true,true};
    // El índice de la conversación empieza en cero, pero las asignaciones
    // de 450 empiezan en uno. El valor inicial de las luces aún requiere cotejo.
    const std::array<int,7> costs;
    static constexpr std::array<int,3> discounts{1000,500,100};
    bool sold=false;
public:
    explicit Bargain(int initialLightsCost=0):costs{initialLightsCost,450,450,450,450,450,450}{}
    void write(std::ostream& out)const{
        int mask=0;
        for(int i=0;i<7;++i)if(included[i])mask|=1<<i;
        out<<' '<<minimum<<' '<<previous<<' '<<next<<' '<<concessions<<' '<<mask<<' '<<sold;
    }
    bool read(std::istream& in){
        int mask;
        if(!(in>>minimum>>previous>>next>>concessions>>mask>>sold))return false;
        if(next>=7||concessions>3||mask<0||mask>127||previous%1000||
           (previous&&(previous<2000||previous>5000)))return false;
        int base=8000;
        for(int i=0;i<7;++i){
            included[i]=mask&(1<<i);
            if(!included[i])base-=costs[i];
        }
        for(std::size_t i=0;i<concessions;++i)base-=discounts[i];
        // Las diferencias entre ofertas sucesivas se cancelan salvo la primera y la última.
        if(minimum<base-1500||minimum>base+1500||minimum%50||(sold&&minimum>5000))return false;
        int first=previous+2*(minimum-base);
        return previous?(first>=2000&&first<=5000&&first%1000==0):first==0;
    }
    int quote()const{return minimum+2000;}
    int lastOffer()const{return previous;}
    bool purchased()const{return sold;}
    Extra current()const{return Extra(next);}
    bool has(Extra item)const{return included.at(std::size_t(item));}
    void chooseExtra(bool keep){
        if(sold)return;
        if(included[next]!=keep){
            minimum+=keep?costs[next]:-costs[next];
            included[next]=keep;
        }
        next=(next+1)%included.size();
    }
    bool walkAway(){
        if(sold||concessions==discounts.size())return false;
        minimum-=discounts[concessions++];
        return true;
    }
    Reply offer(int coins){
        if(sold||coins<2000||coins>5000||coins%1000)return Reply::Invalid;
        // Stan comprueba la cantidad antes de reajustar el umbral.
        if(coins>=minimum){sold=true;return Reply::Sold;}
        if(coins==previous)return Reply::Repeated;
        auto reply=!previous?Reply::First:coins>previous?Reply::Raised:Reply::Lowered;
        if(previous)minimum-=500*((coins-previous)/1000);
        previous=coins;
        return reply;
    }
};
}
