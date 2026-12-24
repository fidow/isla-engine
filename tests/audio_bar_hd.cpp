#include "recursos.hpp"
#include "engine/audio/room_mix.hpp"
#include <cstdio>
#include <cstdlib>
#include <fstream>

using namespace isla::audio;
using namespace lookout;
#define CHECK(test) do{if(!(test)){std::fprintf(stderr,"Error %d %s\n",__LINE__,#test);std::exit(1);}}while(false)

int main(int argc,char** argv){
    CHECK(argc==2);
    std::ifstream input(argv[1],std::ios::binary|std::ios::ate);
    CHECK(input&&input.tellg()>16);
    std::vector<unsigned char> data(static_cast<size_t>(input.tellg()));
    input.seekg(0);
    CHECK(input.read(reinterpret_cast<char*>(data.data()),data.size()));
    std::span<const unsigned char> bytes=data;
    TavernTrack band;
    CHECK(band.load(bytes,barMusic));
    CHECK(bytes.size()>8&&std::memcmp(bytes.data(),"ISLA4X02",8)==0);
    const long long frames=band.pcm.size()/2;
    constexpr long long intro=980572;
    CHECK(frames>=120*sampleRate&&frames<=180*sampleRate);
    // Al terminar la antigua vuelta debe sonar otra interpretación.
    for(long long start=intro;start+sampleRate<frames;start+=intro){
        CHECK(!std::equal(band.pcm.begin(),band.pcm.begin()+2*sampleRate,
                          band.pcm.begin()+2*start));
    }
    // Longitud de PCM incoherente, fuera de presupuesto o bloque truncado.
    for(int pos:{0,8,11,15}){
        data[pos]^=128;
        std::span<const unsigned char> wrong=data;
        CHECK(!band.load(wrong,barMusic)&&wrong.size()==data.size());
        data[pos]^=128;
    }

    Synth synth,original;
    Effects fx;
    TavernMix mix;
    synth.start(&barMusic);
    original.start(&barMusic);
    std::array<float,1024> stereo{};
    const auto lead=barMusic.at(Score::lead);
    auto checkRecording=[&](long long at,int i){
        const auto frame=size_t((at-lead)%frames);
        for(int c=0;c<2;++c)
            CHECK(stereo[2*i+c]==band.pcm[2*frame+c]/32768.f);
    };
    double dryEnergy=0,midEnergy=0,sideEnergy=0;
    float peak=0;
    for(long long i=0;i<lead+2*frames;i+=512){
        CHECK(fx.play(sounds::effect0010));
        mix.render(synth,fx,stereo,band,true);
        CHECK(!fx.active());
        for(int j=0;j<512;++j){
            float dry=original.sample(),l=stereo[2*j],r=stereo[2*j+1];
            float mid=(l+r)*.5f,side=(r-l)*.5f;
            if(i+j<=lead)CHECK(!l&&!r);
            if(i+j>=lead+220)checkRecording(i+j,j);
            dryEnergy+=dry*dry;midEnergy+=mid*mid;sideEnergy+=side*side;
            peak=std::max({peak,std::abs(l),std::abs(r)});
        }
    }
    const double level=std::sqrt(midEnergy/dryEnergy),spread=std::sqrt(sideEnergy/midEnergy);
    std::printf("Bar HD, dos vueltas de %lld pares, pico %.4f, nivel relativo %.4f, lateral %.4f\n",
                frames,peak,level,spread);
    CHECK(peak>.25f&&peak<.95f&&level>.65&&level<1.20&&spread>.09&&spread<.50);
    for(int c=0;c<2;++c)
        CHECK(std::abs(int(band.pcm[c])-band.pcm[2*(frames-1)+c])<1000);

    // Dos cambios y un cambio interrumpido en mitad del fundido. La
    // partitura de referencia avanza sin parar durante toda la prueba.
    for(bool enabled:{false,true,false,true}){
        for(int k=0;k<8;++k){
            const auto start=original.elapsed();
            mix.render(synth,fx,stereo,band,enabled);
            for(int j=0;j<512;++j){
                float dry=original.sample();
                if(k>=5){
                    if(enabled)checkRecording(start+j,j);
                    else CHECK(stereo[2*j]==dry&&stereo[2*j+1]==dry);
                }else if(!k&&!j){
                    float before=band.pcm[2*((start-lead)%frames)]/32768.f;
                    CHECK(std::abs(stereo[0]-(enabled?dry:before))<.001f);
                }
            }
            CHECK(synth.elapsed()==original.elapsed());
        }
    }
    mix.render(synth,fx,stereo,band,false);
    mix.render(synth,fx,stereo,band,true);
    checkRecording(synth.elapsed()-1,511);

    // Entrada desde un guardado en mitad de la música y justo antes de
    // una repetición. No se debe colar el timbre clásico al restaurar.
    for(auto offset:{lead+intro-21,lead+frames/3,lead+3*frames-21}){
        mix.reset();
        synth.start(&barMusic,offset);
        mix.render(synth,fx,stereo,band,true);
        for(int j=0;j<512;++j)checkRecording(offset+j,j);
    }
    synth.start(nullptr);
    mix.render(synth,fx,stereo,band,true);
    for(float sample:stereo)CHECK(sample==0);
    // En otra sala o sin paquete, el sintetizador y los efectos deben
    // seguir coincidiendo muestra por muestra con el juego clásico.
    Effects other=fx;
    for(auto score:{&chapterMusic,static_cast<const Score*>(nullptr),&barMusic}){
        synth.start(score);original.start(score);
        if(!score){CHECK(fx.play(sounds::effect0010));CHECK(other.play(sounds::effect0010));}
        TavernTrack empty;
        for(int i=0;i<80;++i){
            std::array<float,512> expected{};
            other.render(original,expected);
            mix.render(synth,fx,stereo,score==&barMusic?empty:band,true);
            for(size_t j=0;j<expected.size();++j)
                CHECK(stereo[2*j]==expected[j]&&stereo[2*j+1]==expected[j]);
        }
    }
}
