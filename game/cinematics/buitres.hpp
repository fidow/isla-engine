#pragma once
#include "engine/core/types.hpp"

namespace lookout::departure {
using isla::Point;
struct Vultures {
    struct Bird {
        Point pos{};
        int pose=0,scale=255;
        bool visible=false,small=false;
        int age=0,costume=5;
    };
    std::array<Bird,2> birds{};
    // Var 145 y la espera de SC 40 sobreviven a la salida de una región.
    int stage=0,wait=0,elapsed=-1;
    bool flyby=false;
    std::array<Point,2> centers{};
    Point lastHero{};

    // SC 96, cadenas 23 y 22. SC 37 interpreta los bytes >127 como 128-byte.
    // El primer valor horizontal es 100, aunque el máximo vertical sea 99.
    static constexpr int horizontal[64]={
        100,99,98,95,92,88,83,77,70,63,55,47,38,29,19,9,
        0,-9,-19,-29,-38,-47,-55,-63,-70,-77,-83,-88,-92,-95,-98,-99,
        -99,-99,-98,-95,-92,-88,-83,-77,-70,-63,-55,-47,-38,-29,-19,-9,
        0,9,19,29,38,47,55,63,70,77,83,88,92,95,98,99
    };
    static constexpr int vertical[64]={
        0,9,19,29,38,47,55,63,70,77,83,88,92,95,98,99,
        99,99,98,95,92,88,83,77,70,63,55,47,38,29,19,9,
        0,-9,-19,-29,-38,-47,-55,-63,-70,-77,-83,-88,-92,-95,-98,-99,
        -99,-99,-98,-95,-92,-88,-83,-77,-70,-63,-55,-47,-38,-29,-19,-9
    };
    static constexpr int poses[16]={25,24,23,22,21,20,19,18,17,16,15,14,13,12,11,26};
    // SC 1 fija VAR_TIMER_NEXT=6 a 60 Hz. Cada breakHere dura tres pasos
    // del motor. Los delay de SC 41 siguen contando unidades de 60 Hz.
    static constexpr int cycle=3,returnAt=60+210,spiralAt=returnAt+27*cycle;
    static constexpr int completeAt=spiralAt+30+2*cycle;
    static constexpr int stableAt=spiralAt+30+51*cycle,period=64*cycle;
    int orbitAge(int i)const{return elapsed/cycle-((flyby?spiralAt:cycle)+30*i)/cycle;}

    void leave(){
        birds={};centers={};lastHero={};
        elapsed=-1;flyby=false;
    }
    void enter(Point hero){
        leave();
        if(stage==0){
            if(!wait)wait=300;
            return;
        }
        flyby=stage==1;
        elapsed=0;lastHero=hero;
        refresh();
    }
    void step(Point hero,bool onMap){
        if(wait>0&&!--wait)stage=1;
        if(!onMap){leave();return;}
        if(elapsed<0)return;
        ++elapsed;
        if(elapsed%cycle)return;
        // Al completarse la primera vuelta estable ya no cambia ninguna pose.
        if(elapsed==stableAt+period)elapsed-=period;
        if(flyby&&elapsed==completeAt)stage=2;
        for(int i=0;i<2;++i){
            int n=orbitAge(i);
            auto& at=centers[i];
            if(n==0)at=flyby?Point{160,100}:hero;
            else if(n>0){
                // SC 37 calcula la posición antes de mover el centro para el próximo cuadro.
                at.x+=std::clamp(lastHero.x-at.x,-1,1);
                at.y+=std::clamp(lastHero.y-at.y,-1,1);
            }
        }
        lastHero=hero;
        refresh();
    }
    // Los dos sprites se derivan de los relojes y centros, también al cargar.
    void refresh(){
        birds={};
        if(elapsed<0)return;
        for(int i=0;i<2;++i){
            auto& b=birds[i];
            int n=orbitAge(i);
            if(n<0){
                if(!flyby)continue;
                int first=elapsed/cycle-60*i/cycle,back=elapsed/cycle-(returnAt+30*i)/cycle;
                if(first>=0&&first<40){
                    // SC 38 mueve al actor antes de la primera cesión.
                    b.age=first;
                    b.pos={180+90*i-9*(first+1),240-6*(first+1)};
                }else if(back>=0){
                    // SC 39 espera antes de moverlo.
                    b.age=back;
                    b.pos={486-9*back,219-6*back};
                }else continue;
                b.visible=true;b.pose=6;
                continue;
            }
            // SC 37: 51 ciclos reduciendo la escala, después la pose pequeña.
            int shrink=flyby?std::min(n,51):0;
            int angle=(58-n-shrink)&63;
            int radius=flyby?(9000-150*std::min(n,47))/100:20;
            b.pos={centers[i].x+radius*horizontal[angle]/100,
                   centers[i].y+radius*vertical[angle]/100};
            b.visible=true;b.small=!flyby||n>=51;
            b.costume=flyby?5:17;
            b.pose=b.small?27:poses[angle/4];
            b.scale=b.small?255:255-5*n;
            b.age=b.small?(n-shrink)%64:0;
        }
    }
    bool valid(bool onMap)const{
        if(stage<0||stage>2||wait<0||wait>300||(stage&&wait))return false;
        if(elapsed==-1)return !flyby&&lastHero==Point{}&&centers==std::array<Point,2>{};
        if(!onMap||elapsed<0||elapsed>=stableAt+period||stage!=(flyby&&elapsed<completeAt?1:2))return false;
        auto inside=[](Point p){return p.x>=0&&p.x<320&&p.y>=0&&p.y<200;};
        if(!inside(lastHero))return false;
        for(int i=0;i<2;++i){
            int n=orbitAge(i);
            if(n<0){if(centers[i]!=Point{})return false;}
            else if(!inside(centers[i]))return false;
            else if(n==0&&centers[i]!=(flyby?Point{160,100}:lastHero))return false;
        }
        return true;
    }
};
}
