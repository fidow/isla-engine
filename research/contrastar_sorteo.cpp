#include "engine/core/random.hpp"
#include <cstdio>

int main(){
    isla::ScriptRandom random;
    for(int i=0;i<512;++i){
        int limit=i<32?16:i%37;
        int result=random(limit+1);
        std::printf("%d %u %u\n",result,unsigned(random.first),unsigned(random.second));
    }
}
