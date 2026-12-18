#pragma once
#include "engine/navigation/target.hpp"
#include <optional>

namespace isla {
struct Crossing {
    Point point;
    bool direct;
};

// Dos zonas comparten un borde horizontal o vertical. Las zonas lineales
// también pueden comunicar por un extremo de longitud cero.
inline std::optional<Crossing> crossing(const Area& current,const Area& next,
                                        Point from,Point to,bool last){
    for(int j=0;j<4;++j)for(int i=0;i<4;++i){
        auto a=current.corners[i],b=current.corners[(i+1)%4];
        auto c=next.corners[j],d=next.corners[(j+1)%4];
        for(bool vertical:{true,false}){
            auto axis=[vertical](Point p){return vertical?p.x:p.y;};
            auto along=[vertical](Point p){return vertical?p.y:p.x;};
            const int edge=axis(a);
            if(axis(b)!=edge||axis(c)!=edge||axis(d)!=edge)continue;
            int lo=std::max(std::min(along(a),along(b)),std::min(along(c),along(d)));
            int hi=std::min(std::max(along(a),along(b)),std::max(along(c),along(d)));
            if(lo>hi||(lo==hi&&a!=b&&c!=d))continue;
            int projected=along(from);
            int delta=axis(to)-axis(from);
            if(last&&delta){
                // El producto intermedio se extiende con signo desde 16 bits.
                auto product=std::int16_t((edge-axis(from))*(along(to)-along(from)));
                projected+=product/delta;
            }
            int value=std::clamp(projected,lo,hi);
            if(last&&projected==value)return Crossing{to,true};
            return Crossing{vertical?Point{edge,value}:Point{value,edge},false};
        }
    }
    return {};
}

// El destino de la última orden y la zona pisada pueden diferir. El actor
// solo entra en la siguiente al alcanzar el borde o iniciar un paso dentro.
struct AreaPath {
    int current=-1,destination=-1;
    struct Leg {int area;bool boundary;};
    std::deque<Leg> legs;

    std::deque<Point> plan(const WalkMap& map,Point from,Projection finish){
        legs.clear();
        if(current<0)current=nearest(map,from).area;
        if(finish.area<0)return {};
        destination=finish.area;
        std::deque<Point> path;
        int area=current;
        for(int steps=0;area!=destination;++steps){
            if(area<0||area>=int(map.routes.size())||steps>=int(map.areas.size()))return {};
            int next=-1;
            for(auto range:map.routes[area])
                if(range.first<=destination&&destination<=range.last)next=range.next;
            if(next<0||next>=int(map.areas.size())||next==area||map.areas[next].blocked())return {};
            auto gate=crossing(map.areas.at(area),map.areas[next],from,finish.point,next==destination);
            if(!gate)return {};
            if(gate->direct)break;
            if(gate->point!=from){
                path.push_back(gate->point);
                legs.push_back({next,true});
            }else if(legs.empty())current=next;
            else legs.back().area=next;
            from=gate->point;
            area=next;
        }
        // Si el último borde coincide con el destino, DOS emite también
        // la orden final sin desplazamiento dentro de la nueva zona.
        if(finish.point!=from||!legs.empty()){
            path.push_back(finish.point);
            legs.push_back({destination,false});
        }
        return path;
    }

    void advance(const WalkMap& map,Point before,std::size_t remaining){
        if(legs.empty())return;
        int next=legs.front().area;
        if(next!=current&&insideWalkArea(map.areas.at(next),before))current=next;
        while(legs.size()>remaining){
            if(legs.front().boundary)current=legs.front().area;
            legs.pop_front();
        }
    }
};
}
