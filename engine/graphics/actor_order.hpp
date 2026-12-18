#pragma once
#include <array>
#include <utility>

namespace isla {
// B83E–B8B4. El orden inicial lo fija el número del actor. Los intercambios
// indirectos pueden invertir dos actores que tengan los pies a la misma altura.
class ActorOrder {
    static constexpr int limit=12;
    std::array<int,limit+1> feet{};
    std::array<bool,limit+1> present{};
public:
    void add(int actor,int y){
        feet.at(actor)=y;
        present.at(actor)=true;
    }
    template<class Draw>
    void each(Draw draw)const{
        std::array<int,limit> ids{};
        int count=0;
        for(int id=1;id<=limit;++id)if(present[id])ids[count++]=id;
        for(int i=0;i<count;++i)
            for(int j=0;j<count;++j)
                if(feet[ids[i]]<feet[ids[j]])std::swap(ids[i],ids[j]);
        for(int i=0;i<count;++i)draw(ids[i]);
    }
};
}
