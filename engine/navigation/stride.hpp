#pragma once
#include "engine/core/types.hpp"

namespace isla {
// Un tramo recto entre dos puntos, con velocidad y restos en formato 16.16.
struct Stride {
    static constexpr int unit=65536;
    Point from,to,velocity,remainder;

    void begin(Point origin,Point target,Point speed={8,2}){
        from=origin;to=target;remainder={};velocity={};
        if(from==to)return;
        // La proyección usa 1 para los ejes sin recorrido. El recorte los fija.
        int dx=to.x-from.x,dy=to.y-from.y;
        if(!dx)dx=1;
        if(!dy)dy=1;
        velocity.y=(dy<0?-speed.y:speed.y)*unit;
        velocity.x=int(std::int64_t(velocity.y)*dx/dy);
        if(std::abs(velocity.x/unit)>speed.x){
            velocity.x=(dx<0?-speed.x:speed.x)*unit;
            velocity.y=int(std::int64_t(velocity.x)*dy/dx);
        }
    }

    Point advance(Point pos,int scale=255){
        auto axis=[scale](int current,int start,int target,int rate,int& fraction){
            auto total=std::int64_t(current)*unit+fraction+(rate>>8)*scale;
            fraction=int(total&0xffff);
            int next=int(total/unit);
            return std::abs(next-start)>std::abs(target-start)?target:next;
        };
        return {axis(pos.x,from.x,to.x,velocity.x,remainder.x),
                axis(pos.y,from.y,to.y,velocity.y,remainder.y)};
    }
};
}
