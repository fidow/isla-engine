#pragma once
#include "game/rooms/camino.hpp"
#include <algorithm>
#include <array>
#include <deque>
#include <istream>
#include <ostream>
#include <utility>

namespace lookout::duel {
// Sufijo de los temas del entrenador. La partida ya conserva el generador
// compartido en Record. Restaurar los viajeros no debe consumir otro sorteo.
inline void writeRoad(std::ostream& out,const Encounter& road,bool onMap){
    if(!road.visits)return;
    out<<"/R:"<<road.visits<<':'<<road.meetings<<':'<<road.opponent<<':'<<int(road.askedSpeech);
    if(!onMap)return;
    out<<':'<<road.count;
    for(int i=0;i<road.count;++i){
        const auto& t=road.walkers.at(i);
        const auto& a=t.actor;
        out<<':'<<t.wait<<':'<<t.name<<':'<<t.color<<':'<<a.pos.x<<':'<<a.pos.y
           <<':'<<int(a.facing)<<':'<<a.tick<<':'<<a.path.size();
        for(auto p:a.path)out<<':'<<p.x<<':'<<p.y;
    }
    if(road.nameTicks)out<<"/N:"<<road.nameTicks;
    if(road.mapTicks!=Encounter::titleStart)out<<"/C:"<<road.mapTicks;
}

inline bool readRoad(std::istream& in,Encounter& road,bool onMap,bool trained){
    if(in.eof()||in.peek()!='/')return true;
    in.get();
    if(in.get()!='R')return false;
    auto number=[&](int& value,int low,int high){
        if(in.get()!=':')return false;
        int c=in.peek();
        if((c<'0'||c>'9')&&!(c=='-'&&low<0))return false;
        return (in>>value)&&value>=low&&value<=high;
    };
    int visits,meetings,opponent,asked,count=0;
    if(!number(visits,1,4)||!number(meetings,0,4)||!number(opponent,-1,5)||!number(asked,0,1))
        return false;
    if((meetings==0)!=(opponent==-1)||(asked&&!meetings)||(meetings&&visits<4))return false;
    if(onMap){
        if(!number(count,0,3))return false;
        // El seguimiento del tendero y las tres pruebas pueden dejar el mapa vacío.
        if(count&&(visits<4||count!=(trained?3:1)))return false;
    }

    // Sala 85 a pantalla completa. Un tramo puede atravesar puntos que no
    // pertenecen a una caja, por lo que no se vuelve a proyectar al cargar.
    const auto& map=island::scene.background;
    const int maxPoints=int(island::walkmap.areas.size())+1;
    auto point=[&](Point& p){
        return number(p.x,0,map.width-1)&&number(p.y,0,map.height-1);
    };
    struct Saved {
        int wait,name,color,facing,tick;
        Point pos;
        std::deque<Point> path;
    };
    std::array<Saved,3> saved;
    for(int i=0;i<count;++i){
        auto& t=saved[i];
        int size;
        if(!number(t.wait,0,Encounter::travellerWait(4))||!number(t.name,0,3)||!number(t.color,3,14)
           ||(t.color!=3&&t.color!=9&&t.color!=12&&t.color!=14)
           ||!point(t.pos)||!number(t.facing,0,3)
           ||!number(t.tick,0,isla::ScriptClock::cycles(maxPoints*std::max(map.width,map.height)))
           ||!number(size,0,maxPoints)||(t.wait&&size))return false;
        Point previous=t.pos;
        for(int j=0;j<size;++j){
            Point p;
            if(!point(p)||p==previous)return false;
            t.path.push_back(p);
            previous=p;
        }
    }
    // Antes de /C el reloj se reanuda en el comienzo de un ciclo, sin
    // consumir sorteos ni repetir el retardo inicial del nombre.
    int caption=0,clock=Encounter::titleStart;
    if(onMap&&!in.eof()&&in.peek()=='/'){
        in.get();
        bool hasClock=in.peek()=='C';
        if(!hasClock){
            if(in.get()!='N'||!number(caption,1,Encounter::captionDuration))return false;
            if(!in.eof()&&in.peek()=='/'){in.get();hasClock=true;}
        }
        if(hasClock){
            if(in.get()!='C'||!number(clock,0,Encounter::titleStart+Encounter::cycle-1))return false;
            if(clock<Encounter::titleStart&&caption!=Encounter::captionDuration)return false;
        }
    }
    if(!in.eof()){
        int next=in.peek();
        if(next!=' '&&next!=std::istream::traits_type::eof())return false;
    }

    road.visits=visits;road.meetings=meetings;road.opponent=opponent;road.askedSpeech=asked!=0;
    road.nameTicks=caption;road.mapTicks=clock;
    road.trained=trained;road.count=count;road.following=-1;
    for(int i=0;i<count;++i){
        auto& t=road.walkers[i];
        auto& source=saved[i];
        t.wait=source.wait;t.name=source.name;t.color=source.color;
        t.actor.pos=source.pos;t.actor.facing=Direction(source.facing);
        t.actor.tick=source.tick;t.actor.pose=0;t.actor.path=std::move(source.path);
    }
    return true;
}
}
