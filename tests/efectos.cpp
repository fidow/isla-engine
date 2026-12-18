#include "recursos.hpp"
#include <cstdio>
#include <string_view>
using namespace lookout::sounds;
using namespace isla::audio;
#define CHECK(test) do{if(!(test)){std::fprintf(stderr,"Error %d: %s\n",__LINE__,#test);return 1;}}while(false)
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--trace"){
        for(auto sound:bank){
            fx::Group group;
            group.start(*sound);
            unsigned random=1;
            for(int i=0;i<1200&&group.effect;++i){
                group.tick(random);
                for(auto& c:group.channels){
                    if(!c.line)std::printf(" -");
                    else std::printf(" %d,%d,%d,%d,%d,%d,%d,%d,%d",c.pending?1:2,c.values[0],c.patch().high|32,
                        c.values[1],c.values[2],c.values[3],c.values[4],c.values[5],int(c.age==0));
                    if(c.line)++c.age;
                }
                std::puts("");
            }
            std::puts("end");
        }
        return 0;
    }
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
    // Duraciones desde la orden hasta la retirada de la última voz.
    auto duration=[&](const Effect& sound,int ticks){
        fx.play(sound);
        int samples=0;
        while(samples<sampleRate*6&&fx.active()){fx.sample();++samples;}
        return !fx.active()&&samples==(1LL*ticks*sampleRate*2521*4+1193181)/1193182;
    };
    CHECK(duration(effect0021,22));
    CHECK(duration(effect0010,612));
    CHECK(duration(effect0012,36));
    std::printf("OK %d effects, groups, priority, clock and loop\n",audible);
}
