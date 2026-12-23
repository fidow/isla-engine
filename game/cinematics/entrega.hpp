#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/graphics/camera.hpp"
#include "engine/animation/room_walk.hpp"
#include "game/cinematics/favor.hpp"

namespace lookout::departure {
inline void drawNavigatorPortrait(Screen& s,int gaze,bool bare){
    auto& r=navigatorView::scene;
    s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
    auto layer=[&](int id){auto& [pic,origin]=navigatorView::layers.at(id);s.tile(pic,origin,0);};
    layer(873+gaze);layer(878+gaze);
    if(bare)layer(883);
}

// LS 213 y SC 101. Las dos retiradas comparten el suelo, cambian el
// punto inicial del portavoz, el destino y el escalonamiento de los actores.
struct VillageHost {
    Point pos;
    Direction facing;
    static VillageHost leaving(int i,int ticks,bool guide){
        static const auto routes=[]{
            std::array<std::vector<VillageHost>,6> paths;
            for(int j=0;j<6;++j){
                int column=j%3;
                Point start{380-25*column,column==1?138:column||j>=3?140:135};
                Actor host{villagers,start,Right,{}};
                isla::RoomWalk walk;
                walk.reset(host,village::scene);
                walk.go(host,village::scene,{0,j>=3?138:141});
                paths[j].push_back({start,host.facing});
                while(walk.moving(host)){
                    walk.step(host,village::scene);
                    paths[j].push_back({host.pos,host.facing});
                }
            }
            return paths;
        }();
        const auto& route=routes[i+(guide?3:0)];
        return route[std::clamp(ticks,0,int(route.size())-1)];
    }
};

// Sala 86, LS 200 y 201. La primera capa se dibuja en el mismo ciclo
// que startScript. La última queda dos ciclos antes de delayVariable,
// mientras LS 201 termina y LS 200 detecta el final en su siguiente turno.
struct NavigatorEyes {
    using Clock=isla::ScriptClock;
    isla::ScriptRandom random;
    int gaze=4,goal=4,focus=-1,untilNext=0;
    bool paused=false,focusing=false,fixed=false;
    void selectGaze(bool stop){
        focusing=stop;
        goal=stop?focus:random(5);
        if(!stop&&goal==focus)goal=0;
        untilNext=Clock::cycles(gaze==goal?2:1);
    }
    void watch(int target){
        gaze=4;focus=target;paused=fixed=false;
        selectGaze(false);
    }
    void eyes(bool stop){
        if(fixed||--untilNext>0)return;
        if(paused){
            paused=false;
            selectGaze(stop);
        }else if(gaze!=goal){
            gaze+=gaze<goal?1:-1;
            untilNext=Clock::cycles(gaze==goal?2:1);
        }else if(focusing)fixed=true;
        else{
            paused=true;
            untilNext=Clock::delay(random(51));
        }
    }
};

// SC 101. El folleto se retira al empezar. La cabeza se recibe tras la despedida.
struct GuideDelivery : NavigatorEyes {
    enum Stage { Pan, Offer, Approach, Lift, Thanks, Portrait, Necklace, Pause, Focus, Smile, Laugh, Return, Advice, Leaving, Directions, Farewell };
    Stage stage=Pan;
    int tick=0,walk=0,waitForSmile=0;
    bool needsDirections=false,omitThanks=false;
    int camera=240;
    isla::RoomWalk approachWalk;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    bool showingHead()const{return (stage==Lift&&(omitThanks||tick>=cycle))||stage==Thanks||stage==Return;}
    static void speech(Dialogue& text,int first,int last){
        static constexpr int actors[]={5,5,4,5,0,5,5,5,5,5,5,5,4,0,5,0,5,0,5,5,5};
        auto& pages=lines.at("villageGuide");
        for(int i=first;i<=last;++i)
            text.say(actors[i]?Voice::Other:Voice::Player,pages.at(i),actors[i]);
    }
    void start(const Actor& hero,bool directions){
        *this={};needsDirections=directions;
        camera=isla::FollowCamera::initial(hero.pos.x,640);
    }
    void approach(Actor& hero){
        hero.pose=0;
        approachWalk.reset(hero,village::scene);
        approachWalk.go(hero,village::scene,{405,140});
        advanceTo(Approach);
    }
    void advanceTo(Stage next){stage=next;tick=0;if(next==Portrait)watch(2);}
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
    bool closeUp()const{return stage>=Portrait&&stage<=Laugh;}
    bool smiling()const{return stage==Laugh||(stage==Smile&&tick>Clock::cycles(2));}
    bool moving()const{return stage==Leaving||stage==Farewell;}
    int hostTicks(int i)const{
        int elapsed=needsDirections?std::max(0,walk-(2-i)*2*cycle):0;
        return elapsed+(stage==Farewell?std::max(0,tick-cycle):0);
    }
    VillageHost host(int i)const{return VillageHost::leaving(i,hostTicks(i),true);}
    bool step(Actor& hero,Dialogue& text){
        ++tick;
        if(stage>=Portrait&&stage<=Focus)
            eyes(stage==Focus||(stage==Pause&&tick>=Clock::delay(120)));
        if((stage==Smile||stage==Laugh)&&!text.empty())tick=0;
        if(!text.empty())return false;
        switch(stage){
        case Pan:
            if(isla::FollowCamera::pan(camera,240,tick)&&tick>=2*cycle){
                stage=Offer;speech(text,0,3);
            }
            break;
        case Offer:approach(hero);break;
        case Approach:
            approachWalk.step(hero,village::scene);
            if(!approachWalk.moving(hero)){
                hero.facing=Left;hero.pose=omitThanks?0:10;hero.tick=0;
                advanceTo(Lift);
            }
            break;
        case Lift:
            if(tick==cycle)hero.pose=0;
            if(tick>=(omitThanks?4:5)*cycle){
                if(omitThanks)advanceTo(Portrait);
                else{stage=Thanks;speech(text,4,5);}
            }
            break;
        case Thanks:advanceTo(Portrait);break;
        case Portrait:
            if(tick>=Clock::delay(180)){stage=Necklace;tick=0;speech(text,6,6);}
            break;
        case Necklace:advanceTo(Pause);break;
        case Pause:
            if(tick>=Clock::delay(120))advanceTo(Focus);
            break;
        case Focus:
            if(fixed&&++waitForSmile>Clock::cycles(3)){advanceTo(Smile);speech(text,7,7);}
            break;
        case Smile:
            if(tick>Clock::cycles(3)){advanceTo(Laugh);speech(text,8,8);}
            break;
        case Laugh:
            if(tick>Clock::cycles(2))advanceTo(Return);
            break;
        case Return:
            if(tick>=3*cycle){stage=Advice;speech(text,9,14);}
            break;
        case Advice:advanceTo(needsDirections?Leaving:Farewell);break;
        case Leaving:
            ++walk;
            if(host(0).pos.x<isla::FollowCamera::initial(hero.pos.x,640)+160-130){
                advanceTo(Directions);speech(text,15,20);
            }
            break;
        case Directions:advanceTo(Farewell);break;
        case Farewell:
            return host(0).pos.x<isla::FollowCamera::initial(hero.pos.x,640)+160-175;
        }
        return false;
    }
};
}
