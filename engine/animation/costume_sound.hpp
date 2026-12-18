#pragma once
#include "engine/core/types.hpp"
#include <algorithm>

namespace isla {
// DC85–DCAB. La marca 78h se consume al avanzar a la siguiente celda.
// Se conserva una pista de avisos independiente para cada capa.
class SoundCostume {
    struct Cue {int action,cycle,period;};
    std::vector<Cue> cues;
public:
    Costume suit;
    explicit SoundCostume(const Costume& source):suit(source){
        for(auto& [action,tracks]:suit.actions){
            for(auto& track:tracks){
                auto& frames=track.frames;
                const int length=int(frames.size()-std::count(frames.begin(),frames.end(),-4));
                if(length==int(frames.size()))continue;
                int next=0;
                for(int frame:frames){
                    if(frame!=-4)frames[next++]=frame;
                    else if(length>0&&(next>0||track.loop))
                        cues.push_back({action,next?next-1:length-1,track.loop?length:0});
                }
                frames.resize(next);
            }
        }
    }
    bool soundAfter(int action,int cycle)const{
        for(auto cue:cues)
            if(cue.action==action&&(cue.period?cycle%cue.period:cycle)==cue.cycle)return true;
        return false;
    }
};
}
