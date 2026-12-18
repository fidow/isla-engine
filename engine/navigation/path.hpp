#pragma once
#include "engine/core/types.hpp"
#include <limits>
#include <deque>
namespace isla {
struct Projection { Point point; int area=-1; double distance=std::numeric_limits<double>::max(); };
inline double distance2(Point p,Point q) {
    return double(p.x-q.x)*(p.x-q.x)+double(p.y-q.y)*(p.y-q.y);
}
inline Point onSegment(Point p,Point a,Point b){
    int dx=b.x-a.x,dy=b.y-a.y;
    double f=std::clamp(((p.x-a.x)*dx+(p.y-a.y)*dy)/std::max(1.,distance2(a,b)),0.,1.);
    return {a.x+int(std::round(f*dx)),a.y+int(std::round(f*dy))};
}
inline Projection nearest(const WalkMap& map,Point p,int only=-1){
    Projection best;
    for(int i=0;i<int(map.areas.size());++i){
        if((only!=-1 && only!=i)||map.areas[i].blocked())continue;
        auto& corners=map.areas[i].corners;
        bool pos=false,neg=false;
        for(int j=0;j<4;++j){
            Point a=corners[j],b=corners[(j+1)%4];
            int cross=(b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x);
            pos|=cross>0; neg|=cross<0;
            auto projected=onSegment(p,a,b);
            double distance=distance2(projected,p);
            if(distance<best.distance)best={projected,i,distance};
        }
        if(pos!=neg)return {p,i,0};
    }
    return best;
}
inline std::deque<Point> route(const WalkMap& map, Point from,Point to,int current=-1){
    const auto finish=nearest(map,to);
    if(current<0)current=nearest(map,from).area;
    if(current<0||current>=int(map.areas.size()))return {};
    std::deque<Point> path;
    for(int steps=0;current!=finish.area;++steps){
        if(steps>=int(map.areas.size())||current>=int(map.routes.size()))return {};
        int next=-1;
        for(auto r:map.routes[current])
            if(r.first<=finish.area && finish.area<=r.last)next=r.next;
        if(next<0||next>=int(map.areas.size())||next==current||map.areas[next].blocked())return {};
        Projection gate;
        for(auto corner:map.areas[current].corners){
            auto p=nearest(map,corner,next);
            if(p.distance<gate.distance)gate=p;
        }
        for(auto corner:map.areas[next].corners){
            auto p=nearest(map,corner,current);
            if(p.distance<gate.distance)gate=p;
        }
        if(gate.point!=from)path.push_back(gate.point);
        from=gate.point;
        current=next;
    }
    if(finish.point!=from)path.push_back(finish.point);
    return path;
}
}
