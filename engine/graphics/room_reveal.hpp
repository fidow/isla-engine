#pragma once
#include "engine/graphics/screen.hpp"
#include "engine/core/random.hpp"
#include <algorithm>
#include <array>

namespace isla {
// 0101 de LS 200 y SC 105. E74E ejecuta trece anillos de ocho píxeles
// y espera tres pulsos por anillo. Cada paso normal abarca ocho pulsos.
struct RoomIris {
    static constexpr int rounds=13,ticks=(rounds*3+7)/8;
    static void cover(Screen& screen,int height,int elapsed,bool opening=false){
        const int border=8*std::min(rounds,1+8*std::clamp(elapsed,0,ticks)/3);
        height=std::clamp(height,0,Screen::height);
        for(int y=0;y<height;++y){
            auto row=screen.pixels.begin()+y*Screen::width;
            bool edge=y<border||y>=height-border;
            if(opening){
                if(!edge)std::fill(row+border,row+Screen::width-border,0xff000000u);
            }else if(edge)std::fill_n(row,Screen::width,0xff000000u);
            else{
                std::fill_n(row,border,0xff000000u);
                std::fill_n(row+Screen::width-border,border,0xff000000u);
            }
        }
    }
};

// Las 40 columnas comparten la misma permutación de 50 filas, pero cada
// columna empieza a recorrerla en un punto distinto. Los índices fuera de
// la ventana de juego consumen una pasada sin pintar el panel inferior.
struct RoomReveal {
    enum class Style { Direct, Dissolve };
    // EAFE no hace esperas. A 2750 ciclos, las cuatro entradas de
    // referencia duran 6–9 refrescos a 70 Hz, unos tres pasos a 30 Hz.
    static constexpr int columns=40,rows=50,steps=3,passesPerStep=(rows+steps-1)/steps;
    Style next=Style::Direct;
    int passes=rows;
    std::array<Byte,columns> offset{};
    std::array<Byte,rows> order{};
    bool active()const{return passes<rows;}
    void begin(ScriptRandom& random){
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
