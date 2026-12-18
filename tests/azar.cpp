#include "engine/core/random.hpp"
#include <array>
#include <climits>
#include <cstdio>
#include <sstream>

#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"Error en línea %d: %s\n",__LINE__,#x);return 1;}}while(false)

int main(){
    using isla::drawSeeded;
    // Fijar la secuencia de las dos semillas que inmovilizarían un registro aislado.
    unsigned zero=0,high=0x80000000u;
    for(int value:{44987,228,25368,17009})CHECK(drawSeeded(zero,65536)==value);
    for(int value:{33680,48545,26253,31847})CHECK(drawSeeded(high,65536)==value);
    for(unsigned start:{0u,1u,12u,168u,7919u,0x172e5cb9u,0x7fffffffu,0x80000000u,0xffffffffu}){
        unsigned seed=start;
        for(int count:{1,2,3,7,17,256,65535,65536,INT_MAX}){
            for(int i=0;i<512;++i){
                unsigned previous=seed;
                int result=drawSeeded(seed,count);
                CHECK(seed!=previous&&result>=0&&result<count);
            }
        }
        // Guardar y leer la única palabra debe bastar para reanudar los sorteos.
        std::stringstream save;
        save<<seed;
        unsigned restored=0;
        CHECK(save>>restored);
        for(int n=1;n<=512;++n){
            CHECK(drawSeeded(seed,n)==drawSeeded(restored,n));
            CHECK(seed==restored);
        }
    }

    // Incluye rangos que no dividen 65536. Medir también las parejas para
    // detectar secuencias que alternan siempre pese a tener buenos totales.
    constexpr int samples=1<<20;
    for(int count:{2,3,5,7,11,17}){
        std::array<int,17> singles{};
        std::array<int,17*17> pairs{};
        unsigned seed=0;
        int previous=drawSeeded(seed,count);
        for(int i=0;i<samples;++i){
            int current=drawSeeded(seed,count);
            CHECK(current>=0&&current<count);
            ++singles[current];
            ++pairs[previous*count+current];
            previous=current;
        }
        auto check=[&](const auto& bins,int n){
            const double expected=double(samples)/n;
            double chi=0;
            for(int i=0;i<n;++i){
                if(!bins[i])return false;
                const double delta=bins[i]-expected;
                chi+=delta*delta/expected;
            }
            std::printf("%d categorías, chi² %.2f\n",n,chi);
            return chi<2*n+20;
        };
        CHECK(check(singles,count));
        CHECK(check(pairs,count*count));
    }
    std::puts("OK azar de una palabra y reanudación");
}
