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
    int speed=0,rest=0,count=0,frame=0,shoalStart=0;
    // Ciclo de inicio de las capas de las acciones 3 a 7 de LS 207.
    std::array<int,5> extraStart{-1,-1,-1,-1,-1};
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
        // La acción 2 vertical del traje 61 solo reanuda la capa anterior.
        // En una pendiente se mantiene el ciclo del cuerpo horizontal.
        if(f.boost||(heading!=f.facing&&(heading==Right||heading==Left)))f.age=0;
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
        bool turned=(speed>0)!=right;
        speed=right?std::abs(speed):-std::abs(speed);
        school.begin(shoal,{right?370:-50,y},{std::abs(speed),2});
        shoalStart=frame/ScriptClock::cycles(1);
        // LS 207 vuelve a lanzar la acción 2 y de cero a cinco capas
        // adicionales. Si se repite el rumbo, las demás siguen su ciclo.
        for(int i=0;i<5;++i){
            bool reset=draw(2);
            // En el traje 62 solo la orientación derecha define la acción 7.
            // La orden izquierda no cambia la celda de una capa anterior.
            if(i==4&&!right)continue;
            if(reset){
                if(extraStart[i]<0)++count;
                extraStart[i]=shoalStart;
            }else if(turned&&i!=4&&extraStart[i]>=0)extraStart[i]=shoalStart;
        }
        shoal=school.advance(shoal);
    }
    void start(ScriptRandom& draw){
        frame=rest=count=0;
        extraStart.fill(-1);
        speed=4+draw(5);
        cross(draw);
        for(auto& f:fish){
            f=Fish{};
            // La primera espera muestra el primer cuadro del traje 61.
            f.age=-1;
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
        else{
            shoal=school.advance(shoal);
            // Al llegar, la pose de reposo del actor 5 es la acción 3.
            if(shoal==school.to){
                if(extraStart[0]<0)++count;
                extraStart[0]=frame/ScriptClock::cycles(1);
            }
        }
        for(auto& f:fish)swim(f,draw);
    }
    ActorOrder drawingOrder()const{
        ActorOrder order;
        for(int i=0;i<2;++i)order.add(3+i,fish[i].pos.y);
        // B83E conserva el actor aunque esté esperando fuera de pantalla.
        // Su altura puede invertir dos peces empatados.
        order.add(5,shoal.y);
        order.add(8,120);
        return order;
    }
    void surface(Screen& screen)const{
        static constexpr const Bitmap* waves[]={&sea::wave587,&sea::wave588,&sea::wave589,&sea::wave590,&sea::wave591};
        const int cycle=frame/ScriptClock::cycles(1);
        screen.tile(*waves[cycle%5],{0,40},0);
    }
    template<class Emit>
    void fishCells(int actor,Emit emit)const{
        const int cycle=frame/ScriptClock::cycles(1);
        if(actor==5){
            // Las acciones 2 a 6 tienen celdas idénticas a ambos lados.
            // Muestrear a la derecha conserva la acción 7 también al volver.
            Actor group{sea::shoal,shoal,Right,{school.to},5*(cycle-shoalStart)};
            std::array<Actor::ActionSample,5> layers{};
            int n=0;
            for(int i=0;i<5;++i)
                if(extraStart[i]>=0)layers[n++]={3+i,0,cycle-extraStart[i]};
            auto cells=group.sampleLayers(sea::shoal,0,false,0,0,{},true,-1,std::span(layers).first(n));
            Point offset{};
            for(int index:cells)if(index>=0){
                auto cell=sea::shoal.cells.at(index).positioned(offset);
                emit(sea::shoal.atlas,cell,shoal,speed<0&&!sea::shoal.keepOrientation);
            }
        }else{
            const auto& f=fish[actor-3];
            auto view=f.pose==2&&f.facing!=Left?Right:f.facing;
            Actor swimmer{sea::fish,f.pos,view,{},5*f.age,f.pose};
            Point offset{};
            for(int index:swimmer.sampleLayers(sea::fish))if(index>=0)
                emit(sea::fish.atlas,sea::fish.cells.at(index).positioned(offset),f.pos,view==Left&&!sea::fish.keepOrientation);
        }
    }
    void drawActor(Screen& screen,int actor)const{
        if(actor==8){
            int cycle=frame/ScriptClock::cycles(1);
            Actor decor{sea::algae,{220,120},Front,{},5*cycle};
            decor.render(screen,0,255,0);
        }else fishCells(actor,[&](auto atlas,auto cell,Point origin,bool flip){
            screen.draw(atlas,cell,origin,flip,255,0,0);
        });
    }
};
}
