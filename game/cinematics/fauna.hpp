#pragma once
#include "engine/animation/actor.hpp"

namespace lookout::pier {
// Sala 42, variante de mayor velocidad de máquina. El reloj del motor va a 30 Hz.
struct Fauna {
    struct Fish {
        Point pos,goal;
        int speed=0,pause=0,turn=0,age=0,pose=1;
        Direction facing=Left;
        bool boost=false;
    };
    Fish fish[2];
    Point shoal;
    int speed=0,rest=0,count=0,frame=0;
    std::array<int,5> extra{};
    unsigned seed=420206;
    int random(int last){
        seed=1664525u*seed+1013904223u;
        return int((seed>>8)%unsigned(last+1));
    }
    void route(Fish& f){
        do {f.goal.x=random(167)+random(167)+random(167)-90;}
        while(std::abs(f.goal.x-f.pos.x)<30);
        f.goal.y=std::clamp(f.pos.y-10+random(20),70,120);
        f.speed=4+random(6);
        f.pause=random(2)?2:0;
        f.turn=(random(1)||(f.goal.x<f.pos.x)!=(f.facing==Left))?6:0;
        f.boost=true;
    }
    void cross(){
        bool right=random(1);
        shoal={right?-50:370,65+random(20)};
        speed=right?std::abs(speed):-std::abs(speed);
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
        ++frame;
        if(rest){if(!--rest)cross();}
        else{
            shoal.x+=speed;
            if(shoal.x>=370||shoal.x<=-50)rest=(1+random(3))*30;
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
            int dx=f.goal.x-f.pos.x,dy=f.goal.y-f.pos.y;
            int vx=f.speed+(f.boost?4:0);
            f.boost=false;
            int steps=std::max((std::abs(dx)+vx-1)/vx,(std::abs(dy)+1)/2);
            f.pos.x+=int(std::round(double(dx)/steps));
            f.pos.y+=int(std::round(double(dy)/steps));
            if(f.pos==f.goal)route(f);
        }
    }
    void draw(Screen& screen)const{
        static constexpr const Bitmap* waves[]={&sea::wave587,&sea::wave588,&sea::wave589,&sea::wave590,&sea::wave591};
        screen.tile(*waves[frame%5],{0,40},0);
        Actor decor{sea::algae,{220,120},Front,{},frame};
        decor.render(screen,0,255,0);
        if(!rest){
            Actor group{sea::shoal,shoal,speed>0?Right:Left,{{speed>0?370:-50,shoal.y}},frame};
            group.renderActions(screen,0,255,0,sea::shoal,0,nullptr,false,0,0,std::span(extra).first(count));
        }
        for(const auto& f:fish){
            int action=f.pose;
            Actor swimmer{sea::fish,f.pos,f.facing,{},f.age*(action>=3?5:1),action};
            swimmer.render(screen,0,255,0);
        }
    }
};
}
