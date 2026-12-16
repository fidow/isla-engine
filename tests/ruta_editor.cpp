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
    std::puts("OK ruta C++ del mirador editado");
}
