#include "game/debug.hpp"
#include <iostream>
using namespace lookout;
int main(){
    // Misma posición de exploración usada en tests/muelle.py.
    using pier::Fall;
    auto scene=std::make_unique<Coast>();
    auto& world=*scene;
    world.meeting.excuse=2;
    world.freeWalk=true;
    world.shop.mintUnlocked=world.shop.mintBought=true;
    world.prison.fresh=world.prison.met=world.prison.asked=true;
    world.prison.exchanged=world.prison.idol=true;
    world.estateState.raided=world.estateState.asleep=true;
    world.location=Location::Foyer;world.screen.camera=0;
    world.hero.pos={114,108};world.hero.path.clear();world.hero.facing=Front;
    auto& dive=world.plunge;
    auto steps=[&](int count){while(count-->0)world.step();};
    steps(72);
    world.key('o');steps(12);world.click({87,66});steps(162);
    world.key('1');steps(24);world.skip();steps(78);world.skip();steps(12);world.skip();
    if(dive.phase!=Fall::Tied||dive.fauna.frame)return 1;
    steps(4);
    auto reloaded=loadGame(saveGame(world));
    if(!reloaded)return 2;
    unsigned highest=0;
    int count=0,line=0,turn=0;
    // Tres cadencias de entrada y otra para la recarga. Excluir Coger
    // mantiene el ídolo a la vista hasta que vence la última espera.
    constexpr std::array<char,12> keys={'o','c','s','y','w','g','u','l','n','f','l','w'};
    int action=0;
    for(int t=0;t<18900;++t){
        if(t<17980&&((t%43==0)||(t%229==3)||(t%83==0))){
            const auto& objects=pier::sea::scene.objects;
            const auto& obj=objects[(action*5+action/8)%objects.size()];
            Point p=action%6?Point{obj.origin.x+1,obj.origin.y+1}:Point{(action*73)%320,60};
            for(auto* scene:{&world,reloaded.get()}){
                scene->key(keys[action%keys.size()]);
                scene->click(p);
            }
            ++action;
        }
        world.step();reloaded->step();
        if(t%13||t<=1)continue;
        ++count;
        if(!dive.pages.empty())++line;
        if(!dive.player.path.empty())++turn;
        auto data=saveGame(world),other=saveGame(*reloaded);
        if(data.empty()||data!=other){
            std::cerr<<"Diferencia en el paso "<<t<<"\n"<<data<<other;
            return 3;
        }
        if(data.size()>highest)highest=unsigned(data.size());
        reloaded=loadGame(data);
        if(!reloaded||saveGame(*reloaded)!=data){
            std::cerr<<"Error al recuperar el paso "<<t<<"\n"<<data;
            return 4;
        }
        world.draw();reloaded->draw();
        auto first=world.screen.pixels.begin();
        if(!std::equal(first,first+320*144,reloaded->screen.pixels.begin())){
            std::cerr<<"Diferencia de imagen en el paso "<<t<<"\n";
            return 5;
        }
    }
    if(dive.phase!=Fall::Drowned||!pier::Air::panel(dive.ticks))return 6;
    std::cout<<action<<" órdenes, "<<count<<" recargas, "<<line<<" con voz, "<<turn
             <<" en marcha, "<<highest<<" bytes como máximo.\n";
}
