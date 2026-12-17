#pragma once
#include "game/debug.hpp"

namespace lookout::debug {
// La consulta conserva solo textos y números. No retiene referencias a la partida.
struct Inspector {
    struct Field {
        std::u32string name,value;
        int ink;
    };
    struct Page {
        std::u32string title;
        std::vector<Field> fields;
    };
    std::vector<Page> pages;
    int index=0;
    static std::u32string number(int value){
        auto digits=std::to_string(value);
        return {digits.begin(),digits.end()};
    }
    void page(std::u32string title){pages.push_back({std::move(title),{}});}
    void add(std::u32string label,std::u32string text,int ink=11){
        pages.back().fields.push_back({std::move(label),std::move(text),ink});
    }
    void add(std::u32string label,const char32_t* text){add(std::move(label),std::u32string(text));}
    void add(std::u32string label,bool flag){add(std::move(label),flag?U"Sí":U"No",flag?10:7);}
    void add(std::u32string label,int n){add(std::move(label),number(n));}
    void move(int delta){
        if(!pages.empty())index=(index+delta+int(pages.size()))%int(pages.size());
    }
    void scene(const Coast& g,bool testing){
        page(U"Escena");
        add(U"Sala",int(g.location));
        add(U"Sala anterior",int(g.previousRoom));
        add(U"Objeto de entrada",g.entryObject);
        add(U"Posición X, Y",number(g.hero.pos.x)+U", "+number(g.hero.pos.y));
        add(U"Cámara X",g.screen.camera);
        add(U"Verbo",verbs[int(g.actions.selected)].label);
        add(U"Objetivo pendiente",g.onIsland()?g.landing.pending:g.pending?g.pending->id:0);
        add(U"Iluminación",int(g.screen.lights));
        add(U"Sesión",testing?U"Prueba":U"Partida");
    }
    void ship(const Coast& g){
        page(U"Barco");
        add(U"Cajón abierto",g.cabin.drawer);
        add(U"Libro",g.cabin.book);
        add(U"Marcapáginas",g.cabin.bookmark);
        add(U"Tinta",g.cabin.ink);
        add(U"Caja de cereales",g.supplies.cereal);
        add(U"Premio de la caja",g.supplies.prize);
        add(U"Armario abierto",g.supplies.cupboard);
        add(U"Cofre abierto",g.supplies.open);
        add(U"Receta",g.supplies.paper);
        page(U"Ingredientes de la olla");
        constexpr const char32_t* names[]={U"Tinta",U"Pólvora",U"Bandera",U"Cereales",
                                           U"Vino",U"Menta",U"Pollo",U"Canela"};
        static_assert(std::size(names)==std::size(departure::Stew::objects));
        for(size_t i=0;i<std::size(names);++i)add(names[i],g.stew.added.test(i));
        add(U"Total",number(int(g.stew.added.count()))+U" / 8");
        page(U"Travesía y cañón");
        add(U"Guiso completo",g.stew.complete());
        add(U"Porción de guiso",g.stew.portion);
        add(U"Isla avistada",g.stew.seen);
        add(U"Cacerola",g.supplies.pan);
        add(U"Cuerda de la bodega",g.supplies.holdRope);
        add(U"Mecha colocada",g.supplies.fuse);
        add(U"Cañón cargado",g.supplies.loaded);
        add(U"Objeto en llamas",g.supplies.flame);
        add(U"Mecha en curso",g.supplies.burning);
    }
};
}
