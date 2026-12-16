#pragma once
#include "game/cinematics/favor.hpp"

namespace lookout::departure {
inline void drawNavigatorPortrait(Screen& s,int gaze,bool bare){
    auto& r=navigatorView::scene;
    s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
    auto layer=[&](int id){auto& [pic,origin]=navigatorView::layers.at(id);s.tile(pic,origin,0);};
    layer(873+gaze);layer(878+gaze);
    if(bare)layer(883);
}

// SC 101. La entrega y el consumo del folleto se confirman juntos al terminar.
struct GuideDelivery {
    enum Stage { Offer, Approach, Thanks, Portrait, Necklace, Focus, Smile, Advice, Leaving, Directions, Farewell };
    Stage stage=Offer;
    int tick=0,walk=0,gaze=4,goal=0,pause=0;
    unsigned seed=101;
    bool needsDirections=false;
    static void speech(Dialogue& text,int first,int last){
        static constexpr int actors[]={5,5,4,5,0,5,5,5,5,5,5,5,4,0,5,0,5,0,5,5,5};
        auto& pages=lines.at("villageGuide");
        for(int i=first;i<=last;++i)
            text.say(actors[i]?Voice::Other:Voice::Player,pages.at(i),actors[i]);
    }
    void start(Dialogue& text,bool directions){
        *this={};needsDirections=directions;speech(text,0,3);
    }
    bool closeUp()const{return stage>=Portrait&&stage<=Smile;}
    bool moving()const{return stage==Leaving||stage==Farewell;}
    int offset(int index)const{return std::max(0,walk-(2-index)*2)*4;}
    void eyes(){
        if(pause>0){--pause;return;}
        if(gaze!=goal){gaze+=gaze<goal?1:-1;return;}
        auto pick=[&](unsigned n){seed=seed*1664525u+1013904223u;return int((seed>>8)%n);};
        pause=pick(51)/2;goal=pick(5);
        if(goal==2)goal=0;
    }
    bool step(Actor& hero,Dialogue& text){
        ++tick;
        if(stage==Portrait||stage==Necklace)eyes();
        if(!text.empty())return false;
        switch(stage){
        case Offer:
            hero.walk(village::scene.map,{405,136});stage=Approach;break;
        case Approach:
            hero.step(4,2);
            if(hero.path.empty()){hero.facing=Left;stage=Thanks;speech(text,4,5);}
            break;
        case Thanks:stage=Portrait;tick=0;break;
        case Portrait:
            if(tick>=90){stage=Necklace;tick=0;speech(text,6,6);}
            break;
        case Necklace:
            if(tick>=60)stage=Focus;
            break;
        case Focus:
            if(gaze!=2)gaze+=gaze<2?1:-1;
            else{stage=Smile;speech(text,7,8);}
            break;
        case Smile:stage=Advice;speech(text,9,14);break;
        case Advice:stage=needsDirections?Leaving:Farewell;break;
        case Leaving:
            ++walk;
            if(380-offset(0)<hero.pos.x-130){stage=Directions;speech(text,15,20);}
            break;
        case Directions:stage=Farewell;break;
        case Farewell:
            ++walk;
            return 380-offset(0)<hero.pos.x-175;
        }
        return false;
    }
};
}
