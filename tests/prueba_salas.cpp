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
    if(test.index!=start||!test.flags.empty()||test.message!=U"Falta llave")return 14;
    // Interrumpir el camino no debe activar la regla de la llave.
    test.click({290,60});
    test.step();
    if(test.hero.path.empty()||!test.flags.empty()||!test.message.empty())return 15;
    test.click({175,106});
    for(int i=0;i<100;++i)test.step();
    if(!test.flags.empty()||!test.message.empty())return 16;
    // Al llegar, la condición negativa deja de cumplirse. Si se evaluase
    // de nuevo en el paso siguiente, el aviso sustituiría al mensaje de éxito.
    test.click({290,60});
    for(int i=0;i<100;++i)test.step();
    test.draw();
    if(test.index!=start||test.flags.size()!=1||!test.flags.contains("llave")
       ||test.message!=U"Llave recogida"||!test.target||test.target->name!=U"Llave")return 17;
    test.click({263,151});
    test.draw();
    if(!test.inspecting||test.variables!=std::vector<std::string>{"abierta","llave"})return 24;
    auto frozen=test.ticks;
    test.step();test.click({95,75});test.turn(1);
    if(test.ticks!=frozen||test.page||test.index!=start||test.message!=U"Llave recogida")return 25;
    test.click({151,188});
    if(test.inspecting)return 26;
    test.click({290,60});test.step();
    if(test.message!=U"Ya tienes la llave"||!test.flags.contains("llave"))return 18;
    test.click({95,75});test.step();
    if(test.index==start||test.target||test.message!=U"Abierta"||test.sourceName!=U"Pasadizo"
       ||!test.flags.contains("llave")||!test.flags.contains("abierta"))return 19;
    test.draw();
    test.click({290,60});test.step();
    if(test.flags.contains("llave")||!test.flags.contains("abierta")||test.message!=U"Llave devuelta")return 20;
    test.open(start);
    if(!test.message.empty()||!test.flags.contains("abierta"))return 21;
    test.click({95,75});test.step();
    if(test.index!=start||test.message!=U"Falta llave")return 22;
    test.click({260,190});
    if(test.index==start||test.hero.pos!=isla::Point{175,106})return 6;
    test.click({10,190});
    if(test.index!=start)return 7;
    test.click({150,190});
    if(test.active()||!test.flags.empty()||!test.message.empty())return 8;
    test.open(start);
    test.click({260,190});test.click({290,60});test.step();
    if(test.message!=U"Pasadizo cerrado"||!test.flags.empty())return 23;
    std::puts("OK entrada, movimiento, reglas, cambio de sala y salida");
}
