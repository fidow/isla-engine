#include "recursos.hpp"
#include <cstdio>
using namespace lookout::sounds;
using namespace isla::audio;
#define CHECK(test) do{if(!(test)){std::fprintf(stderr,"Error %d: %s\n",__LINE__,#test);return 1;}}while(false)
int main(){
    // La carga reconstruye también las notas que ya estaban sonando.
    for(auto score:{&lookout::endingMusic,&lookout::creditsMusic}){
        Synth uninterrupted,restored;
        uninterrupted.start(score);
        constexpr int offset=sampleRate*4+321;
        for(int i=0;i<offset;++i)uninterrupted.sample();
        restored.start(score,offset);
        float peak=0;
        for(int i=0;i<8192;++i){
            auto v=uninterrupted.sample();
            peak=std::max(peak,std::abs(v));
            CHECK(std::abs(v-restored.sample())<0.0005f);
        }
        CHECK(peak>0.001f);
    }
    Effects fx;
    CHECK(std::size(bank)==70);
    int audible=0;
    for(auto sound:bank){
        CHECK(fx.play(*sound));
        float peak=0;
        for(int i=0;i<sampleRate*2&&fx.active();++i){
            auto v=fx.sample();
            CHECK(std::isfinite(v)&&std::abs(v)<1);
            peak=std::max(peak,std::abs(v));
        }
        if(peak>.0001f)++audible;
        else std::printf("Silent %td\n",std::find(std::begin(bank),std::end(bank),sound)-std::begin(bank));
        fx.stop(*sound);
        CHECK(!fx.active()&&fx.sample()==0);
    }
    CHECK(audible==70);
    CHECK(fx.play(effect0007));
    CHECK(!fx.play(effect0005));
    CHECK(fx.playing(effect0007));
    CHECK(fx.play(effect0036));
    CHECK(fx.playing(effect0036)&&fx.playing(effect0007));
    for(int i=0;i<sampleRate*3;++i)fx.sample();
    CHECK(fx.playing(effect0036)&&!fx.playing(effect0007));
    fx.stop(effect0036);
    CHECK(!fx.active());
    CHECK(fx.play(effect0021));
    int samples=0;
    while(samples<sampleRate&&fx.active()){fx.sample();++samples;}
    CHECK(samples==(20LL*sampleRate*2521*4+1193181)/1193182);
    std::printf("OK %d effects, groups, priority, clock and loop\n",audible);
}
