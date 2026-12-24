#pragma once
#include "engine/graphics/screen.hpp"
#include "engine/core/script_clock.hpp"
#include <span>
#include <initializer_list>
#include <utility>
#include "engine/navigation/path.hpp"
namespace isla {
enum Direction { Left,Right,Front,Back };
struct Actor {
    const Costume& costume;
    Point pos;
    Direction facing;
    std::deque<Point> path;
    int tick=0;
    int pose=0;
    int walkFrame=-1;
    unsigned pausedLayers=0;
    // Las acciones 4 y 5 conservan su propio reloj bajo las capas en pausa.
    struct SpeechGesture {
        int action=0,steps=0;
        unsigned replaced=0;
        bool sinceWalk=false;
        void start(bool speaking,bool waitForWalk=false){
            action=speaking?4:5;steps=waitForWalk?-3:0;replaced=0;sinceWalk=true;
        }
    };
    SpeechGesture gesture{};
    void walk(const WalkMap& map,Point goal,int currentArea=-1){
        path=route(map,pos,goal,currentArea);
        tick=0;
        pose=0;
    }
    void step(int speedX=4,int speedY=1){
        ++tick;
        advance(speedX,speedY);
    }
    // Consume la ruta píxel a píxel sin acelerar el reloj de animación.
    void stepGrid(int distance){
        ++tick;
        for(int i=0;i<distance&&!path.empty();++i)advance(1,1);
    }
    void advance(int speedX,int speedY){
        if(path.empty())return;
        auto goal=path.front();
        int dx=goal.x-pos.x,dy=goal.y-pos.y;
        facing=std::abs(dx)>=std::abs(dy)?(dx<0?Left:Right):(dy<0?Back:Front);
        int steps=std::max({1,(std::abs(dx)+speedX-1)/speedX,(std::abs(dy)+speedY-1)/speedY});
        pos.x+=int(std::round(double(dx)/steps));
        pos.y+=int(std::round(double(dy)/steps));
        if(pos==goal)path.pop_front();
    }
    // Las animaciones temporizadas por el guion pueden avanzar a un ritmo
    // distinto del cuerpo. El valor negativo conserva el reloj del actor.
    struct OverlayTime {
        int frame,stride=-1;
        constexpr OverlayTime(int age):frame(age<0?-1:age/5){}
        static constexpr OverlayTime script(int age,int strideAge=-1){
            OverlayTime time{-1};
            if(age>=0)time.frame=age/ScriptClock::cycles(1);
            if(strideAge>=0)time.stride=strideAge/ScriptClock::cycles(1);
            return time;
        }
    };
    void render(Screen& screen,int top,int scale,int depth,bool talking=false,const Costume* alternate=nullptr,int overlay=0,int expression=0,OverlayTime overlayTick=-1)const{
        renderActions(screen,top,scale,depth,alternate?*alternate:costume,0,nullptr,talking,overlay,expression,{},true,overlayTick);
    }
    using ColorChanges=std::initializer_list<std::pair<Byte,Byte>>;
    void renderMode4(Screen& screen,ColorChanges changes,int top,int scale,int depth,bool talking=false,
                     const Costume* alternate=nullptr,int overlay=0,int expression=0,OverlayTime overlayTick=-1)const{
        renderActions(screen,top,scale,depth,alternate?*alternate:costume,0,nullptr,talking,
                      overlay,expression,{},true,overlayTick,{},changes);
    }
    struct ActionSample { int action,age,frame=-1; };
    std::array<int,16> sampleLayers(const Costume& clothes,int first=0,bool talking=false,
                       int overlay=0,int expression=0,std::span<const int> extra={},bool includeMovement=true,
                       OverlayTime overlayTick=-1,std::span<const ActionSample> previous={})const{
        std::array<int,16> layers;
        layers.fill(-1);
        auto apply=[&](int action,int age=-1,int frameIndex=-1,unsigned excluded=0){
            if(frameIndex<0)frameIndex=(age<0?tick:age)/5;
            auto anim=clothes.actions.find((first+action)*4+int(facing));
            if(anim==clothes.actions.end())return;
            for(auto& track:anim->second){
                if(excluded&(1u<<track.layer))continue;
                int n=int(track.frames.size());
                if(!n)continue;
                int at=track.loop?frameIndex%n:std::min(frameIndex,n-1);
                while(at>0&&track.frames[at]==-4)--at;
                int frame=track.frames[at];
                // DC13. El comando 7B ocupa el cuadro y oculta esta capa.
                if(frame==-3)frame=-1;
                if(frame>=-1)layers.at(track.layer)=frame;
            }
        };
        apply(1);
        if(includeMovement){
            if(path.empty())apply(3);
            else if(overlayTick.stride<0)apply(2,-1,walkFrame);
        }
        if(gesture.action)apply(gesture.action,-1,std::max(0,gesture.steps)/3,gesture.replaced);
        else if(talking)apply(4);
        if(includeMovement&&pausedLayers)for(int i=0;i<16;++i)
            if(pausedLayers&(1u<<i))layers[i]=-1;
        // Una acción nueva puede modificar solo algunas capas del traje.
        for(auto sample:previous)apply(sample.action,sample.age,sample.frame);
        if(pose)apply(pose);
        if(overlay)apply(overlay,-1,overlayTick.frame);
        if(expression)apply(expression);
        for(int action:extra)apply(action);
        // En los trajes con marcha temporizada, la acción 2 suspende las
        // capas indicadas incluso si otra orden actualiza su fotograma.
        if(includeMovement&&!path.empty()&&overlayTick.stride>=0)apply(2,-1,overlayTick.stride);
        return layers;
    }
    // Varios personajes pueden compartir un atlas con series de acciones y colores distintos.
    void renderActions(Screen& screen,int top,int scale,int depth,const Costume& clothes,
                       int first,const Byte* colors,bool talking=false,int overlay=0,int expression=0,
                       std::span<const int> extra={},bool includeMovement=true,OverlayTime overlayTick=-1,
                       std::span<const ActionSample> previous={},ColorChanges mode4={})const{
        auto atlas=clothes.atlas;
        if(colors)atlas.colors=colors;
        // La tabla de 16 tintas pertenece a esta aparición, nunca al atlas compartido.
        std::array<Byte,16> local;
        if(screen.mode4&&mode4.size()){
            for(Byte i=0;i<16;++i)local[i]=atlas.colors?atlas.colors[i]:i;
            for(auto [index,color]:mode4)local.at(index)=color;
            atlas.colors=local.data();
        }
        auto layers=sampleLayers(clothes,first,talking,overlay,expression,extra,includeMovement,overlayTick,previous);
        const bool flip=facing==Left&&!clothes.keepOrientation;
        const bool redrawn=screen.detail&&screen.detail->recording&&
            screen.detail->actor(screen,atlas,layers,pos,flip,scale,top,depth);
        Point offset{};
        for(int index:layers)if(index>=0)
            screen.draw(atlas,clothes.cells.at(index).positioned(offset),pos,flip,scale,top,depth);
        if(redrawn)screen.detail->checkpoint(screen);
    }
};
}
