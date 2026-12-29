// Análisis del reproductor instalado y de la salida SDL. Sin exportar sonido.
#include "recursos.hpp"
#include <SDL3/SDL.h>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string_view>

using namespace isla::audio;
using namespace lookout;
#define CHECK(test) do{if(!(test)){std::fprintf(stderr,"Error %d: %s (%s)\n",__LINE__,#test,SDL_GetError());std::exit(1);}}while(false)

struct Level {
    long long count=0;
    double peak=0,power=0;
    bool valid=true;
    void sample(double v){
        valid=valid&&std::isfinite(v);
        peak=std::max(peak,std::abs(v));
        power+=v*v;
        ++count;
    }
    double rms()const{return count?std::sqrt(power/count):0;}
};

static std::mutex guard;
static Level mixer;
static int channels=0,rate=0;
static void SDLCALL postmix(void*,const SDL_AudioSpec* spec,float* data,int bytes){
    std::lock_guard lock(guard);
    channels=spec->channels;
    rate=spec->freq;
    for(int i=0;i<bytes/int(sizeof(float));++i)mixer.sample(data[i]);
}

// El envoltorio obtiene el dispositivo virtual exacto de la aplicación.
static SDL_AudioStream* stream=nullptr;
static SDL_AudioStream* openMeter(SDL_AudioDeviceID id,const SDL_AudioSpec* spec,
                                  SDL_AudioStreamCallback callback,void* context){
    stream=SDL_OpenAudioDeviceStream(id,spec,callback,context);
    return stream;
}
static Synth reference;
static int remaining=0;
static double worst=0;
static Level releaseHead;
static bool stopping=false;
static bool compareAndPut(SDL_AudioStream* destination,const void* bytes,int count){
    if(stopping)for(int i=0;i<count/int(sizeof(float))&&releaseHead.count<4410;++i)
        releaseHead.sample(static_cast<const float*>(bytes)[i]);
    for(int i=0;remaining&&i<count/int(sizeof(float));++i){
        double v=static_cast<const float*>(bytes)[i];
        worst=std::max(worst,std::abs(v-reference.sample()));
        --remaining;
    }
    return SDL_PutAudioStreamData(destination,bytes,count);
}

#define SDL_OpenAudioDeviceStream openMeter
#define SDL_PutAudioStreamData compareAndPut
#include "engine/platform/audio.hpp"
#undef SDL_OpenAudioDeviceStream
#undef SDL_PutAudioStreamData

static void player(){
    CHECK(SDL_SetHintWithPriority(SDL_HINT_AUDIO_DRIVER,"dummy",SDL_HINT_OVERRIDE));
    CHECK(SDL_SetHintWithPriority(SDL_HINT_AUDIO_FREQUENCY,"44100",SDL_HINT_OVERRIDE));
    CHECK(SDL_SetHintWithPriority(SDL_HINT_AUDIO_CHANNELS,"2",SDL_HINT_OVERRIDE));
    Output out;
    CHECK(out.open()&&stream);
    CHECK(std::string_view(SDL_GetCurrentAudioDriver())=="dummy");
    auto device=SDL_GetAudioStreamDevice(stream);
    CHECK(device&&SDL_SetAudioPostmixCallback(device,postmix,nullptr));
    std::array<Effects,2> sessions;
    int session=0;
    auto window=[&](int n,const Score* score,const char* label,int tick,bool mute,bool pause){
        auto start=SDL_GetTicks();
        bool measuring=false;
        stopping=!score&&!mute&&!pause;
        releaseHead={};
        Uint64 ready=0;
        for(;;){
            auto elapsed=SDL_GetTicks()-start;
            CHECK(elapsed<6000);
            if(elapsed>=200&&!measuring&&(!stopping||SDL_AudioDevicePaused(device))){
                std::lock_guard lock(guard);
                mixer={};
                measuring=true;
                ready=elapsed;
            }
            if(measuring&&elapsed-ready>=600)break;
            out.update(score,sessions[session],pause,mute,tick<0?-1:1470LL*tick);
            SDL_Delay(5);
        }
        bool quiet=pause||mute||!score;
        auto paused=SDL_AudioDevicePaused(device);
        if(mute)CHECK(SDL_GetAudioStreamQueued(stream)==0);
        std::lock_guard lock(guard);
        CHECK(paused==quiet&&mixer.valid);
        CHECK(quiet?mixer.peak==0:(mixer.peak>0.0003&&mixer.peak<1&&channels>0&&rate>0));
        CHECK(!remaining&&worst<0.0005);
        if(stopping){
            CHECK(releaseHead.valid&&releaseHead.count>0&&releaseHead.peak>0.0003);
            std::printf("release %d %lld %llu %.8g %.8g\n",n,releaseHead.count,
                        static_cast<unsigned long long>(ready),releaseHead.peak,releaseHead.rms());
        }
        std::printf("sdl %d %s %d %d %lld %d %.8g %.8g %.8g\n",n,label,rate,channels,
                    mixer.count,paused,mixer.peak,mixer.rms(),worst);
        worst=0;
    };
    auto passage=[&](int n,const Score* song,int clock){
        window(n,song,"start",0,false,false);
        window(n,song,"pause",18,false,true);
        window(n,song,"continue",18,false,false);
        CHECK(sessions[session].play(sounds::effect0018));
        window(n,song,"mute",36,true,false);
        CHECK(!sessions[session].active());
        // Comparar las primeras 8.192 muestras enviadas al recobrar el
        // sonido con las de una pasada continua desde la misma pista.
        reference.start(song);
        for(int i=0;i<clock*1470;++i)reference.sample();
        remaining=8192;
        window(n,song,"recover",clock,false,false);
        window(n,nullptr,"stop",0,false,false);
    };
    passage(110,&prologue::theme,1893);
    passage(117,&endingMusic,770);
    passage(118,&creditsMusic,1420);
    // Dos escenas coexistentes impiden que una carga reutilice la sesión.
    // Una carga real reinicia la misma pista incluso si no cambia su número.
    auto reload=[&](int n,const Score* song,int offset){
        window(n,song,"before_load",offset,false,false);
        reference.start(song);
        remaining=8192;
        session^=1;
        window(n,song,"after_load",offset<0?-1:0,false,false);
    };
    reload(103,&churchMusic,-1);
    reload(111,&ghostMusic,-1);
    reload(117,&endingMusic,770);
    reload(118,&creditsMusic,1420);
    CHECK(SDL_SetAudioPostmixCallback(device,nullptr,nullptr));
}

static void scores(){
    auto take=[](int n,const Score* score){
        Synth synth;
        synth.start(score);
        const auto first=score->at(Score::lead+score->period);
        const auto second=score->loop?score->at(Score::lead+2*score->period):first;
        long long start=-1;
        Level energy;
        for(long long i=0;i<second;++i){
            auto value=synth.sample();
            if(start<0&&std::abs(value)>.0003f)start=i;
            energy.sample(value);
        }
        CHECK(start>=0&&energy.valid&&energy.peak<1);
        std::printf("track %d %lld %lld %lld %.9g %.9g\n",n,start,first,second-first,energy.peak,energy.rms());
    };
    take(110,&prologue::theme);
    take(108,&openingMusic);
    take(104,&chapterMusic);
    take(103,&churchMusic);
    take(111,&ghostMusic);
    take(53,&crateMusic);
    take(117,&endingMusic);
    take(118,&creditsMusic);
    take(100,&shipMusic);
    take(115,&mysteryMusic);
    take(112,&islandMusic);
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--tracks"){scores();return 0;}
    if(argc!=1)return 2;
    player();
    SDL_Quit();
    return 0;
}
