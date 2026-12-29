// LS 204 y LS 211. Prueba nativa independiente de las partidas del original.
#include "game/partida.hpp"
#include <iostream>

using namespace lookout;
#define CHECK(x) do{if(!(x)){std::cerr<<__LINE__<<" "<<#x<<'\n';return 1;}}while(0)

int main(){
    using Menu=store::Shop::Menu;
    using enum store::Cue;
    Coast g;
    g.key('v');
    g.location=Location::Store;
    g.hero.pos={80,126};
    g.hero.path.clear();
    g.actions.cursor={72,105};
    g.purse.balance=378;
    g.screen.palette=store::scene.colors;
    g.screen.camera=0;
    auto& shop=g.shop;
    shop.masterKnown=shop.spade.held=shop.blade.held=true;
    shop.collect(g.hero,false);
    auto waitForMenu=[&](){
        for(int i=0;i<1000&&shop.options(g.purse).empty();++i)g.shopStep();
    };
    auto snapshot=[&](std::string_view name){
        g.draw();
        std::cout<<name<<' '<<g.hero.pos.x<<' '<<g.hero.pos.y<<' '
                 <<g.purse.balance<<' '<<shop.blade.paid<<' '<<shop.spade.paid;
        for(int p=144*320;p<200*320;++p)if(g.screen.pixels[p]!=0xff000000)
            std::cout<<' '<<p<<' '<<(g.screen.pixels[p]&0xffffff);
        std::cout<<'\n';
    };
    waitForMenu();
    CHECK(shop.menu==Menu::Ask&&shop.options(g.purse)==std::vector({sword,shovel,master,browse}));
    snapshot("deuda");
    g.click({310,146});
    CHECK(shop.menu==Menu::Ask&&shop.pages.empty());
    g.actions.cursor={72,105};
    g.key('2');waitForMenu();
    CHECK(shop.menu==Menu::Item);
    g.key('2');waitForMenu();
    CHECK(shop.menu==Menu::Offer);
    g.key('1');
    CHECK(shop.menu==Menu::PayItem&&shop.spade.due()&&g.purse.balance==378);
    bool speech=false;
    for(int i=0;i<1000&&shop.menu==Menu::PayItem;++i){
        CHECK(shop.spade.due()&&g.purse.balance==378);
        speech|=shop.freezesScripts();
        g.shopStep();
    }
    CHECK(speech&&shop.spade.paid&&g.purse.balance==303);
    CHECK(shop.menu==Menu::Ask&&shop.pages.current().text==store::lines.at(whatElse).front());
    waitForMenu();snapshot("pala");
    CHECK(shop.options(g.purse)==std::vector({sword,master,browse}));
    g.key('1');waitForMenu();
    g.key('1');
    CHECK(shop.menu==Menu::PayItem);
    for(int i=0;i<1000&&shop.menu==Menu::PayItem;++i){
        CHECK(shop.blade.due()&&g.purse.balance==303&&!shop.freezesScripts());
        g.shopStep();
    }
    CHECK(shop.blade.paid&&g.purse.balance==203);
    CHECK(shop.menu==Menu::Ask&&shop.pages.current().text==store::lines.at(whatElse).front());
    waitForMenu();snapshot("espada");
    CHECK(shop.options(g.purse)==std::vector({master,browse}));
    g.actions.cursor={28,146};
    snapshot("resalte");
    g.actions.cursor={72,105};
    // Los dos registros se toman antes de la orden de azar de LS 211.
    unsigned first,second;
    while(std::cin>>first>>second){
        shop.menu=Menu::Ask;
        g.training.record.scriptRandom={first,second};
        g.key('2');
        CHECK(shop.menu==Menu::Browse&&!shop.freezesScripts());
        for(int i=0;i<300&&shop.menu==Menu::Browse;++i)g.shopStep();
        CHECK(shop.menu==Menu::Farewell&&shop.freezesScripts());
        auto& next=g.training.record.scriptRandom;
        std::cout<<"salida "<<next.first<<' '<<next.second;
        while(!shop.pages.empty()){
            for(auto ch:shop.pages.current().text)std::cout<<' '<<int(ch);
            std::cout<<" -1";
            shop.pages.advance();
        }
        std::cout<<'\n';
        g.shopStep();
        CHECK(!shop.active()&&g.purse.balance==203&&shop.blade.paid&&shop.spade.paid);
    }
    for(int balance:{0,1}){
        shop.mintUnlocked=true;
        shop.mintBought=false;
        shop.menu=Menu::Ask;
        g.purse.balance=balance;
        g.key('1');
        CHECK(!shop.mintBought&&g.purse.balance==balance);
        waitForMenu();
        CHECK(shop.mintBought==bool(balance)&&!g.purse.balance&&shop.menu==Menu::Ask);
    }
}
