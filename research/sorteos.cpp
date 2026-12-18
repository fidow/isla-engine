// Sonda para research/sorteos.py. Una sesión conserva ambos registros.
#include "engine/core/random.hpp"
#include <iostream>

int main(){
    isla::ScriptRandom random;
    int count;
    while(std::cin>>count){
        if(count<1||count>256)return 1;
        const int result=random(count);
        std::cout<<result<<' '<<random.first<<' '<<random.second<<'\n';
    }
    return std::cin.eof()?0:1;
}
