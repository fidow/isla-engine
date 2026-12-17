#pragma once
#include "engine/graphics/screen.hpp"
#include "engine/core/random.hpp"
#include <algorithm>
#include <array>

namespace isla {
// Las 40 columnas comparten la misma permutación de 50 filas, pero cada
// columna empieza a recorrerla en un punto distinto. Los índices fuera de
// la ventana de juego consumen una pasada sin pintar el panel inferior.
struct RoomReveal {
    enum class Style { Direct, Dissolve };
    static constexpr int columns=40,rows=50,passesPerStep=5;
    Style next=Style::Direct;
    int passes=rows;
    ScriptRandom random;
    std::array<Byte,columns> offset{};
    std::array<Byte,rows> order{};
    bool active()const{return passes<rows;}
    void begin(){
        passes=rows;
        if(next==Style::Direct)return;
        for(auto& start:offset)start=Byte(random(rows));
        for(int i=0;i<rows;++i)order[i]=Byte(i);
        for(int i=0;i<rows;++i)std::swap(order[i],order[random(rows)]);
        passes=0;
    }
    void step(){passes=std::min(rows,passes+passesPerStep);}
    void cover(Screen& screen,int height)const{
        if(!active())return;
        height=std::clamp(height,0,Screen::height);
        for(int x=0;x<columns;++x)for(int i=passes;i<rows;++i){
            int y=4*order[(offset[x]+i)%rows];
            for(int j=y;j<std::min(y+4,height);++j)
                std::fill_n(screen.pixels.begin()+j*Screen::width+x*8,8,0xff000000u);
        }
    }
};
}
