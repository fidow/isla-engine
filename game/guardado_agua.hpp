#pragma once
#include "game/rooms/costa.hpp"
#include <istream>
#include <ostream>

namespace lookout::pier {
// La sala 42 es jugable aunque se alcance desde la secuencia del vestíbulo.
// El registro de duelos ya conserva el generador y la fase general de SC 156.
inline bool waterSave(const Coast& game){
    const auto& dive=game.plunge;
    return (dive.phase==Fall::Tied||dive.phase==Fall::Drowned)&&
           !dive.reveal.active()&&game.location==Location::Foyer&&game.prison.idol&&
           game.meeting.excuse>=0&&!dive.hasLetter&&
           game.barTalk.memory.trials[1]<tavern::Progress::Acquired;
}

// Un tramo sumergido es recto. Al recorrerlo de nuevo se validan sus
// coordenadas. En pendientes leves un pez puede pasar varios ciclos en
// el mismo píxel, por lo que también se contrastan los dos restos 16.16.
inline bool waterStride(Stride& leg,Point from,Point to,Point speed,Point current,Point rest={-1,-1}){
    leg.begin(from,to,speed);
    for(int i=0;i<160;++i){
        if(from==current&&(rest.x<0||rest==leg.remainder))return true;
        if(from==to)return false;
        from=leg.advance(from);
    }
    return false;
}

inline void writeWaterActor(std::ostream& out,const Actor& a,const WalkCycle& walk){
    out<<' '<<a.pos.x<<' '<<int(a.facing)<<' '<<a.tick<<' '<<a.walkFrame<<' '<<a.pausedLayers;
    out<<' '<<!a.path.empty();
    if(!a.path.empty()){
        int start=walk.phase>0?walk.leg.from.x:a.pos.x;
        out<<' '<<a.path.front().x<<' '<<start<<' '<<walk.phase<<' '<<walk.keepFrame;
    }
}
inline bool readWaterActor(std::istream& in,Actor& a,WalkCycle& walk,bool walker){
    int face;
    bool moving;
    auto valid=[&](int x){return walker?(x>=-25&&x<=355):(x>=74&&x<=184);};
    if(!(in>>a.pos.x>>face>>a.tick>>a.walkFrame>>a.pausedLayers>>moving)||
       !valid(a.pos.x)||face<0||face>3||a.tick<0||a.tick>1000000000||
       a.walkFrame< -1||a.walkFrame>1000000000||a.pausedLayers>65535)return false;
    a.pos.y=walker?26:128;
    a.facing=Direction(face);
    if(!moving)return true;
    int x,start;
    if(!(in>>x>>start>>walk.phase>>walk.keepFrame)||!valid(x)||!valid(start)||
        walk.phase< -3||walk.phase>180)return false;
    a.path.push_back({x,a.pos.y});
    if(walk.phase<=0)return start==a.pos.x&&(walk.phase==0||x==a.pos.x);
    return waterStride(walk.leg,{start,a.pos.y},a.path.front(),{walker?8:4,2},a.pos);
}

inline void writeWaterFauna(std::ostream& out,const Fauna& water){
    out<<' '<<water.speed<<' '<<water.shoal.x<<' '<<water.shoal.y<<' '<<water.rest<<' '<<water.shoalStart;
    for(int start:water.extraStart)out<<' '<<start;
    for(auto& f:water.fish)
        out<<' '<<f.pos.x<<' '<<f.pos.y<<' '<<f.goal.x<<' '<<f.goal.y<<' '<<f.speed
           <<' '<<f.pause<<' '<<f.turn<<' '<<f.age<<' '<<f.pose<<' '<<int(f.facing)
           <<' '<<f.boost<<' '<<f.left<<' '<<f.leg.from.x<<' '<<f.leg.from.y
           <<' '<<f.leg.remainder.x<<' '<<f.leg.remainder.y;
}
inline bool readWaterFauna(std::istream& in,Fauna& water){
    auto& p=water.shoal;
    const int cycle=water.frame/ScriptClock::cycles(1);
    if(!(in>>water.speed>>p.x>>p.y>>water.rest>>water.shoalStart)||
       water.speed< -8||water.speed>8||std::abs(water.speed)<4||p.x< -50||p.x>370||
       p.y<65||p.y>85||water.rest<0||water.rest>41||water.shoalStart<0||water.shoalStart>cycle)return false;
    bool right=water.speed>0;
    if(!waterStride(water.school,{right?-50:370,p.y},{right?370:-50,p.y},
                    {std::abs(water.speed),2},p)||(water.rest&&p!=water.school.to))return false;
    for(auto& start:water.extraStart){
        if(!(in>>start)||start< -1||start>cycle)return false;
        if(start>=0)++water.count;
    }
    auto valid=[](Point a){return a.x>=-90&&a.x<=411&&a.y>=70&&a.y<=120;};
    for(auto& f:water.fish){
        int face;
        Point from,rest;
        if(!(in>>f.pos.x>>f.pos.y>>f.goal.x>>f.goal.y>>f.speed>>f.pause>>f.turn>>f.age>>f.pose
               >>face>>f.boost>>f.left>>from.x>>from.y>>rest.x>>rest.y)||
           rest.x<0||rest.x>65535||rest.y<0||rest.y>65535||
           !valid(f.pos)||!valid(f.goal)||!valid(from)||f.speed<4||f.speed>10||f.pause<0||f.pause>2||
           f.turn< -1||f.turn>5||f.age<0||f.age>cycle+1||f.pose<1||f.pose>4||face<0||face>3)return false;
        f.facing=Direction(face);
        if(!waterStride(f.leg,from,f.goal,{f.speed+(f.boost?4:0),2},f.pos,rest))return false;
    }
    return true;
}

inline void writePassers(std::ostream& out,const Passers& pair){
    out<<' '<<int(pair.phase)<<' '<<pair.wait<<' '<<pair.line<<' '<<pair.resume;
    out<<' '<<pair.words.remainingPages();
    if(!pair.words.empty())out<<' '<<pair.words.current().duration;
    if(pair.entered)for(auto* w:{&pair.a,&pair.b}){
        out<<' '<<w->variant<<' '<<w->shirt<<' '<<w->trousers<<' '<<w->hair;
        writeWaterActor(out,w->actor,w->walk);
    }
}
inline bool readPassers(std::istream& in,Passers& pair){
    int phase,pages;
    if(!(in>>phase>>pair.wait>>pair.line>>pair.resume>>pages)||phase<0||phase>int(Passers::Done)||
       pair.wait<0||pair.wait>ScriptClock::delay(5400)||pair.line<0||pair.line>11||
       pair.resume<0||pair.resume>3||pages<0||pages>3)return false;
    pair.phase=Passers::Phase(phase);
    pair.entered=pair.phase!=Passers::Waiting;
    if(pages){
        if((pair.phase!=Passers::Talk&&pair.phase!=Passers::Bye)||pair.resume)return false;
        int ticks;
        pair.say(pair.line);
        if(!(in>>ticks)||!pair.words.resume(pages,ticks))return false;
    }
    if(pair.entered)for(auto* w:{&pair.a,&pair.b}){
        if(!(in>>w->variant>>w->shirt>>w->trousers>>w->hair)||w->variant<0||w->variant>4||
           w->shirt<0||w->shirt>14||w->trousers<0||w->trousers>3||w->hair<0||w->hair>16||
           (!w->variant&&w->hair)||!readWaterActor(in,w->actor,w->walk,true))return false;
    }
    return true;
}

inline void writeWaterMargin(std::ostream& out,const WaterMargin& margin){
    for(int i=0;i<5;++i){
        const auto& r=margin.previous[i];
        out<<' '<<r.begin<<' '<<r.end<<' '<<margin.pending[i];
    }
    for(int y=0;y<WaterMargin::height;++y)if(margin.back[y]||margin.front[y])
        out<<' '<<y<<' '<<margin.back[y]<<' '<<margin.front[y];
    out<<" -1";
}
inline bool readWaterMargin(std::istream& in,WaterMargin& margin){
    constexpr int height=WaterMargin::height;
    for(int i=0;i<5;++i){
        auto& r=margin.previous[i];
        if(!(in>>r.begin>>r.end>>margin.pending[i]))return false;
        if(r.begin==height&&!r.end)continue;
        if(r.begin<0||r.begin>=r.end||r.end>height||margin.pending[i])return false;
    }
    int previous=-1;
    for(int y;in>>y;){
        if(y==-1)return true;
        if(y<=previous||y>=height||!(in>>margin.back[y]>>margin.front[y])||
           margin.back[y]>256||margin.front[y]>256||(!margin.back[y]&&!margin.front[y]))return false;
        previous=y;
    }
    return false;
}

inline void writeWater(std::ostream& out,const Coast& game){
    const auto& d=game.plunge;
    out<<" @WATER "<<(d.phase==Fall::Drowned)<<' '<<d.fauna.frame<<' '<<d.air
       <<' '<<int(game.actions.selected)<<' '<<d.ropeTarget<<' '<<d.diveObject<<' '<<d.sourceObject
       <<' '<<d.diveWait<<' '<<int(d.diveVerb)<<' '<<d.lastChoice<<' '<<d.choiceTicks;
    writeWaterActor(out,d.player,d.diveWalk);
    out<<' '<<d.pages.remainingPages();
    if(!d.pages.empty())out<<' '<<d.speechObject<<' '<<int(d.speechVerb)<<' '<<d.pages.current().duration;
    writeWaterFauna(out,d.fauna);
    writePassers(out,d.passers);
    writeWaterMargin(out,d.margin);
}

inline bool readWater(std::istream& in,Coast& game,int room){
    auto& d=game.plunge;
    bool drowned;
    int selected,verb,pages;
    std::string tag;
    if(room!=int(Location::Foyer)||!(in>>tag>>drowned>>d.fauna.frame>>d.air>>selected>>d.ropeTarget
        >>d.diveObject>>d.sourceObject>>d.diveWait>>verb>>d.lastChoice>>d.choiceTicks)||tag!="@WATER")return false;
    d.phase=drowned?Fall::Drowned:Fall::Tied;
    d.armed=game.shop.blade.held;
    d.fishInPants=game.meeting.excuse==4;
    int elapsed=d.fauna.frame;
    auto valid=[&](int id){return id==0||id==585||id==586||(id>=944&&id<=(d.armed?950:949));};
    auto action=[](int v){return v>=0&&v<=int(Verb::TurnOff);};
    if(!game.prison.idol||game.meeting.excuse<0||d.hasLetter||
       game.barTalk.memory.trials[1]>=tavern::Progress::Acquired||
       elapsed<0||elapsed>1000000000||d.air!=std::min(Air::expired,elapsed+Fall::entryCredit)||
       drowned!=(d.air==Air::expired)||!action(selected)||!action(verb)||
       d.ropeTarget<0||d.ropeTarget>=320||!valid(d.diveObject)||!valid(d.sourceObject)||
       d.diveWait<0||d.diveWait>3||d.lastChoice<0||d.lastChoice>5||
       d.choiceTicks<0||d.choiceTicks>ScriptClock::delay(60))return false;
    d.ticks=drowned?elapsed+Fall::entryCredit-Air::expired:elapsed;
    game.actions.selected=Verb(selected);
    d.diveVerb=Verb(verb);
    d.takingIdol=d.diveObject==586&&d.diveVerb==Verb::Take;
    if(!readWaterActor(in,d.player,d.diveWalk,false)||!(in>>pages)||pages<0||pages>8)return false;
    if(drowned&&(!d.player.path.empty()||d.diveObject||d.sourceObject||pages))return false;
    if(pages){
        int id,ticks;
        if(!(in>>id>>verb>>ticks)||!valid(id)||!action(verb))return false;
        if(id)d.waterReply(id,Verb(verb));
        else d.say("air",true);
        if(!d.pages.resume(pages,ticks))return false;
    }
    if(!readWaterFauna(in,d.fauna)||!readPassers(in,d.passers)||
       (!d.passers.words.empty()&&!d.pages.empty())||!readWaterMargin(in,d.margin))return false;
    return true;
}
}
