#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"
#include "engine/graphics/actor_order.hpp"
#include "engine/navigation/stride.hpp"

namespace lookout::pier {
// Sala 42, variante de mayor velocidad de máquina. El reloj del motor va a 30 Hz.
struct Fauna {
    struct Fish {
        Point pos,goal;
        int speed=0,pause=0,turn=0,age=0,pose=1;
        Direction facing=Front;
        bool boost=false,left=true;
        Stride leg;
    };
    Fish fish[2];
    Point shoal;
    int speed=0,rest=0,count=0,frame=0;
    std::array<int,5> extra{};
    Stride school;
    void route(Fish& f,ScriptRandom& draw){
        do {f.goal.x=draw(168)+draw(168)+draw(168)-90;}
        while(std::abs(f.goal.x-f.pos.x)<30);
        f.goal.y=std::clamp(f.pos.y-10+draw(21),70,120);
        f.speed=4+draw(7);
        f.pause=draw(3)?2:0;
        // LS 206 no sortea el giro hasta después de las dos cesiones.
        // El segundo pez y el banco comparten los mismos registros.
        f.turn=-1;
        f.boost=true;
        f.leg.begin(f.pos,f.goal,{f.speed+4,2});
    }
    void swim(Fish& f,ScriptRandom& draw){
        ++f.age;
        if(f.pos==f.goal)route(f,draw);
        if(f.pause){--f.pause;return;}
        if(f.turn<0){
            // Local[4] empieza en +1, aunque el actor aparezca de frente.
            f.turn=(draw(2)||(f.goal.x<f.pos.x)!=f.left)?6:0;
            f.left=f.goal.x<f.pos.x;
        }
        if(f.turn){
            f.pose=f.turn>3?3:4;
            if(f.turn==6||f.turn==3)f.age=0;
            if(f.turn==3)f.facing=f.goal.x<f.pos.x?Left:Right;
            --f.turn;
            return;
        }
        auto heading=WalkCycle::turn(f.facing,f.leg.velocity);
        if(f.boost||heading!=f.facing)f.age=0;
        f.facing=heading;
        f.pose=2;
        f.pos=f.leg.advance(f.pos);
        if(f.boost){
            f.boost=false;
            f.leg.begin(f.pos,f.goal,{f.speed,2});
        }
        // La orden de pie se ve al llegar. WaitForActor vuelve después.
        if(f.pos==f.goal){f.pose=1;f.age=0;}
    }
    void cross(ScriptRandom& draw){
        int y=65+draw(21);
        bool right=draw(2);
        shoal={right?-50:370,y};
        speed=right?std::abs(speed):-std::abs(speed);
        school.begin(shoal,{right?370:-50,y},{std::abs(speed),2});
        count=0;
        for(int action=3;action<=7;++action)if(draw(2))extra[count++]=action;
        shoal=school.advance(shoal);
    }
    void start(ScriptRandom& draw){
        frame=rest=0;
        speed=4+draw(5);
        cross(draw);
        for(auto& f:fish){
            f=Fish{};
            f.pos={draw(201)+draw(201),90+draw(21)};
            f.goal=f.pos;
            swim(f,draw);
        }
    }
    void step(ScriptRandom& draw){
        if(!speed)start(draw);
        if(++frame%ScriptClock::cycles(1))return;
        if(rest){if(!--rest)cross(draw);}
        else if(shoal==school.to)
            rest=ScriptClock::delay((1+draw(4))*60)/ScriptClock::cycles(1);
        else shoal=school.advance(shoal);
        for(auto& f:fish)swim(f,draw);
    }
    ActorOrder drawingOrder()const{
        ActorOrder order;
        for(int i=0;i<2;++i)order.add(3+i,fish[i].pos.y);
        if(!rest)order.add(5,shoal.y);
        order.add(8,120);
        return order;
    }
    void surface(Screen& screen)const{
        static constexpr const Bitmap* waves[]={&sea::wave587,&sea::wave588,&sea::wave589,&sea::wave590,&sea::wave591};
        const int cycle=frame/ScriptClock::cycles(1);
        screen.tile(*waves[cycle%5],{0,40},0);
    }
    void drawActor(Screen& screen,int actor)const{
        const int cycle=frame/ScriptClock::cycles(1);
        if(actor==8){
            Actor decor{sea::algae,{220,120},Front,{},5*cycle};
            decor.render(screen,0,255,0);
        }else if(actor==5){
            Actor group{sea::shoal,shoal,speed>0?Right:Left,{school.to},5*cycle};
            group.renderActions(screen,0,255,0,sea::shoal,0,nullptr,false,0,0,std::span(extra).first(count));
        }else{
            const auto& f=fish[actor-3];
            Actor swimmer{sea::fish,f.pos,f.facing,{},5*f.age,f.pose};
            swimmer.render(screen,0,255,0);
        }
    }
};
}
