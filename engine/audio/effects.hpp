#pragma once
#include "engine/audio/music.hpp"

namespace isla::audio {
struct Ramp { int time,value; };
struct Modulation {
    bool enabled,randomHold,repeat,retrigger;
    int target,limit;
    Ramp first,second;
    int hold,release;
};
struct Change { Modulation controls[2]; };
struct Segment {
    int low,high;
    Instrument patch;
    std::span<const Change> changes;
};
struct Line { bool loop; std::span<const Segment> segments; };
struct Effect { int priority,group; std::span<const Line> lines; };

namespace fx {
constexpr int times[]={1,4,6,8,10,14,18,24,36,64,100,160,240,340,600,1200};
constexpr int maxima[]={255,7,63,15,63,15,0};
struct Envelope {
    int phase=0,elapsed=0,duration=1,from=0,to=0,age=0;
    void enter(const Modulation& m,int start,unsigned& random){
        elapsed=0;from=to=start;
        if(phase<2){
            auto ramp=phase==0?m.first:m.second;
            duration=times[ramp.time];
            to=(maxima[m.target]*ramp.value+7)/15;
        }else if(phase==2){
            duration=times[m.hold];
            if(m.randomHold){
                random=random*1664525u+1013904223u;
                duration=1+int((random>>16)*unsigned(duration)/65536);
            }
        }else{duration=times[m.release];to=0;}
    }
    bool advance(const Modulation& m,int& value,unsigned& random,bool& trigger){
        if(!m.enabled)return false;
        ++age;
        ++elapsed;
        value=from+(to-from)*elapsed/duration;
        if(m.limit&&age>=m.limit)return true;
        if(elapsed==duration){
            if(++phase==4){
                if(!m.repeat)return true;
                phase=0;
                trigger|=m.retrigger;
            }
            enter(m,value,random);
        }
        return false;
    }
};
struct Channel {
    const Line* line=nullptr;
    size_t segment=0,change=0;
    Envelope envelope[2];
    int values[7]{};
    Oscillator mod,carrier;
    float amp=0,decay=1,sustain=0,last=0;
    int age=0,attack=1;
    unsigned random=71;
    const Segment& patch()const{return line->segments[segment];}
    void tune(bool trigger){
        auto& p=patch();
        int fnum=(p.high&3)*256+values[0];
        double hz=std::ldexp(fnum*49716.,((p.high>>2)&7)-20);
        auto adjust=[&](Oscillator& oscillator,Operator op,int volume,int factor){
            double phase=oscillator.phase;
            op.level=63-values[volume];op.characteristics=values[factor];
            oscillator=Oscillator(op,hz);
            if(!trigger)oscillator.phase=phase;
        };
        adjust(carrier,p.patch.carrier,2,3);
        adjust(mod,p.patch.modulator,4,5);
        if(trigger){
            auto& op=p.patch.carrier;
            age=0;last=0;amp=1;
            attack=int(sampleRate*(.001+.001*std::exp2((15-(op.attackDecay>>4))*.65)));
            decay=float(std::exp(-std::exp2((op.attackDecay&15)*.64)/sampleRate));
            sustain=(op.characteristics&32)?float(std::exp2(-(op.sustainRelease>>4)/2.)):0;
        }
    }
    void begin(){
        auto& p=patch();
        if(!change){
            values[0]=p.low;values[1]=(p.patch.feedback>>1)&7;
            values[2]=63-(p.patch.carrier.level&63);values[3]=p.patch.carrier.characteristics&15;
            values[4]=63-(p.patch.modulator.level&63);values[5]=p.patch.modulator.characteristics&15;
            values[6]=0;
        }
        for(int i=0;i<2;++i){
            auto& m=p.changes[change].controls[i];
            envelope[i]={};
            if(m.enabled)envelope[i].enter(m,values[m.target],random);
        }
        tune(true);
    }
    void tick(){
        bool next=false,trigger=false;
        for(int i=0;i<2;++i){
            auto& m=patch().changes[change].controls[i];
            if(m.enabled)next|=envelope[i].advance(m,values[m.target],random,trigger);
        }
        if(!next){tune(trigger);return;}
        if(++change==patch().changes.size()){
            change=0;
            if(++segment==line->segments.size()){
                if(!line->loop){line=nullptr;return;}
                segment=0;
            }
        }
        begin();
    }
    float sample(){
        float gain=age<attack?float(age)/attack:sustain+(1-sustain)*amp;
        if(age>=attack)amp*=decay;
        if(age<sampleRate*10)++age;
        last=mod.next(last*values[1]*.45);
        float s=(patch().patch.feedback&1)?.5f*(last+carrier.next()):carrier.next(last*4.5);
        return .25f*gain*s;
    }
};
struct Group {
    const Effect* effect=nullptr;
    Channel channels[3];
    unsigned clock=0;
    void start(const Effect& e){
        effect=&e;clock=0;
        for(size_t i=0;i<3;++i){
            auto& c=channels[i];c={};
            if(i<e.lines.size()){c.line=&e.lines[i];c.begin();}
        }
    }
    float sample(){
        if(!effect)return 0;
        float sum=0;
        for(auto& c:channels)if(c.line)sum+=c.sample();
        // El controlador AD actualiza los efectos cada cuatro interrupciones.
        clock+=1193182;
        constexpr unsigned period=sampleRate*2521u*4u;
        if(clock>=period){
            clock-=period;
            bool any=false;
            for(auto& c:channels)if(c.line){c.tick();any|=c.line!=nullptr;}
            if(!any)effect=nullptr;
        }
        return sum;
    }
};
}
class Effects {
    std::array<fx::Group,3> groups{};
public:
    bool play(const Effect& e){
        auto& g=groups.at(e.group);
        if(g.effect&&g.effect->priority>e.priority)return false;
        g.start(e);return true;
    }
    void stop(const Effect& e){
        auto& g=groups.at(e.group);
        if(g.effect==&e)g.effect=nullptr;
    }
    bool playing(const Effect& e)const{return groups.at(e.group).effect==&e;}
    bool active()const{
        for(auto& g:groups)if(g.effect)return true;
        return false;
    }
    float sample(){
        float mix=0;
        for(auto& g:groups)mix+=g.sample();
        return mix;
    }
};
}
