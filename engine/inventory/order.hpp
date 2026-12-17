#pragma once
#include <algorithm>
#include <utility>
#include <vector>

namespace isla {
// El estado de la aventura determina la propiedad. Aquí solo conservamos
// el orden en que aparecieron los objetos desde que se empezó a observar.
class InventoryOrder {
    std::vector<int> sequence;
    static bool contains(const std::vector<int>& items,int id){
        return std::find(items.begin(),items.end(),id)!=items.end();
    }
public:
    const std::vector<int>& acquired()const{return sequence;}
    bool update(const std::vector<int>& before,const std::vector<int>& now){
        std::erase_if(sequence,[&](int id){return !contains(now,id);});
        bool added=false;
        for(int id:now)if(!contains(before,id)&&!contains(sequence,id)){
            sequence.push_back(id);
            added=true;
        }
        return added;
    }
    bool restore(const std::vector<int>& saved,const std::vector<int>& owned){
        std::vector<int> checked;
        for(int id:saved){
            if(!contains(owned,id)||contains(checked,id))return false;
            checked.push_back(id);
        }
        sequence=std::move(checked);
        return true;
    }
    template<class Item>
    void arrange(std::vector<Item>& items)const{
        for(int id:sequence){
            auto pos=std::find_if(items.begin(),items.end(),[&](const auto& entry){return entry.id==id;});
            if(pos!=items.end())std::rotate(pos,pos+1,items.end());
        }
    }
};
}
