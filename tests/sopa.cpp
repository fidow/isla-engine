#include "game/puzzles/sopa.hpp"
#include <iostream>
using namespace lookout;
using namespace lookout::departure;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(){
    Supplies stock;
    stock.cereal=stock.prize=stock.moved=stock.paper=stock.flag=stock.wine=true;
    std::array<int,8> order{88,105,108,182,251,391,409,904};
    int count=0;
    do{
        Stew soup;
        soup.takePortion();
        for(int step=0;step<8;++step){
            int id=order[step];
            auto before=soup.encode();
            CHECK(std::string_view(soup.mix(id,false))=="noRecipe");
            CHECK(soup.encode()==before);
            soup.mix(id,true);
            CHECK(int(soup.added.count())==step+1);
            CHECK(soup.complete()==(step==7));
            auto after=soup.encode();
            soup.mix(id,true);
            CHECK(after==soup.encode());
            Stew restored;
            CHECK(restored.restore(after,Location::Galley,stock,true,true,true));
            CHECK(restored.encode()==after);
            soup=restored;
        }
        CHECK(soup.encode()==1279);
        CHECK(std::string_view(soup.mix(order[0],true))=="done");
        ++count;
    }while(std::next_permutation(order.begin(),order.end()));
    CHECK(count==40320);
    for(unsigned code=0;code<2048;++code){
        Stew value;
        auto accepts=[&](Location room){return value.restore(code,room,stock,true,true,true);};
        const bool finished=(code&255)==255;
        const bool sighted=code&512;
        const bool valid=(!(code&255)||(code&1024))&&(!sighted||finished);
        CHECK(accepts(Location::Galley)==valid);
        CHECK(accepts(Location::Deck)==(valid&&(!finished||sighted)));
        CHECK(accepts(Location::Lookout)==(code==0));
    }
    Stew invalid;
    CHECK(!invalid.restore(1025,Location::Galley,stock,false,true,true));
    CHECK(!invalid.restore(1088,Location::Galley,stock,true,false,true));
    CHECK(!invalid.restore(1056,Location::Galley,stock,true,true,false));
    stock.paper=false;
    CHECK(!invalid.restore(1024,Location::Galley,stock,true,true,true));
    std::cout<<count<<" órdenes y 2048 estados en tres salas verificados\n";
}
