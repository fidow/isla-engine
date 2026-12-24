#include "recursos.hpp"
#include "engine/audio/room_mix.hpp"
#include <cstdio>
#include <cstdlib>

using namespace isla::audio;
using namespace lookout;
#define CHECK(test) do{if(!(test)){std::fprintf(stderr,"Error %d %s\n",__LINE__,#test);std::exit(1);}}while(false)

int main(){
    Synth synth,original;
    Effects fx;
    TavernMix mix;
    synth.start(&barMusic);
    original.start(&barMusic);
    std::array<float,1024> stereo{};
    const auto end=barMusic.at(Score::lead+2*barMusic.period);
    double dryEnergy=0,midEnergy=0,sideEnergy=0,jumps=0,dryJumps=0;
    float peak=0,last=0,previous=0;
    long long first=-1,firstDry=-1;
    for(long long i=0;i<end;i+=512){
        CHECK(fx.play(sounds::effect0010));
        mix.render(synth,fx,stereo,true);
        CHECK(!fx.active());
        for(int j=0;j<512;++j){
            float dry=original.sample(),l=stereo[2*j],r=stereo[2*j+1];
            float mid=(l+r)*.5f,side=(r-l)*.5f;
            CHECK(std::isfinite(l)&&std::isfinite(r));
            if(dry&&firstDry<0)firstDry=i+j;
            if((l||r)&&first<0)first=i+j;
            dryEnergy+=dry*dry;midEnergy+=mid*mid;sideEnergy+=side*side;
            jumps+=std::abs(mid-last)>.04f;dryJumps+=std::abs(dry-previous)>.04f;
            last=mid;previous=dry;
            peak=std::max({peak,std::abs(l),std::abs(r)});
        }
    }
    const double level=std::sqrt(midEnergy/dryEnergy),spread=std::sqrt(sideEnergy/midEnergy);
    std::printf("Bar HD, dos vueltas, inicio %lld/%lld, pico %.4f, nivel relativo %.4f, lateral %.4f, saltos %.0f/%.0f\n",
                first,firstDry,peak,level,spread,jumps,dryJumps);
    CHECK(peak>.15f&&peak<.95f&&firstDry==first&&first>0);
    CHECK(level>.90&&level<1.10&&spread>.06&&spread<.35);
    CHECK(jumps<dryJumps);
    // El fundido de vuelta no reinicia ni desplaza el reloj. Comparar
    // directamente con la misma ejecución en mono sin interrupciones.
    for(int k=0;k<8;++k){
        mix.render(synth,fx,stereo,false);
        for(int j=0;j<512;++j){
            float dry=original.sample();
            if(k>=4)CHECK(stereo[2*j]==dry&&stereo[2*j+1]==dry);
        }
    }
    CHECK(!mix.fading());
    mix.render(synth,fx,stereo,true);
    mix.reset();
    synth.start(nullptr);
    mix.render(synth,fx,stereo,false);
    for(float sample:stereo)CHECK(sample==0);
    // Otros temas y efectos se conservan muestra a muestra en ambos canales.
    // Las 512 muestras de silencio anteriores también avanzaron el divisor
    // del reloj de efectos. Los dos recorridos parten de su misma fase.
    Effects other=fx;
    for(auto score:{&chapterMusic,static_cast<const Score*>(nullptr)}){
        synth.start(score);original.start(score);
        if(!score){CHECK(fx.play(sounds::effect0010));CHECK(other.play(sounds::effect0010));}
        for(int i=0;i<80;++i){
            std::array<float,512> expected{};
            other.render(original,expected);
            mix.render(synth,fx,stereo,false);
            for(size_t j=0;j<expected.size();++j)
                CHECK(stereo[2*j]==expected[j]&&stereo[2*j+1]==expected[j]);
        }
    }
}
