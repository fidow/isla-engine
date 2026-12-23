#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/actor.hpp"
#include "engine/graphics/actor_order.hpp"
#include "engine/navigation/stride.hpp"

namespace lookout::pier {
// Sala 42, variante de mayor velocidad de máquina. El reloj del motor va a 30 Hz.
struct Fauna {
    struct Fish {
        Point pos,goal;
        int speed=0,pause=0,turn=0,age=0,pose=1;
        Direction facing=Left;
        bool boost=false;
        Stride leg;
    };
    Fish fish[2];
    Point shoal;
    int speed=0,rest=0,count=0,frame=0;
    std::array<int,5> extra{};
    Stride school;
    ScriptRandom ambient;
    int random(int last){return ambient(last+1);}
    void route(Fish& f){
        do {f.goal.x=random(167)+random(167)+random(167)-90;}
        while(std::abs(f.goal.x-f.pos.x)<30);
        f.goal.y=std::clamp(f.pos.y-10+random(20),70,120);
        f.speed=4+random(6);
        f.pause=random(2)?2:0;
        f.turn=(random(1)||(f.goal.x<f.pos.x)!=(f.facing==Left))?6:0;
        f.boost=true;
        f.leg.begin(f.pos,f.goal,{f.speed+4,2});
    }
    void cross(){
        int y=65+random(20);
        bool right=random(1);
        shoal={right?-50:370,y};
        speed=right?std::abs(speed):-std::abs(speed);
        school.begin(shoal,{right?370:-50,y},{std::abs(speed),2});
        count=0;
        for(int action=3;action<=7;++action)if(random(1))extra[count++]=action;
    }
    void start(){
        frame=rest=0;
        speed=4+random(4);
        cross();
        for(auto& f:fish){
            f=Fish{};
            f.pos={random(200)+random(200),90+random(20)};
            route(f);
        }
    }
    void step(){
        if(!speed)start();
        if(++frame%ScriptClock::cycles(1))return;
        if(rest){if(!--rest)cross();}
        else{
            shoal=school.advance(shoal);
            if(shoal==school.to)rest=ScriptClock::delay((1+random(3))*60)/ScriptClock::cycles(1);
        }
        for(auto& f:fish){
            ++f.age;
            if(f.pause){f.pose=1;--f.pause;continue;}
            if(f.turn){
                f.pose=f.turn>3?3:4;
                if(f.turn==6||f.turn==3)f.age=0;
                if(f.turn==3)f.facing=f.goal.x<f.pos.x?Left:Right;
                --f.turn;
                continue;
            }
            f.pose=2;
            f.pos=f.leg.advance(f.pos);
            if(f.boost){
                f.boost=false;
                f.leg.begin(f.pos,f.goal,{f.speed,2});
            }
            if(f.pos==f.goal)route(f);
        }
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
