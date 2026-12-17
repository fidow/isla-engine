#include "game/puzzles/sopa.hpp"
#include <iostream>
using namespace lookout;
using namespace lookout::departure;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(){
    Supplies stock;
    {
        Supplies ship;
        const std::string legacy(12,'0');
        CHECK(ship.encode()==legacy);
        auto hit=[&](const isla::Room& room,int x,int y){
            auto obj=ship.hit(room,{x,y},false,false);
            return obj?obj->id:0;
        };
        CHECK(hit(departure::galley::scene,190,116)==179);
        CHECK(hit(departure::deck::scene,296,62)==265);
        CHECK(hit(departure::deck::scene,240,70)==0&&hit(departure::deck::scene,250,80)==264);
        ship.holdRope=true;
        CHECK(ship.encode()==legacy+"1");
        ship.fuse=true;ship.cuts=1;
        CHECK(hit(departure::deck::scene,240,70)==260&&hit(departure::deck::scene,250,80)==260);
        CHECK(hit(departure::deck::scene,280,80)==264);
        ship.burning=1;
        CHECK(!ship.busy());
        ship.blast=1;
        CHECK(ship.busy());
        ship.blast=0;ship.launch=1;
        CHECK(ship.busy());
        CHECK(ship.decode(legacy+"1",true)&&ship.holdRope&&!ship.fuse&&!ship.cuts);
        CHECK(!ship.busy()&&!ship.burning&&!ship.blast&&!ship.launch);
        int mask=0;
        for(int id:{80,81,91,92,449,721,729,670,683}){
            CHECK(Supplies::burnBit(id)==mask+1);
            mask|=Supplies::burnBit(id);
        }
        CHECK(mask==511&&!Supplies::burnBit(0)&&!Supplies::burnBit(182));
        for(int burnt=0;burnt<=mask;++burnt){
            ship.burnt=burnt;ship.flame=burnt!=0;
            ship.loaded=burnt%2==0;ship.cuts=burnt%6;ship.fuse=ship.cuts&&burnt%3;
            auto bits=ship.encode();
            Supplies copy;
            CHECK(!copy.decode(bits,false));
            CHECK(copy.decode(bits,true)&&copy.encode()==bits&&copy.holdRope);
            CHECK(copy.burnt==burnt&&copy.flame==ship.flame&&copy.loaded==ship.loaded);
            CHECK(copy.fuse==ship.fuse&&copy.cuts==ship.cuts);
        }
        CHECK(ship.decode(legacy,false)&&!ship.burnt&&!ship.flame&&!ship.loaded&&!ship.holdRope);
        CHECK(ship.decode(legacy+"@0100000000000",true)&&ship.loaded&&!ship.holdRope);
        CHECK(!ship.decode(legacy+"@0001000000000",true)); // Cortes sin cuerda.
        for(auto bad:{"","0000000000000","1000000000000","0006000000000",
                      "0010000000000","0000100000000","010000000000x","01000000000000"})
            CHECK(!ship.decode(legacy+"1@"+bad,true));
    }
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
        scene.enter(PassageScene::Sea);
        for(int i=0;i<30;++i){
            CHECK(scene.text.empty());
            scene.draw(surface,hero,stock);
            for(int y=62;y<68;++y)for(int x=164;x<174;++x)
                CHECK(surface.pixels[y*320+x]==sea::scene.colors[sea::scene.background.pixels[y*320+x]]);
            scene.step(hero,surface,stock);
        }
        CHECK(!scene.text.empty()&&scene.text.current().text==departure::lines.at("faint").front());
        scene.draw(surface,hero,stock);
        CHECK(std::count(surface.pixels.begin()+320*20,surface.pixels.begin()+320*35,sea::scene.colors[14])>60);
        while(!scene.text.empty())scene.advance(false,stock);
        scene.step(hero,surface,stock);
        CHECK(scene.stage==PassageScene::Days);
        for(int i=0;i<15;++i){CHECK(scene.text.empty());scene.step(hero,surface,stock);}
        for(int i=0;i<119;++i){
            CHECK(!scene.text.empty()&&scene.text.current().duration==120-i);
            scene.advance(false,stock);scene.step(hero,surface,stock);
        }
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
    for(unsigned code=0;code<131072;++code){
        Stew value;
        auto accepts=[&](Location room){return value.restore(code,room,stock,true,true,true);};
        const bool finished=(code&255)==255;
        const bool sighted=code&512;
        const bool valid=(!(code&(255|2048|4096|0x1e000))||(code&1024))&&(!sighted||finished);
        CHECK(accepts(Location::Galley)==valid);
        CHECK(accepts(Location::Deck)==(valid&&(!finished||sighted)));
        CHECK(accepts(Location::Lookout)==(code==0));
    }
    Stew extras;
    for(int id:Stew::optionalItems){
        CHECK(!extras.mix(id,true)&&extras.discarded(id)&&extras.added.none());
        Stew restored;
        CHECK(restored.restore(extras.encode(),Location::Galley,stock,true,true,true));
        CHECK(restored.encode()==extras.encode());
        auto lost=stock;
        lost.burnt=lost.burnBit(id);lost.flame=true;
        CHECK(!restored.restore(extras.encode(),Location::Galley,lost,true,true,true));
    }
    CHECK(std::string_view(extras.mix(95,true))=="fibre");
    CHECK(std::string_view(extras.mix(951,true))=="hot");
    CHECK(std::string_view(extras.mix(449,true))=="keepMap"&&extras.keptMap);
    CHECK(!extras.restore(131072,Location::Galley,stock,true,true,true));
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
    std::cout<<count<<" órdenes y 131072 estados en tres salas verificados\n";
}
