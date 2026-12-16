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
    test.open(start);
    test.click({245,122});
    test.step();
    if(test.index!=start||test.hero.path.empty())return 9;
    test.hero.path.clear();
    test.step();
    if(test.index!=start)return 12;
    test.click({245,122});
    test.click({175,106});
    for(int i=0;i<100;++i)test.step();
    if(test.index!=start)return 10;
    for(int pass=0;pass<2;++pass){
        test.click({245,122});
        for(int i=0;i<100;++i)test.step();
        if((test.index==start)!=(pass==1)||test.hero.pos!=isla::Point{175,106})return 11;
    }
    test.click({95,75});
    if(!test.target||test.target->name!=U"Pasadizo"||!test.hero.path.empty())return 13;
    test.step();
    if(test.index==start||test.target)return 14;
    test.open(start);
    test.click({260,190});
    if(test.index==start||test.hero.pos!=isla::Point{175,106})return 6;
    test.click({10,190});
    if(test.index!=start)return 7;
    test.click({150,190});
    if(test.active())return 8;
    std::puts("OK entrada, movimiento, cambio de sala y salida");
}
