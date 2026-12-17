#pragma once
#include "game/cinematics/brillo.hpp"

namespace lookout::departure {
struct GhostVisit {
    using L=Location;
    enum Phase { Free, Board, Cross, Seen, Excuse, Reply, Flee };
    Phase phase=Free;
    bool caught=false,open=false,dog=false,drunk=false;
    int clock=0,flash=0;
    GhostShimmer shimmer;
    bool squeaked=false,oiled=false,rightOpen=false;
    bool busy()const{return phase!=Free;}
    bool quiet()const{return phase>=Seen;}
    static auto options(){
        const auto& v=lines.at("ghostIntro");
        return std::vector<std::u32string>(v.begin()+1,v.end());
    }
    void choose(int i,Dialogue& d){
        if(phase!=Excuse||i<0||i>3)return;
        VillageVisit::say(d,"ghostIntro",0,i+1);phase=Reply;
    }
    void board(Actor& h,L& room){
        room=L::GhostDeck;phase=Board;clock=0;flash=0;
        h.pos={271,103};h.facing=Front;h.path.clear();h.pose=0;
        dog=drunk=false;
    }
    void leave(Actor& h,L& room,bool escaped){
        room=L::Cliff;phase=Free;flash=0;
        h.pos=nearest(cliff::scene.map,escaped?Point{114,111}:Point{192,111}).point;
        h.facing=Left;h.path.clear();h.pose=0;
    }
    static const Hotspot* hit(Point p){
        for(auto& o:ghostDeck::scene.objects)
            if((o.id==801||o.id==803||o.id==804||o.id==805||o.id==806||o.id==818||o.id==995)&&o.contains(p))return &o;
        return nullptr;
    }
    void click(Point p,bool secondary,Actor& h,Actions& actions,int& pending,Verb& order){
        auto o=hit(p);
        order=actions.selected;actions.selected=Verb::Walk;
        if(o&&secondary)order=o->id==803?(rightOpen?Verb::Close:Verb::Open):o->id==801?(open?Verb::Close:Verb::Open):(o->id==818||o->id==804)?Verb::Walk:Verb::Look;
        if(o)pending=o->id;
        h.walk(ghostDeck::scene.map,o?o->approach:p);
    }
    void finish(Actor& h,L& room,int id,Verb order,Dialogue& d){
        if(id==995){
            for(const auto& sign:ghostDeck::scene.objects)if(sign.id==id){
                auto arrival=nearest(ghostDeck::scene.map,sign.approach);
                if(arrival.area<0||h.pos!=arrival.point)return;
                h.facing=Direction(sign.facing);
                if(order==Verb::Look)VillageVisit::say(d,"ghostSign");
                return;
            }
        }
        if(id==818&&(order==Verb::Walk||order==Verb::Use))leave(h,room,false);
        if(id==801&&(order==Verb::Open||order==Verb::Close))open=order==Verb::Open;
        if(id==805||id==806)VillageVisit::say(d,id==805?"ghostDog":"ghostDrunk",0,order==Verb::Look?0:1);
    }
    void flee(Actor& h,Dialogue& d){
        phase=Flee;h.walk(ghostDeck::scene.map,{319,125});
        VillageVisit::say(d,"ghostRun");
    }
    bool step(Actor& h,L& room,bool worn,Dialogue& d){
        if(flash)--flash;
        if(room!=L::GhostDeck)return false;
        ++clock;
        auto proximity=[&](Point p,bool& near){
            int dist=distance2(h.pos,p);
            if(dist<400)near=true;
            if(dist>900)near=false;
        };
        proximity({132,117},dog);proximity({365,104},drunk);
        switch(phase){
        case Free:return false;
        case Board:
            if(clock>=70){
                if(worn){phase=Free;flash=19;}
                else {phase=Cross;h.walk(ghostDeck::scene.map,{319,135});}
            }
            break;
        case Cross:
            h.step(4,2);
            if(h.pos.y>130&&h.pos.x<=319)h.walk(ghostDeck::scene.map,{368,140});
            if(h.pos.x>320)phase=Seen;
            break;
        case Seen:
            h.step(4,2);
            if(h.path.empty()){
                h.facing=Left;
                VillageVisit::say(d,"ghostIntro",0,0);
                phase=Reply;
            }
            break;
        case Reply:
            if(d.empty()){
                if(!caught){caught=true;phase=Excuse;}
                else flee(h,d);
            }
            break;
        case Excuse:break;
        case Flee:
            h.step(5,2);
            if(h.path.empty()){d.clear();leave(h,room,true);}
            break;
        }
        return true;
    }
    void effect(Screen& s,const Actor& h)const{
        if(flash)Actor{specter,{h.pos.x,h.pos.y+1},h.facing==Left?Left:Right,{},(19-flash)*5,6}.render(s,0,255,false);
    }
    void draw(Screen& s,const Actor& h,const Actions& actions,const Dialogue& d,int tick)const{
        auto& r=ghostDeck::scene;
        s.camera=std::clamp(h.pos.x-160,0,160);
        s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        auto layer=[&](int id){auto& [pic,origin]=ghostDeck::layers.at(id);s.tile(pic,origin,0);};
        if(open)layer(801);
        if(rightOpen)layer(803);
        else if(!d.empty()&&d.current().voice==Voice::Other)layer(802);
        if(dog)layer(805);
        if(drunk)layer(806);
        int t=quiet()?0:tick;
        constexpr int cycle[]={0,1,2,1};
        layer(807+t%3);layer(810+cycle[t/2%4]);layer(813+cycle[t/4%4]);layer(816+t/2%2);
        auto crew=[&](){
            Actor{fiddler,{252,119},Front,{},t,quiet()?3:6}.render(s,0,255,false);
            Actor{sailor,{291,140},Left,{},t,quiet()?8:t%70<60?6:7}.render(s,0,255,false);
        };
        if(h.pos.y>=136)crew();
        int pose=phase==Board?(clock<15?0:clock<30?7:clock<35?6:clock<50?8:5):0;
        if(busy())h.render(s,0,255,true,!d.empty(),nullptr,pose);
        else shimmer.draw(s,h,!d.empty());
        effect(s,h);
        if(h.pos.y<136)crew();
        if(!d.empty()&&d.current().voice==Voice::Other){
            bool crewLine=d.current().text==lines.at("brig803").back();
            s.speech(d.current().text,crewLine?291-s.camera:281,crewLine?96:67,crewLine?11:3);
        }else if(!d.empty())s.speech(d.current().text,h.pos.x-s.camera,h.pos.y-48,15);
        else if(phase==Excuse){
            for(auto& c:layoutChoices(s,options())){
                int y=c.y;s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
                for(auto& row:c.rows){s.label(row,{12,y},c.contains(actions.cursor.y)?14:11);y+=9;}
            }
        }else if(!busy())actions.draw(s,hit({actions.cursor.x+s.camera,actions.cursor.y}));
    }
};
}
