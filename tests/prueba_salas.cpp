#include "game/prueba_salas.hpp"
#include <cstdio>
int main(){
    using namespace lookout::workshop;
    Preview test;
    if(rooms.size()<2||test.active())return 1;
    auto first=std::find_if(rooms.begin(),rooms.end(),[](auto& item){return item.first.ends_with(U" Mirador de prueba");});
    if(first==rooms.end())return 2;
    test.open(int(first-rooms.begin()));
    test.draw();
    if(test.hero.pos!=isla::Point{175,106})return 3;
    test.click({241,107});
    if(test.hero.path.empty())return 4;
    for(int i=0;i<100;++i)test.step();
    test.draw();
    if(test.hero.pos==isla::Point{175,106}||!test.hero.path.empty())return 5;
    int start=test.index;
    test.click({260,190});
    if(test.index==start||test.hero.pos!=isla::Point{175,106})return 6;
    test.click({10,190});
    if(test.index!=start)return 7;
    test.click({150,190});
    if(test.active())return 8;
    std::puts("OK entrada, movimiento, cambio de sala y salida");
}
