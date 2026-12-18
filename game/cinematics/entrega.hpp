#pragma once
#include "engine/core/random.hpp"
#include "game/cinematics/favor.hpp"

namespace lookout::departure {
inline void drawNavigatorPortrait(Screen& s,int gaze,bool bare){
    auto& r=navigatorView::scene;
    s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
    auto layer=[&](int id){auto& [pic,origin]=navigatorView::layers.at(id);s.tile(pic,origin,0);};
    layer(873+gaze);layer(878+gaze);
    if(bare)layer(883);
}

// SC 101. El folleto se retira al empezar. La cabeza se recibe tras la despedida.
struct GuideDelivery {
    enum Stage { Pan, Offer, Approach, Lift, Thanks, Portrait, Necklace, Pause, Focus, Smile, Return, Advice, Leaving, Directions, Farewell };
    Stage stage=Pan;
    int tick=0,walk=0,gaze=4,goal=0,pause=0;
    unsigned seed=101;
    bool needsDirections=false,omitThanks=false;
    int camera=240;
    static void speech(Dialogue& text,int first,int last){
        static constexpr int actors[]={5,5,4,5,0,5,5,5,5,5,5,5,4,0,5,0,5,0,5,5,5};
        auto& pages=lines.at("villageGuide");
        for(int i=first;i<=last;++i)
            text.say(actors[i]?Voice::Other:Voice::Player,pages.at(i),actors[i]);
    }
    void start(const Actor& hero,bool directions){
        *this={};needsDirections=directions;
        camera=std::clamp(hero.pos.x-160,0,320);
    }
    void approach(Actor& hero){
        hero.walk(village::scene.map,{405,136});
        stage=Approach;
    }
    void advanceTo(Stage next){stage=next;tick=0;}
    void skip(Actor& hero,Dialogue& text){
        // Los tres bloques de SC 101 conservan la marcha y la retirada.
        if(stage==Farewell)return;
        text.clear();
        if(stage<=Thanks){
            if(omitThanks)return;
            camera=240;omitThanks=true;
            if(stage!=Approach)approach(hero);
        }else if(closeUp())advanceTo(Return);
        else advanceTo(Farewell);
    }
    bool closeUp()const{return stage>=Portrait&&stage<=Smile;}
    bool moving()const{return stage==Leaving||stage==Farewell;}
    int offset(int index)const{return std::max(0,walk-(2-index)*2)*4;}
    void eyes(){
        if(pause>0){--pause;return;}
        if(gaze!=goal){gaze+=gaze<goal?1:-1;return;}
        auto pick=[&](int n){return isla::drawSeeded(seed,n);};
        pause=pick(51)/2;goal=pick(5);
        if(goal==2)goal=0;
    }
    bool step(Actor& hero,Dialogue& text){
        ++tick;
        if(stage==Portrait||stage==Necklace||stage==Pause)eyes();
        if(!text.empty())return false;
        switch(stage){
        case Pan:
            camera+=std::clamp(240-camera,-8,8);
            if(camera==240){stage=Offer;speech(text,0,3);}
            break;
        case Offer:approach(hero);break;
        case Approach:
            hero.step(4,2);
            if(hero.path.empty()){hero.facing=Left;advanceTo(Lift);}
            break;
        case Lift:
            if(tick>=4){
                if(omitThanks)advanceTo(Portrait);
                else{stage=Thanks;speech(text,4,5);}
            }
            break;
        case Thanks:advanceTo(Portrait);break;
        case Portrait:
            if(tick>=90){stage=Necklace;tick=0;speech(text,6,6);}
            break;
        case Necklace:advanceTo(Pause);break;
        case Pause:
            if(tick>=60)stage=Focus;
            break;
        case Focus:
            if(gaze!=2)gaze+=gaze<2?1:-1;
            else{stage=Smile;speech(text,7,8);}
            break;
        case Smile:advanceTo(Return);break;
        case Return:
            if(tick>=3){stage=Advice;speech(text,9,14);}
            break;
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
