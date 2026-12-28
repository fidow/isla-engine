#pragma once
#include "engine/graphics/screen.hpp"

namespace isla {
// 12A0 detiene los guiones pero deja avanzar el temporizador y la música.
// El indicador de lectura se cierra al superar 360 pulsos de reloj.
// El de versión espera una tecla o clic y consume la entrada que lo cerró.
struct StatusBand {
    enum class Kind { None, Speed, Version };
    Kind kind=Kind::None;
    static constexpr std::uint64_t duration=1526;
    std::uint64_t until=0;
    int level=0;
    bool active()const{return kind!=Kind::None;}
    bool version()const{return kind==Kind::Version;}
    bool elapsed(std::uint64_t now)const{return kind==Kind::Speed&&now>=until;}
    void showVersion(){kind=Kind::Version;}
    void speed(int n,std::uint64_t now){
        kind=Kind::Speed;
        level=std::clamp(n,0,9);
        until=now+duration;
    }
    void close(){kind=Kind::None;}
    void draw(Screen& s)const{
        if(!active())return;
        const auto color=s.inkColor(9);
        s.fillRows(80,1,color);
        s.fillRows(81,10,s.inkColor(0));
        s.fillRows(91,1,color);
        if(version())s.label(U"The Secret of Monkey Island (VGA) - Spanish 1.0, 23.May.91.",{8,82},9);
        else{
            std::u32string bar(10,U'\x0b');
            bar[level]=U'\x0c';
            s.label(U"Text Speed   Slow  "+bar+U"  Fast",{68,82},9);
        }
    }
};
}
