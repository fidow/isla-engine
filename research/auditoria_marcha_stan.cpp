// R123 y R149. Reproduce el paso físico de SC 56 en el motor.
// Se prescinde solo del tiempo de lectura de páginas, sin pulsar Escape.
#include "game/partida.hpp"
#include <iostream>

using namespace lookout;
using namespace shipyard;

static void visit(int branch){
    auto game=std::make_unique<Coast>();
    game->key('v');
    auto& yard=game->yard;
    auto& hero=game->hero;
    auto& screen=game->screen;
    screen.camera=0;
    hero.pos={53,121};hero.facing=Right;
    if(branch==3||branch==5){
        yard.pitches=1;
        yard.met=yard.compass=true;
        for(int i=0;i<5;++i)yard.trade.chooseExtra(false);
        yard.trade.offer(4000);
        yard.trade.walkAway();
    }
    yard.enter(hero,true,game->purse,true);
    auto inspect=[&](int section){
        for(int tick=0;tick<2000;++tick){
            std::cout<<branch<<' '<<section<<' '<<tick<<' '<<screen.camera
                     <<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<hero.facing
                     <<' '<<yard.stan.pos.x<<' '<<yard.stan.pos.y<<' '<<yard.stan.facing<<'\n';
            if(!yard.busy()||(!yard.speaking()&&!yard.menu.empty()))return;
            if(branch>=4&&(yard.phase==Yard::Phase::Invitation||yard.phase==Yard::Phase::Returning))
                yard.skip(hero,screen);
            yard.pages.clear();
            yard.step(hero,screen,game->shop,game->purse);
        }
        throw std::runtime_error("Stan no presentó el menú");
    };
    inspect(0);
    if(branch<3){
        yard.choose(branch,hero,game->shop,game->purse);
        inspect(1);
    }else if(branch==3){
        for(int next:{1,3,1,3}){
            yard.choose(next,hero,game->shop,game->purse);
            inspect(yard.bought()?1:2);
        }
        if(!yard.bought()||!game->shop.redeemed)throw std::runtime_error("No se cerró la venta");
    }
}
int main(){
    for(int branch=0;branch<6;++branch)visit(branch);
}
