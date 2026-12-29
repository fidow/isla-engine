#include "recursos.hpp"
#include <cstdio>
#include <string_view>
using namespace lookout::sounds;
using namespace isla::audio;
#define CHECK(test) do{if(!(test)){std::fprintf(stderr,"Error %d: %s\n",__LINE__,#test);return 1;}}while(false)
// Misma unidad y mismo orden de registros que la sonda de research/partituras_ad.py.
static void traceMusic(){
    using namespace lookout;
    constexpr const Score* songs[]={&crateMusic,&shipMusic,&barMusic,&crewMusic,&churchMusic,
        &chapterMusic,&voyageTitleMusic,&landingMusic,&returnMusic,&openingMusic,&forestMusic,
        &prologue::theme,&ghostMusic,&islandMusic,&circusMusic,&trailMusic,&mysteryMusic,
        &jungleMusic,&endingMusic,&creditsMusic};
    for(size_t i=0;i<std::size(songs);++i){
        const auto& score=*songs[i];
        int passes=score.loop?2:1;
        std::printf("%d %d %lld\n",i?99+int(i):53,score.length,score.at(Score::lead+passes*score.period));
        for(int pass=0;pass<passes;++pass)for(auto n:score.notes){
            const auto& patch=score.patches[n.channel];
            int begin=Score::lead+score.period*pass+n.start;
            std::printf("%lld %lld %d %d %d %d",score.at(begin),score.at(begin+n.duration),
                        n.slot,n.pitch()&255,(n.pitch()>>8)|32,patch.feedback);
            for(auto op:{patch.modulator,patch.carrier})
                std::printf(" %d %d %d %d %d",op.characteristics,op.level,op.attackDecay,op.sustainRelease,op.wave);
            std::puts("");
        }
        std::puts("end");
    }
}
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--music"){
        traceMusic();
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--signal"){
        constexpr int limit=int((1200LL*sampleRate*2521*4+1193181)/1193182);
        for(auto effect:bank){
            Effects track;
            CHECK(track.play(*effect));
            double power=0,peak=0;
            int first=-1,count=0;
            while(count<limit&&track.active()){
                double v=track.sample();
                CHECK(std::isfinite(v));
                if(first<0&&std::abs(v)>1e-8)first=count;
                power+=v*v;
                peak=std::max(peak,std::abs(v));
                ++count;
            }
            CHECK(first>=0&&peak<1);
            std::printf("%d %d %d %.6f %.6f\n",first,count,int(track.active()),peak,std::sqrt(power/count));
        }
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--pairs"){
        for(auto a:bank)for(auto b:bank){
            Effects pair;
            pair.play(*a);
            for(int i=0;i<500;++i)pair.sample();
            bool accepted=pair.play(*b);
            std::printf("%d%d%d",int(accepted),int(pair.playing(*a)),int(pair.playing(*b)));
            // Al reiniciar el mismo efecto queda a la espera del pulso compartido.
            if(a==b)for(int i=0;i<200;++i)CHECK(pair.sample()==0);
            pair.stop(*a);
            std::printf("%d\n",int(pair.playing(*b)));
        }
        return 0;
    }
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
    // R133. Los registros de encendido se apagan en el relevo, pero la
    // salida conserva la liberación incluso antes de la primera nota nueva.
    {
        auto level=[](Synth& s,int count)->double{
            double power=0;
            for(int i=0;i<count;++i){
                auto v=s.sample();
                CHECK(std::isfinite(v)&&std::abs(v)<1);
                power+=v*v;
            }
            return 10*std::log10(power/count);
        };
        auto& ending=lookout::endingMusic;
        auto& credits=lookout::creditsMusic;
        Synth live;
        live.start(&ending,ending.length);
        live.transition(&credits);
        CHECK(std::abs(level(live,882)+43.)<4);
        CHECK(std::abs(level(live,3528)+47.5)<4);
        const auto boundary=credits.at(Score::lead+2*credits.period)+54111;
        // El segundo lector tiene 3.072 muestras de SDL aún sin consumir.
        Synth queued;
        live.start(&credits,boundary);
        queued.start(&credits,boundary+3072);
        live.transition(&lookout::shipMusic);
        queued.transition(&lookout::shipMusic,0,3072);
        Synth fresh;
        fresh.start(&lookout::shipMusic);
        double energy=0;
        for(int i=0;i<4410;++i){
            auto v=live.sample();
            CHECK(v==queued.sample()&&fresh.sample()==0);
            energy+=v*v;
        }
        CHECK(std::abs(10*std::log10(energy/4410)+24.)<4.);
        live.transition(nullptr);
        CHECK(!live.playing()&&live.hasVoices());
        for(int i=0;i<Voice::maxTail;++i)live.sample();
        CHECK(!live.hasVoices()&&live.sample()==0);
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
    {
        const auto& score=lookout::creditsMusic;
        CHECK(score.at(Score::lead)==6896&&score.length==1936760);
        CHECK(score.at(Score::lead+2*score.period)==3866624);
        Synth live;
        live.start(&score);
        for(int i=0;i<6896;++i)CHECK(!live.sample());
        int position=6896;
        for(int boundary:{score.length,3866624}){
            while(position<boundary){live.sample();++position;}
            Synth loaded;
            loaded.start(&score,position);
            float peak=0;
            for(int i=0;i<8192;++i){
                float v=live.sample();
                if(i<6896)peak=std::max(peak,std::abs(v));
                CHECK(std::abs(v-loaded.sample())<0.0005f);
                ++position;
            }
            CHECK(peak>0.001f);
        }
        // Último @CUE aceptado en una partida. La búsqueda salta vueltas completas.
        Synth late;
        late.start(&score,1000000000LL*1470);
        CHECK(late.playing()&&std::isfinite(late.sample()));
    }
    {
        // Forma 3 de AD 48 y 51. Los cuadrantes primero y tercero repiten
        // el mismo arco, incluso si la modulación cruza el origen.
        Oscillator wave({1,0,0,0,3},0);
        Oscillator rectified({1,0,0,0,2},0);
        for(int i=-16;i<16;++i){
            double angle=(i+.5)*tau/16;
            float expected=((i+16)%8<4)?float(std::abs(std::sin(angle))):0.f;
            CHECK(std::abs(wave.next(angle)-expected)<1e-6f);
            CHECK(std::abs(rectified.next(angle)-std::abs(std::sin(angle)))<1e-6);
        }
    }
    Effects fx;
    CHECK(std::size(bank)==70);
    {
        // Picos RMS de la copia en el muelle, la tienda, la cárcel y la cocina.
        // Las ventanas son de 1/300 s, véase research/auditoria_sonido_vga.py.
        auto level=[](const Effect& sound,int start,int bins=15,bool rms=false){
            Effects track;
            track.play(sound);
            double peak=0,total=0;
            for(int bin=0;bin<start+bins;++bin){
                double power=0;
                for(int i=0;i<sampleRate/300;++i){
                    const double v=track.sample();
                    power+=v*v;
                }
                if(bin>=start){
                    power/=sampleRate/300;
                    peak=std::max(peak,power);
                    total+=power;
                }
            }
            return 10*std::log10(rms?total/bins:peak);
        };
        CHECK(std::abs(level(effect0002,0,300)+17.47)<1.5);
        CHECK(std::abs(level(effect0003,0,300)+17.04)<1.5);
        CHECK(std::abs(level(effect0007,0,45)+26.63)<1.5);
        CHECK(std::abs(level(effect0010,0,300)+14.10)<1.);
        CHECK(std::abs(level(effect0010,0,300,true)+20.30)<.5);
        CHECK(std::abs(level(effect0030,0,300)+29.53)<1.);
        CHECK(std::abs(level(effect0030,0,300,true)+30.58)<.5);
        CHECK(std::abs(level(effect0047,0,300)+20.81)<1.5);
        CHECK(std::abs(level(effect0048,0,300)+21.77)<2.);
        CHECK(std::abs(level(effect0067,3)+35.67)<1.);
        CHECK(std::abs(level(effect0069,3)+16.32)<1.);
        CHECK(std::abs(level(effect0070,60)+27.21)<1.);
    }
    {
        // Medianas de los primeros 500 ms de 52 fuegos en tres partidas.
        // research/auditoria_sonido_mezcla.py separa los ataques sin música.
        struct Firework{const Effect& effect;double peak,rms;};
        const Firework fireworks[]={
            {effect0017,-9.483,-19.966}, {effect0018,-9.826,-22.178},
            {effect0019,-5.908,-16.943}, {effect0020,-5.753,-15.590}
        };
        for(const auto& fire:fireworks){
            Effects track;
            CHECK(track.play(fire.effect));
            double peak=0,power=0;
            for(int i=0;i<sampleRate/2;++i){
                const double v=track.sample();
                peak=std::max(peak,std::abs(v));
                power+=v*v;
            }
            CHECK(std::abs(20*std::log10(peak)-fire.peak)<1.);
            CHECK(std::abs(10*std::log10(power/(sampleRate/2))-fire.rms)<.75);
        }
    }
    {
        // Los dos ataques de AD 10 se distinguen en la señal del cable.
        // La primera voz aislada y la mezcla deben coincidir hasta la segunda.
        auto first=effect0010;
        first.lines=first.lines.first(1);
        Effects single,both;
        CHECK(single.play(first)&&both.play(effect0010));
        int start=-1,next=-1;
        for(int i=0;i<1000&&next<0;++i){
            float a=single.sample(),b=both.sample();
            if(start<0&&std::abs(a)>.0001f)start=i;
            if(std::abs(b-a)>.0001f)next=i;
        }
        CHECK(start>=0&&next-start==176);
    }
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
        fx={};
        fx.play(sound);
        int samples=0;
        while(samples<sampleRate*6&&fx.active()){fx.sample();++samples;}
        return !fx.active()&&samples==(1LL*ticks*sampleRate*2521*4+1193181)/1193182;
    };
    CHECK(duration(effect0021,22));
    CHECK(duration(effect0010,612));
    CHECK(duration(effect0012,36));
    // Al entrar a mitad de ciclo, la voz corta comparte el siguiente pulso.
    for(int delay:{0,1,93,187,372,500,745}){
        fx={};
        CHECK(fx.play(effect0036));
        for(int i=0;i<delay;++i)fx.sample();
        CHECK(fx.play(effect0012));
        int end=delay;
        while(fx.playing(effect0012)&&end<sampleRate){fx.sample();++end;}
        auto periods=1LL*delay*1193182/(sampleRate*2521*4);
        CHECK(end==((periods+36)*sampleRate*2521*4+1193181)/1193182);
        CHECK(fx.playing(effect0036));
    }
    // Las voces de dos grupos se suman sin adelantarse ni perder muestras.
    Effects mixed,left,right;
    CHECK(mixed.play(effect0010)&&left.play(effect0010));
    for(int i=0;i<sampleRate;++i){
        if(i==500)CHECK(mixed.play(effect0036)&&right.play(effect0036));
        if(i==12000){mixed.stop(effect0010);left.stop(effect0010);}
        float a=left.sample(),b=right.sample();
        CHECK(std::abs(mixed.sample()-(a+b))<0.000001f);
    }
    // SC 159 sigue enviando efectos mientras está activo SC 140.
    // 12B52 los descarta tanto durante AD 117 como durante AD 118.
    for(auto score:{&lookout::endingMusic,&lookout::creditsMusic}){
        Synth song,plain;
        song.start(score);plain.start(score);
        Effects group;
        float energy=0;
        for(int n=0;n<28;++n){
            std::array<float,512> samples{};
            for(auto effect:{&effect0017,&effect0018,&effect0019,&effect0020}){
                CHECK(group.play(*effect));
                group.render(song,samples);
                CHECK(!group.active());
                for(float value:samples){
                    CHECK(value==plain.sample());
                    energy+=value*value;
                }
            }
        }
        CHECK(energy>0);
    }
    Synth song,reference;
    song.start(&lookout::endingMusic);
    reference.start(&lookout::endingMusic);
    std::array<float,512> block{};
    for(int i=0;i<16;++i){
        CHECK(fx.play(effect0010));
        fx.render(song,block);
        CHECK(!fx.active());
        for(float v:block)CHECK(v==reference.sample());
    }
    song.start(nullptr);
    fx.render(song,block);
    for(float v:block)CHECK(v==0);
    CHECK(fx.play(effect0010));
    fx.render(song,block);
    CHECK(std::any_of(block.begin(),block.end(),[](float v){return v!=0;}));
    std::printf("OK %d effects, groups, priority, clock and loop\n",audible);
}
