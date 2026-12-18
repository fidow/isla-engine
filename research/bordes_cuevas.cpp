#include "engine/navigation/path.hpp"
#include <cstdio>

int main(){
    isla::Point a,b,p;
    while(std::scanf("%d%d%d%d%d%d",&a.x,&a.y,&b.x,&b.y,&p.x,&p.y)==6){
        auto q=isla::scriptSegment(p,a,b);
        std::printf("%d %d\n",q.x,q.y);
    }
}
