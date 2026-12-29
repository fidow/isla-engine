// R39. Dos envíos desde cero por pareja o una partida con historial continuo.
#include "game/objects/ordenes.hpp"
#include <iostream>
#include <string_view>

int main(int argc,char** argv){
    const bool continuous=argc==2&&std::string_view(argv[1])=="--continuo";
    if(argc!=1&&!continuous)return 4;
    lookout::OrderHistory history;
    int first,second;
    while(std::cin>>first>>second){
        if(!continuous)history={};
        for(int attempt=0;attempt<(continuous?1:2);++attempt){
            if(!history.mutualUse(first,second))return 1;
            for(int tick=0;tick<=12;++tick){
                const bool rejected=tick?history.stepUse():!history.forwarding();
                if(tick%3==0)
                    std::cout<<tick<<' '<<history.reversals<<' '<<history.first<<' '
                             <<history.second<<' '<<rejected<<'\n';
                else if(rejected)return 2;
                if(rejected)break;
            }
            if(history.forwarding())return 3;
        }
    }
}
