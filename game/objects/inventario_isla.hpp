#pragma once
#include "game/cinematics/playa.hpp"
#include "engine/inventory/order.hpp"

namespace lookout::departure {
// Las posesiones proceden de los puzles. Este registro solo decide el orden.
// La instantánea evita construir nombres o reservar memoria en cada paso.
struct IslandOrder {
    InventoryOrder history;
    static auto snapshot(const Landing& landing){
        const auto& a=landing.atlas;
        const auto& t=a.tribe;
        unsigned fruit=landing.heldFruit();
        auto banana=[&](int i){return (fruit&(1u<<i))?GroveVisit::bananas[i]:0;};
        return std::array{
            banana(0),banana(1),banana(2),banana(3),banana(4),
            (landing.gap.held&1)?582:0,(landing.gap.held&2)?842:0,landing.gap.oars?253:0,
            (a.notes&16)?163:0,a.hasOptic()?843:0,a.powder?845:0,a.cannonball?846:0,
            t.skull?317:0,t.picker?321:0,t.idol?738:0,t.guide?311:0,t.guide?312:0,
            a.cargo.feather?780:0,a.cargo.jug?762:0,a.magnet.key?759:0,
            a.magnet.grease?775:0,a.magnet.tools?749:0,(a.cargo.root||a.home.bottle)?783:0
        };
    }
    static std::vector<int> owned(const auto& state){
        std::vector<int> ids;
        for(int id:state)if(id)ids.push_back(id);
        return ids;
    }
    template<class Item>
    void arrange(std::vector<Item>& entries)const{
        // EN 20 reserva antes de las recogidas un puesto para la llave
        // y otro para los memos. SC 93 y 163 solo cambian su propietario.
        for(int id:{277,292}){
            auto pos=std::find_if(entries.begin(),entries.end(),[&](auto& e){return e.id==id;});
            if(pos!=entries.end())std::rotate(pos,pos+1,entries.end());
        }
        history.arrange(entries);
    }
};
}
