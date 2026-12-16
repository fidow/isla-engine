// Compilar con las mismas cabeceras que tests/debug.cpp, incluida recursos.hpp.
#include "game/debug_menu.hpp"
#include <algorithm>
#include <array>
#include <cstdio>
int main(){
    using namespace lookout;
    using namespace lookout::debug;
    using namespace lookout::departure;
    std::array<int,5> order={957,959,960,961,962};
    int routes=0;
    do{
        auto scene=create(destinations[VillageStart]);
        auto confirm=[&](int id,Verb verb,std::string expected,bool extra=false){
            auto& landing=scene->landing;
            auto& t=landing.atlas.tribe;
            auto& d=landing.text;
            t.interact(id,verb,scene->hero,scene->location,d,landing.visit);
            if(d.empty()||d.current().text!=lookout::departure::lines.at(expected).front())return false;
            d.advance();
            if(extra){
                if(d.empty()||d.current().text!=lookout::departure::lines.at("hutProbably").front())return false;
                d.advance();
            }
            return d.empty();
        };
        if(!confirm(963,Verb::Look,"hutDistant"))return 1;
        for(int i=0;i<5;++i){
            if(!confirm(order[i],(routes+i)%2?Verb::Walk:Verb::Look,"hutEmpty"+std::to_string(i+1)))return 2;
            auto saved=saveGame(*scene);
            scene=loadGame(saved);
            if(!scene||scene->landing.atlas.tribe.inspected.count()!=unsigned(i+1))return 3;
            if(!confirm(order[i],Verb::Walk,"hutKnown")||!confirm(order[i],Verb::Look,"hutAgain"))return 4;
            if(!confirm(963,Verb::Walk,"hutDistant",true))return 5;
        }
        ++routes;
    }while(std::next_permutation(order.begin(),order.end()));
    std::printf("OK %d recorridos y %d cargas\n",routes,routes*5);
    return routes==120?0:6;
}
