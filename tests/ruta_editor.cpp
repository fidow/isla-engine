// Ejecutar con la cabecera de la copia generada por editor_caminos.py --cxx.
#include "recursos.hpp"
#include "engine/navigation/path.hpp"
#include <cstdio>
int main(){
    using namespace isla;
    const auto& map=lookout::walkmap;
    auto start=nearest(map,{100,90});
    auto path=route(map,start.point,{260,90});
    if(start.point!=Point{145,104}||path!=std::deque<Point>{{195,106},{243,106},{258,91},{260,90}})return 1;
    auto extended=route(map,start.point,{300,65});
    if(map.areas.size()!=6||nearest(map,{300,65}).area!=5||extended.empty()||
       extended.back()!=Point{300,65})return 2;
    auto back=route(map,extended.back(),start.point);
    if(back.empty()||back.back()!=start.point)return 3;
    std::puts("OK ruta C++ del mirador y regreso desde la zona nueva");
}
