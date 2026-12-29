// SC 56 y SC 60. Medir solo el panel, después de que termine la voz.
#include "game/partida.hpp"
#include <iostream>

using namespace lookout;
#define CHECK(x) do{if(!(x)){std::cerr<<__LINE__<<" "<<#x<<'\n';return 1;}}while(0)

int main(){
    Coast g;
    g.key('v');
    g.hero.path.clear();
    g.actions.cursor={204,142};
    auto panel=[&](std::string_view nombre){
        g.draw();
        std::cout<<nombre;
        for(int p=144*320;p<200*320;++p)if(g.screen.pixels[p]!=0xff000000)
            std::cout<<' '<<p<<' '<<(g.screen.pixels[p]&0xffffff);
        std::cout<<'\n';
    };
    g.location=Location::Shipyard;
    g.hero.pos={370,104};
    g.screen.palette=shipyard::scene.colors;
    g.screen.camera=296;
    g.purse.balance=172;
    auto& yard=g.yard;
    yard.coins=172;
    yard.chicken=true;
    yard.tour();
    panel("stan_primera_visita");
    g.click({314,146});
    CHECK(yard.phase==shipyard::Yard::Phase::Tour&&!yard.speaking());
    g.click({65,164});
    CHECK(yard.phase==shipyard::Yard::Phase::Inspect&&yard.boat==2);
    yard.pages.clear();
    yard.present(g.shop,g.purse);
    yard.pages.clear();
    g.actions.cursor={204,142};
    panel("stan_medio_de_pago");
    yard.pitch(false);
    panel("stan_negociar");
    yard.extra();
    yard.pages.clear();
    panel("stan_quitar_1");
    yard.pitch(false);
    yard.choose(1,g.hero,g.shop,g.purse);
    yard.pages.clear();
    panel("stan_ofertas");

    g.location=Location::House;
    g.hero.pos={105,129};
    g.screen.palette=hook::scene.colors;
    g.screen.camera=0;
    g.actions.cursor={238,46};
    auto& h=g.house;
    h.news=true;
    h.greet(false);
    h.pages.clear();
    panel("meathook_noticia");
    g.click({314,146});
    CHECK(!h.speaking()&&h.menu.front()=="news");
    g.click({5,146});
    CHECK(h.speaking()&&h.menu.at(2)=="gather");
    h.pages.clear();
    g.actions.cursor={238,46};
    panel("meathook_plan");
}
