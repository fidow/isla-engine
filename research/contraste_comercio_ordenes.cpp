// R39. Dos envíos consecutivos de cada pareja. El primer envío parte de cero.
#include "game/objects/ordenes.hpp"
#include <iostream>

int main(){
    int first,second;
    while(std::cin>>first>>second){
        lookout::OrderHistory history;
        for(int attempt=0;attempt<2;++attempt){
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
