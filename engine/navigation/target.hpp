#pragma once
#include "engine/navigation/path.hpp"

namespace isla {
// Las zonas también pueden ser segmentos. La caja que los contiene evita
// aceptar puntos colineales más allá de los dos extremos.
inline bool insideWalkArea(const Area& area,Point p){
    auto first=area.corners.front();
    int left=first.x,right=left,top=first.y,bottom=top;
    for(int i=0;i<4;++i){
        auto a=area.corners[i],b=area.corners[(i+1)%4];
        left=std::min(left,a.x);right=std::max(right,a.x);
        top=std::min(top,a.y);bottom=std::max(bottom,a.y);
        if(std::int16_t((p.x-a.x)*(b.y-a.y))>std::int16_t((b.x-a.x)*(p.y-a.y)))return false;
    }
    return p.x>=left&&p.x<=right&&p.y>=top&&p.y<=bottom;
}

// CE06 elige el eje más largo y trunca cada división por separado.
inline Point projectWalkEdge(Point p,Point a,Point b){
    int dx=b.x-a.x,dy=b.y-a.y;
    if(!dx)return {a.x,std::clamp(p.y,std::min(a.y,b.y),std::max(a.y,b.y))};
    if(!dy)return {std::clamp(p.x,std::min(a.x,b.x),std::max(a.x,b.x)),a.y};
    const bool steep=std::abs(dy)>=std::abs(dx);
    if(steep){
        std::swap(dx,dy);std::swap(a.x,a.y);std::swap(b.x,b.y);std::swap(p.x,p.y);
    }
    int offset=a.x*dy/dx;
    auto numerator=std::int64_t(p.x*dx/dy+offset-a.y+p.y)*dy*dx;
    int x=std::int32_t(numerator)/(dx*dx+dy*dy);
    Point q{x,x*dy/dx-offset+a.y};
    if((dx>0&&x<a.x)||(dx<0&&x>a.x))q=a;
    if((dx>0&&x>b.x)||(dx<0&&x<b.x))q=b;
    if(steep)std::swap(q.x,q.y);
    return q;
}

inline Projection walkTarget(const WalkMap& map,Point p,int previous=-1){
    if(previous>=0&&previous<int(map.areas.size())&&insideWalkArea(map.areas[previous],p))
        return {p,previous,0};
    Projection best{p,-1,65535};
    // A igualdad de distancia prevalecen la última zona y su primer lado.
    for(int i=int(map.areas.size())-1;i>=0;--i){
        auto& area=map.areas[i];
        if(area.blocked()&&!(area.flags&32))continue;
        if(insideWalkArea(area,p))return {p,i,0};
        for(int j=0;j<4;++j){
            auto q=projectWalkEdge(p,area.corners[j],area.corners[(j+1)%4]);
            auto dist=distance2(p,q);
            if(dist<best.distance)best={q,i,dist};
            if(!dist)return best;
        }
    }
    return best;
}
}
