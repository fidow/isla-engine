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
    if(onMap)out<<':'<<road.count;
    // La orientación anterior se conserva al volver a asignar traje a 8–10.
    if(!road.count){
        int memory=0;
        for(int i=0;i<3;++i)memory|=int(road.walkers[i].actor.facing)<<(i*2);
        if(memory!=0x15)out<<"/F:"<<memory; // Los tres miran a la derecha al inicio.
    }
    if(!onMap)return;
    for(int i=0;i<road.count;++i){
        const auto& t=road.walkers.at(i);
        const auto& a=t.actor;
        out<<':'<<t.wait<<':'<<t.name<<':'<<t.color<<':'<<a.pos.x<<':'<<a.pos.y
           <<':'<<int(a.facing)<<':'<<a.tick<<':'<<(t.target<0?a.path.size():0);
        if(t.target<0)for(auto p:a.path)out<<':'<<p.x<<':'<<p.y;
    }
    // /W añade solo los datos iniciales de la trayectoria y el número de ciclos.
    // Al cargar se reproducen sin tocar el generador ni los demás viajeros.
    int mask=0;
    for(int i=0;i<road.count;++i)if(road.walkers[i].target>=0)mask|=1<<i;
    if(mask){
        out<<"/W:"<<mask;
        for(int i=0;i<road.count;++i)if(mask&(1<<i)){
            const auto& t=road.walkers[i];
            out<<':'<<t.origin.x<<':'<<t.origin.y<<':'<<int(t.initial)<<':'<<t.target<<':'<<t.elapsed;
        }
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
        Point pos,origin;
        int initial=0,target=-1,elapsed=0;
        std::deque<Point> path;
    };
    std::array<Saved,3> saved;
    for(int i=0;i<count;++i){
        auto& t=saved[i];
        int size;
        if(!number(t.wait,-Encounter::cycle,Encounter::travellerWait(4))||!number(t.name,0,3)||!number(t.color,3,14)
           ||(t.color!=3&&t.color!=9&&t.color!=12&&t.color!=14)
           ||!point(t.pos)||!number(t.facing,0,3)
           ||!number(t.tick,0,isla::ScriptClock::cycles(maxPoints*std::max(map.width,map.height)))
           ||!number(size,0,maxPoints)||(t.wait&&size))return false;
        if(t.wait<0&&std::none_of(Encounter::stops.begin(),Encounter::stops.end(),
            [&](Point p){return Encounter::spawn(p,false)==t.pos;}))return false;
        Point previous=t.pos;
        for(int j=0;j<size;++j){
            Point p;
            if(!point(p)||p==previous)return false;
            t.path.push_back(p);
            previous=p;
        }
    }
    if(!count&&!in.eof()&&in.peek()=='/'){
        in.get();
        if(in.peek()=='F'){
            in.get();
            int memory;
            if(!number(memory,0,63))return false;
            for(int i=0;i<3;++i)road.walkers[i].actor.facing=Direction((memory>>(i*2))&3);
        }else in.unget();
    }
    if(count&&!in.eof()&&in.peek()=='/'){
        in.get();
        if(in.peek()=='W'){
            in.get();
            int mask;
            if(!number(mask,1,(1<<count)-1))return false;
            for(int i=0;i<count;++i)if(mask&(1<<i)){
                auto& s=saved[i];
                if(s.wait||!s.path.empty()||!point(s.origin)||!number(s.initial,0,3)
                   ||!number(s.target,0,3)||!number(s.elapsed,1,maxPoints*std::max(map.width,map.height)))return false;
            }
        }else in.unget();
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
        if(source.target>=0){
            t.start(source.origin,Direction(source.initial),source.target);
            for(int j=0;j<source.elapsed;++j){
                if(j&&!t.moving())return false;
                t.cycle();
            }
            if(t.actor.pos!=source.pos||t.actor.facing!=source.facing||t.actor.tick!=source.tick)return false;
        }else{
            t.target=-1;
            t.actor.pos=source.pos;t.actor.facing=Direction(source.facing);
            t.actor.tick=source.tick;t.actor.pose=0;t.actor.path=std::move(source.path);
        }
    }
    return true;
}
}
