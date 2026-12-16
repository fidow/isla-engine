#include "game/cinematics/favor.hpp"
#include <cassert>
#include <cstdio>

int main(){
    using namespace lookout::departure;
    for(bool lost:{false,true}){
        VillageFavor f;
        isla::Dialogue d;
        f.start(d,lost);
        d.clear();
        assert(f.options().size()==(lost?3:2));
        if(!lost)continue;
        assert(f.options().back()==U"¿Hay algún puerto?");
        f.choose(2,d);
        d.advance();
        assert(d.current().pose==5 && d.current().text==U"En la otra costa.");
        assert(f.knows(VillageFavor::Money));
        assert(f.options().size()==1 && f.options()[0]==U"Volvamos a la pregunta");
        d.clear();
        f.choose(0,d);
        assert(f.topic==VillageFavor::Request && f.options().size()==3);
        assert(f.options()[1]==U"Necesito un barco.");
    }
    puts("OK Puerto, memoria y variante del barco en el motor C++");
}
