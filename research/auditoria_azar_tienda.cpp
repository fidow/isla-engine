// R113. Estado compartido de los sorteos en EN 30, LS 205 y LS 212.
// La sonda de la partida proporciona los registros observados inmediatamente
// antes de cada bloque. Una línea de salida por visita o comentario.
#include "game/partida.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    std::string test;
    isla::ScriptRandom seed;
    while(std::cin>>test>>seed.first>>seed.second){
        if(test=="visit"||test=="repeat"){
            store::Shop shop;
            if(test=="repeat"){
                store::CreditPuzzle::Sequence code;
                for(int& v:code)if(!(std::cin>>v)||v<1||v>4)return 1;
                shop.safe.emplace(code);
            }
            shop.visit(false,seed);
            if(!shop.safe)return 2;
            std::cout<<seed.first<<' '<<seed.second<<' '<<shop.away;
            for(int i=0;i<4;++i)std::cout<<' '<<shop.safe->demonstration(i).count;
        }else if(test=="early"||test=="late"){
            auto game=std::make_unique<Coast>();
            game->key('v');
            game->location=Location::Store;
            game->hero.pos={104,135};
            auto& shop=game->shop;
            shop.afterBell=shop.rang=test=="late";
            shop.waitForRemark=1;
            game->scriptPhase=0;
            auto& random=game->training.record.scriptRandom;
            random=seed;
            game->step();
            if(shop.remarks.empty()||shop.waitForRemark<=0)return 3;
            auto cue=shop.remarks.current().cue;
            if(cue<1||cue>13)return 4;
            std::cout<<random.first<<' '<<random.second<<' '<<cue<<' '<<shop.waitForRemark;
            for(char32_t c:store::lines.at(shop.comments[cue-1]).front())
                std::cout<<' '<<int(c);
        }else return 5;
        std::cout<<'\n';
    }
}
