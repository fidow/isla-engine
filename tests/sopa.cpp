#include "game/puzzles/sopa.hpp"
#include <iostream>
using namespace lookout;
using namespace lookout::departure;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(){
    Supplies stock;
    for(bool first:{true,true,false,false,true,true,false,false}){
        stock.stepGalley();
        CHECK(stock.firstGalleyFrame()==first);
    }
    {
        isla::Screen surface{departure::galley::palette,departure::galley::foreground,font};
        isla::Actor hero{guybrush,{197,136},isla::Front};
        PassageScene scene;
        scene.start(hero);
        constexpr int fills[]={2,10,15,2},zeros[]={0,2,10,0};
        for(int frame=0;frame<4;++frame){
            auto& palette=PassageScene::vapourColors[frame];
            for(int i=0;i<256;++i)CHECK(palette[i]==departure::galley::palette[i?fills[frame]:zeros[frame]]);
            scene.draw(surface,hero,stock);
            CHECK(surface.palette==departure::galley::palette);
            int colored=0;
            for(int i=0;i<320*144;++i){
                auto pixel=surface.pixels[i];
                if(pixel==palette[1])++colored;
                else CHECK(pixel==palette[0]);
            }
            CHECK(colored>0);
            scene.reduceFlashes=true;
            scene.draw(surface,hero,stock);
            CHECK(std::any_of(surface.pixels.begin(),surface.pixels.begin()+320*144,
                [&](auto p){return p!=palette[0]&&p!=palette[1];}));
            scene.reduceFlashes=false;
            scene.step(hero,surface,stock);
        }
        scene.draw(surface,hero,stock);
        auto normal=surface.pixels;
        scene.reduceFlashes=true;
        scene.draw(surface,hero,stock);
        CHECK(surface.pixels==normal);
        scene.start(hero);
        scene.reduceFlashes=false;
        scene.advance(true,stock);
        CHECK(stock.galleyTick==0);
        scene.draw(surface,hero,stock);
        CHECK(scene.stage==PassageScene::Sleeping&&surface.palette==departure::galley::palette);
        stock.galleyTick=3;
        scene.enter(PassageScene::Days);
        scene.tick=119;
        scene.step(hero,surface,stock);
        CHECK(scene.stage==PassageScene::Sleeping&&stock.galleyTick==0);
    }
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
    for(unsigned code=0;code<4096;++code){
        Stew value;
        auto accepts=[&](Location room){return value.restore(code,room,stock,true,true,true);};
        const bool finished=(code&255)==255;
        const bool sighted=code&512;
        const bool valid=(!(code&(255|2048))||(code&1024))&&(!sighted||finished);
        CHECK(accepts(Location::Galley)==valid);
        CHECK(accepts(Location::Deck)==(valid&&(!finished||sighted)));
        CHECK(accepts(Location::Lookout)==(code==0));
    }
    Stew discard;
    CHECK(std::string_view(discard.mix(892,false))=="noRecipe"&&!discard.toolDiscarded);
    CHECK(!discard.mix(892,true)&&discard.toolDiscarded&&discard.added.none());
    CHECK(discard.encode()==3072);
    Stew invalid;
    CHECK(!invalid.restore(4096,Location::Galley,stock,true,true,true));
    CHECK(!invalid.restore(1025,Location::Galley,stock,false,true,true));
    CHECK(!invalid.restore(1088,Location::Galley,stock,true,false,true));
    CHECK(!invalid.restore(1056,Location::Galley,stock,true,true,false));
    stock.paper=false;
    CHECK(!invalid.restore(1024,Location::Galley,stock,true,true,true));
    std::cout<<count<<" órdenes y 4096 estados en tres salas verificados\n";
}
