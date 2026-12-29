#pragma once
#include <algorithm>
#include <utility>
#include <vector>

namespace isla {
// El estado de la aventura determina la propiedad. Aquí solo conservamos
// el orden en que aparecieron los objetos desde que se empezó a observar.
class InventoryOrder {
    std::vector<int> sequence;
    static bool take(std::vector<int>& items,int id){
        auto it=std::find(items.begin(),items.end(),id);
        if(it==items.end())return false;
        items.erase(it);
        return true;
    }
public:
    const std::vector<int>& acquired()const{return sequence;}
    void removeFirst(int id){take(sequence,id);}
    bool update(const std::vector<int>& before,const std::vector<int>& now){
        // Una misma referencia puede ocupar varios puestos. Cada adquisición
        // debe corresponder a una copia que aún esté en posesión del jugador.
        auto available=now;
        std::erase_if(sequence,[&](int id){return !take(available,id);});
        auto prior=before;
        bool added=false;
        for(int id:now)if(!take(prior,id)&&take(available,id)){
            sequence.push_back(id);
            added=true;
        }
        return added;
    }
    bool restore(const std::vector<int>& saved,const std::vector<int>& owned){
        auto available=owned;
        for(int id:saved)if(!take(available,id))return false;
        sequence=saved;
        return true;
    }
    template<class Item>
    void arrange(std::vector<Item>& items)const{
        auto edge=items.end();
        for(auto id=sequence.rbegin();id!=sequence.rend();++id){
            auto pos=std::find_if(items.begin(),edge,[&](const auto& entry){return entry.id==*id;});
            if(pos!=edge){
                std::rotate(pos,pos+1,edge);
                --edge;
            }
        }
    }
};
}
