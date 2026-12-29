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
// CE06 proyecta sobre el eje dominante con divisiones enteras separadas.
// Redondear al final desplaza un píxel algunas rampas del laberinto.
inline Point scriptSegment(Point p,Point a,Point b){
    if(std::abs(b.x-a.x)>std::abs(b.y-a.y)){
        Point q=scriptSegment({p.y,p.x},{a.y,a.x},{b.y,b.x});
        return {q.y,q.x};
    }
    const std::int64_t dx=b.x-a.x,dy=b.y-a.y;
    if(!dx)return {a.x,std::clamp(p.y,std::min(a.y,b.y),std::max(a.y,b.y))};
    const auto offset=a.y*dx/dy;
    const auto y=(p.y*dy/dx+offset-a.x+p.x)*dy*dx/(dx*dx+dy*dy);
    if(y<std::min(a.y,b.y))return a.y<b.y?a:b;
    if(y>std::max(a.y,b.y))return a.y>b.y?a:b;
    return {int(y*dx/dy-offset+a.x),int(y)};
}
template<bool script>
inline Projection projectToFloor(const WalkMap& map,Point p,int only){
    Projection best;
    const int count=int(map.areas.size());
    for(int idx=0;idx<count;++idx){
        const int i=script?count-1-idx:idx;
        if((only!=-1 && only!=i)||map.areas[i].blocked())continue;
        auto& corners=map.areas[i].corners;
        bool pos=false,neg=false;
        for(int j=0;j<4;++j){
            Point a=corners[j],b=corners[(j+1)%4];
            int cross=(b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x);
            pos|=cross>0; neg|=cross<0;
            auto projected=script?scriptSegment(p,a,b):onSegment(p,a,b);
            double distance=distance2(projected,p);
            if(distance<best.distance)best={projected,i,distance};
        }
        // D2A2 exige el mismo sentido de los cuatro lados en los guiones.
        if(script?pos&&!neg:pos!=neg)return {p,i,0};
        // D17A acepta los puntos interiores de una rampa de ancho cero
        // antes del redondeo de CE06. La prolongación queda fuera.
        if(script&&!pos&&!neg){
            for(int j=0;j<4;++j){
                Point a=corners[j],b=corners[(j+1)%4];
                if(p.x>=std::min(a.x,b.x)&&p.x<=std::max(a.x,b.x)&&
                   p.y>=std::min(a.y,b.y)&&p.y<=std::max(a.y,b.y))return {p,i,0};
            }
        }
        if(script&&best.distance==0)return best;
    }
    return best;
}
inline Projection nearest(const WalkMap& map,Point p,int only=-1){
    return projectToFloor<false>(map,p,only);
}
inline Projection scriptFloor(const WalkMap& map,Point p){
    return projectToFloor<true>(map,p,-1);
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
