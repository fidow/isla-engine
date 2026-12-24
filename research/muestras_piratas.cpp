// Sonda para reloj_piratas.py. Las órdenes y el paso del reloj son los del juego.
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;
using Group=StreetPirates;

static auto atRat(){
    auto g=debug::create(debug::destinations[debug::StreetStart]);
    g->hero.pos={170,111};
    g->screen.camera=0;
    g->actions.cursor={64,128};
    return g;
}

static void group(const Coast& g){
    auto poses=g.pirates.poses(g.ratPages,g.town.ratAge);
    auto& gang=g.town.gang;
    auto layers=gang.sampleLayers(gang.costume,0,false,0,0,{},true,-1,poses.layers());
    for(int id:layers)if(id>=0)std::cout<<id<<' ';
    std::cout<<-1<<'\n';
}

static void rats(int count){
    auto g=atRat();
    auto& t=g->town;
    t.ratCount=count-1;
    g->streetConversation();
    for(int tick=0;tick<600&&g->ratBusy();++tick){
        if(tick%3==0){
            int text=g->ratPages.empty()||g->ratPages.current().text.empty()?0:g->ratPages.current().cue;
            std::cout<<tick<<' '<<int(t.rodent.facing)<<' '<<t.rodent.pos.x<<' '<<t.rodent.pos.y<<' '
                     <<t.ratVisible()<<' '<<text<<' ';
            if(t.ratVisible()){
                auto pose=t.ratPose();
                auto cells=t.rodent.sampleLayers(t.rodent.costume,0,false,0,0,{},false,-1,{&pose,1});
                for(auto id:cells)if(id>=0)std::cout<<id<<' ';
            }
            std::cout<<-3<<' ';
            group(*g);
        }
        g->streetConversation();
    }
    std::cout<<-2<<'\n';
}

static bool cries(int issue){
    auto g=atRat();
    auto& p=g->pirates;
    auto& d=p.pages;
    p.begin(true,true,false);
    switch(issue){
    case 0:case 1:p.choose(2);break;
    case 2:p.phase=p.Likes;p.choose(2);break;
    case 3:p.memory=p.Insult;p.choose(0);break;
    case 4:p.choose(3);break;
    case 5:p.phase=p.Expulsion;p.advance();break;
    default:return false;
    }
    constexpr const char* names[]={"gang05C0","","gang0B12","gang0CAD","gang116B","gang1CF6"};
    while(!d.empty()){
        if(issue==1?d.current().cue==Group::OfferPause:d.current().text==grog::lines.at(names[issue]).front())break;
        d.advance();
    }
    if(d.empty())return false;
    g->training.record.scriptRandom={};
    bool spoken=false;
    for(int tick=0;tick<300&&!d.empty();++tick){
        auto& current=d.current();
        if(current.pose==16)spoken=true;
        else if(spoken)break;
        if(tick%3==0){
            int c=0;
            if(current.pose==16&&!Group::silent(current)){
                auto& s=p.squawkText;
                if(s.size()!=9)return false;
                c=256*s[3]+s[4];
            }
            std::cout<<tick<<' '<<c<<' ';
            group(*g);
        }
        g->streetConversation();
    }
    std::cout<<-2<<'\n';
    return spoken;
}

static bool poses(){
    struct Gesture { Group::Phase menu; int index; Group::Cue cue; int cycles; };
    const Gesture examples[]={
        {Group::Main,2,Group::PointAtMap,9},{Group::Main,2,Group::Wave,8},
        {Group::Main,2,Group::Gestures,21},{Group::Main,2,Group::Glance,11},
        {Group::Main,1,Group::Protest,9},{Group::Main,1,Group::FaceAway,11},
        {Group::Likes,0,Group::Annoyed,9},{Group::Main,3,Group::Explain,16},
        {Group::Main,3,Group::Hands,6},{Group::Business,0,Group::BarrelTalk,9},
        {Group::Business,3,Group::OtherTalk,9},{Group::Business,3,Group::CircusTalk,9},
        {Group::Business,3,Group::Dismiss,9},{Group::Recruiting,0,Group::Strike,9}
    };
    for(auto e:examples){
        auto g=atRat();
        auto& p=g->pirates;
        p.begin(true,true,false);
        p.ratGone=true;
        p.phase=e.menu;
        p.choose(e.index);
        auto& d=p.pages;
        while(!d.empty()&&d.current().cue!=e.cue)d.advance();
        for(int tick=0;tick<e.cycles*3;++tick){
            if(d.empty()||d.current().cue!=e.cue)return false;
            if(tick%3==0)group(*g);
            g->streetConversation();
        }
        std::cout<<-2<<'\n';
    }
    return true;
}

static void menus(){
    for(auto mode:{Group::Main,Group::Offer,Group::Likes,Group::Monkeys,Group::Business,Group::Recruiting})
        for(int cycles:{1,2,5,11,45}){
            auto g=atRat();
            auto& random=g->training.record.scriptRandom;
            random={};
            g->pirates.phase=mode;
            for(int tick=0;tick<3*cycles;++tick)g->streetConversation();
            std::cout<<random.first<<' '<<random.second<<'\n';
        }
}

static bool speech(){
    int count,page,size;
    while(std::cin>>count>>page>>size){
        auto g=atRat();
        auto& d=count?g->ratPages:g->pirates.pages;
        if(count){
            g->town.ratCount=count-1;
            g->streetConversation();
            if(count==5)d.advance();
            if(page)d.advance();
        }else g->pirates.squawk(Group::Scream);
        if(d.empty()||d.current().text.empty())return false;
        auto message=d.current();
        g->draw();
        auto actual=g->screen.pixels;
        d.clear();
        d.say(message.voice,U" ",message.pose,message.duration,message.cue);
        g->draw();
        for(int i=0;i<size;++i){
            int at,color;
            if(!(std::cin>>at>>color)||at<0||at>=320*144||color<0||color>255)return false;
            g->screen.pixels[at]=g->screen.palette[color];
        }
        int diff=0;
        for(size_t i=0;i<actual.size();++i)diff+=actual[i]!=g->screen.pixels[i];
        std::cout<<diff<<'\n';
    }
    return true;
}

int main(int argc,char** argv){
    if(argc==2&&std::string(argv[1])=="--texto")return speech()?0:4;
    if(!poses())return 3;
    menus();
    for(int n=1;n<=5;++n)rats(n);
    for(int n=0;n<6;++n)if(!cries(n))return 2;
    for(int x:{72,169,170,171,172})for(int y:{110,111,135}){
        auto g=atRat();
        g->hero.pos={x,y};
        g->streetConversation();
        std::cout<<x<<' '<<y<<' '<<g->town.ratCount<<'\n';
    }
    for(int away:{18,19,20,21,22,23,24,25}){
        auto g=atRat();
        int trigger=-1;
        for(int tick=0;tick<100;++tick){
            g->actions.cursor=tick/3==away?Point{140,90}:Point{64,128};
            if(tick==60)g->ratPages.clear();
            g->streetConversation();
            if(g->town.ratCount==2){trigger=tick;break;}
        }
        std::cout<<away<<' '<<trigger<<'\n';
    }
}
