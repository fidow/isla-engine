// Métricas del lector clásico, sin exportar audio ni eventos musicales.
#include "recursos.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>

using namespace isla::audio;
using namespace lookout;

static const Score* score(int id){
    static constexpr const Score* table[]={
        &crateMusic,&shipMusic,&barMusic,&crewMusic,&churchMusic,
        &chapterMusic,&voyageTitleMusic,&landingMusic,&returnMusic,&openingMusic,
        &forestMusic,&prologue::theme,&ghostMusic,&islandMusic,&circusMusic,&trailMusic,
        &mysteryMusic,&jungleMusic,&endingMusic,&creditsMusic
    };
    return id==53?table[0]:id>=100&&id<=118?table[id-99]:nullptr;
}

struct Meter {
    long long samples=0;
    double peak=0,power=0,delta=0,previous=0;
    void sample(double v){
        if(!std::isfinite(v))std::exit(2);
        peak=std::max(peak,std::abs(v));
        power+=v*v;
        if(samples)delta+=(v-previous)*(v-previous);
        previous=v;
        ++samples;
    }
    void write()const{
        auto db=[](double power){return power>0?10*std::log10(power):-180;};
        std::printf(" %.5f %.5f %.5f",db(peak*peak),db(power/samples),db(delta/(samples-1)));
    }
};

template<class S>
static void switchTo(S& s,const Score* after){
    if constexpr(requires{s.transition(after,0);})s.transition(after,0);
    else s.start(after);
}

static long long boundary(int id,int pass){
    const auto* s=score(id);
    return s->at(Score::lead+pass*s->period);
}

static void track(int number){
    const auto* src=score(number);
    Synth s;
    s.start(src);
    long long start=-1,t=0;
    for(int pass=1;pass<=(src->loop?2:1);++pass){
        const auto end=boundary(number,pass);
        Meter all;
        for(;t<end;++t){
            auto v=s.sample();
            if(start<0&&std::abs(v)>.0003f)start=t;
            all.sample(v);
        }
        std::printf("T %d %d %lld %lld",number,pass,start,all.samples);
        all.write();
        std::puts("");
    }
}

// Las posiciones se miden desde el borde del bucle o el inicio de la pista.
static void edge(int number,int pass,int additional,int target){
    const auto t=pass?boundary(number,pass)+additional:additional;
    if(t<sampleRate/2)std::exit(4);
    Synth s;
    s.start(score(number),t-sampleRate/2);
    std::printf("B %d %d %d %d",number,pass,additional,target);
    constexpr int limits[]={-500,-100,-20,0,20,100,500};
    for(int i=1;i<7;++i){
        if(i==4&&target!=number)switchTo(s,score(target));
        Meter m;
        for(int p=limits[i-1]*sampleRate/1000;p<limits[i]*sampleRate/1000;++p)m.sample(s.sample());
        m.write();
    }
    std::puts("");
}

static void effect(int number,int length){
    Effects fx;
    int index=number-1-(number>53);
    if(index<0||index>=int(std::size(sounds::bank))||number==53)std::exit(5);
    fx.play(*sounds::bank[index]);
    Meter head,full;
    for(int i=0;i<length;++i){
        auto v=fx.sample();
        if(i<sampleRate/2)head.sample(v);
        full.sample(v);
    }
    std::printf("E %d %d",number,length);
    head.write();
    full.write();
    std::puts("");
}

int main(){
    int n,pass,dt,next;
    char op;
    while(std::scanf(" %c %d",&op,&n)==2){
        if(op=='T'&&score(n))track(n);
        else if(op=='B'&&score(n)&&std::scanf("%d%d%d",&pass,&dt,&next)==3&&(!next||score(next)))
            edge(n,pass,dt,next);
        else if(op=='E'&&std::scanf("%d",&dt)==1&&dt>0&&dt<sampleRate*300)effect(n,dt);
        else return 1;
    }
    return 0;
}
