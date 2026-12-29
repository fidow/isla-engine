// Cada entrada procede de la copia en ejecución. La prueba crea la misma
// posición de partida y pulsa el mismo punto de sala en Isla.
#include "game/debug.hpp"
#include <array>
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    int index,room,x,y,direction,camera,command,px,py,wet;
    while(std::cin>>index>>room>>x>>y>>direction>>camera>>command>>px>>py>>wet){
        auto where=Location(room);
        int start=debug::BeachStart;
        switch(where){
        case Location::Beach:break;
        case Location::WestBeach:
        case Location::EastBeach:
        case Location::NorthBeach:start=debug::KeyBeach;break;
        case Location::Village:
            start=x==437?debug::GuideStart:x<260?debug::BowlStart:debug::VillageStart;
            break;
        case Location::Hut:start=debug::HutStart;break;
        case Location::Sanctuary:start=debug::IdolStart;break;
        case Location::Fort:start=debug::FortStart;break;
        case Location::Pond:start=debug::PondStart;break;
        case Location::River:start=debug::RiverStart;break;
        case Location::Terrace:start=debug::TerraceStart;break;
        case Location::Summit:start=debug::SummitStart;break;
        case Location::Cliff:start=debug::CliffStart;break;
        case Location::GhostDeck:start=debug::GhostStart;break;
        case Location::CaptainRoom:start=debug::CaptainStart;break;
        case Location::Bunks:start=debug::BunksStart;break;
        case Location::Hull:start=debug::HullStart;break;
        case Location::Brig:
        case Location::Cellar:start=debug::GreaseStart;break;
        default:std::cerr<<"Sin sala "<<room<<"\n";return 1;
        }
        auto session=debug::create(debug::destinations[start]);
        if(!session)return 2;
        auto& game=*session;
        auto& land=game.landing;
        auto& hero=game.hero;
        game.location=where;
        hero.pos={x,y};
        hero.facing=Direction(direction);
        if(where==Location::Cliff){
            land.atlas.caves.equipped=false;
            auto& nav=land.atlas.navigatorTalk;
            nav.memory=nav.Met|nav.Asked;
            nav.pleas=4;
        }
        if(command==18)land.atlas.dock=where;
        if(where==Location::Pond||where==Location::River)land.atlas.water.flowing=bool(wet);
        if(command>0){
            for(int i=0;i<10&&game.cabin.page!=8;++i)game.click({85,193});
            game.key('u');
            game.click({170,156});
            if(land.selectedItem!=88)return 3;
        }else if(command<0)game.key('l');
        game.screen.camera=camera;
        game.click({px-camera,py});
        if(command&&land.pending!=std::abs(command))return 4;
        std::array<int,7> previous{};
        for(int tick=0;tick<600;++tick){
            game.draw();
            const std::array<int,7> state{
                int(game.location),hero.pos.x,hero.pos.y,int(hero.facing),
                game.screen.camera,land.pending,int(!land.text.empty())};
            if(state!=previous){
                std::cout<<index<<" "<<tick;
                for(int val:state)std::cout<<" "<<val;
                std::cout<<"\n";
                previous=state;
            }
            if(game.location!=where||!land.text.empty())break;
            if(tick>0&&!land.pending&&hero.path.empty()&&
               !(game.followsHero()&&game.followCamera.moved)&&tick>=100)break;
            game.step();
        }
    }
    return std::cin.eof()?0:5;
}
