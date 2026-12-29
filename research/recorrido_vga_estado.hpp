#pragma once
// Consultas de solo lectura para el banco de recorridos VGA.
#include <sstream>
#include <string_view>

namespace recorrido_vga {
inline std::string json(std::u32string_view text){
    static constexpr char hex[]="0123456789abcdef";
    std::string out="\"";
    for(char32_t c:text){
        if(c==U'\\'||c==U'"'){out+='\\';out+=char(c);}
        else if(c<32){
            out+="\\u00";out+=hex[c>>4];out+=hex[c&15];
        }else if(c<128)out+=char(c);
        else{
            if(c<=0x7ff)out+=char(0xc0|(c>>6));
            else{
                if(c<=0xffff)out+=char(0xe0|(c>>12));
                else{
                    out+=char(0xf0|(c>>18));
                    out+=char(0x80|((c>>12)&63));
                }
                out+=char(0x80|((c>>6)&63));
            }
            out+=char(0x80|(c&63));
        }
    }
    out+='"';
    return out;
}

// Identificadores de SC 22 para las doce órdenes ordinarias.
inline int verb(isla::Verb v){
    constexpr int ids[]={1,2,6,7,10,11,13,3,8,9,4,5};
    return ids[int(v)];
}
inline void rng(std::ostream& out,const isla::ScriptRandom& value){
    out<<'['<<value.first<<','<<value.second<<']';
}
struct Comma {
    bool first=true;
    const char* operator()(){if(!first)return ",";first=false;return "";}
};
}

namespace lookout {
struct InspectorRecorridoVga {
    using Game=Coast;
    using L=Location;
    // En Mêlée los tres alimentos y las actas tienen índices locales.
    static int original(const Game& g,int id){
        if(g.aboard()||g.onIsland())return id;
        return id==-3?472:Game::originalItem(id);
    }
    static int item(const Game& g){
        if(g.onIsland()){
            if(weddingRoom(g.location)&&g.landing.atlas.wedding.finale.active())return g.landing.atlas.wedding.finale.selected;
            if(g.location==L::Crack&&g.landing.gap.selected)return g.landing.gap.selected==1?582:842;
            return g.landing.selectedItem;
        }
        int id=g.selectedItem();
        if(id==-1)id=g.food.usingItem;
        return id==-1?0:original(g,id);
    }
    static auto slots(const Game& g){
        if(!g.onIsland()||(g.islandList&&g.islandInventory())||
           weddingRoom(g.location))return g.inventorySlots();
        Game::Slots visible;
        if(mapRegion(g.location))return visible;
        auto bag=g.islandBag();
        for(int i=0;i<5;++i){
            if(bag[i].empty())continue;
            int id=weddingRoom(g.location)?(i?783:497):Game::islandIds[g.cabin.page][i];
            visible.push_back({id,bag[i],{157,153+9*i},320});
        }
        return visible;
    }
    static int target(const Game& g,int x,int y){
        const Point p{x,y};
        if(y>=144){
            if(g.onIsland()&&mapRegion(g.location))return 0;
            for(const auto& slot:slots(g))if(slot.contains(p))return original(g,slot.id);
            return 0;
        }
        if(g.onIsland())return 0; // Landing resuelve la orden en su controlador.
        if(g.location==L::Tent&&g.show.inventory()){
            int actor=g.show.brotherAt({x+g.screen.camera,y});
            if(actor)return actor;
        }
        if(g.location==L::Chapter||g.location==L::Ship||g.road.active())return 0;
        auto hit=g.hit(p);
        return hit?hit->id:0;
    }
    static void inventory(std::ostream& out,const Game& g){
        using namespace recorrido_vga;
        out<<",\"inventory\":[";
        Comma comma;
        auto add=[&](int id){if(id)out<<comma()<<id;};
        if(g.onIsland()){
            if(weddingRoom(g.location)){
                for(const auto& entry:g.inventorySlots())add(entry.id);
            }else for(const auto& entry:g.islandEntries())add(entry.id);
        }else if(g.aboard()){
            for(const auto& entry:g.packedCargo())add(entry.id);
        }else for(const auto& entry:g.townEntries())add(entry.id);
        out<<"],\"page\":"<<g.cabin.page<<",\"coins\":"<<g.purse.balance
           <<",\"list\":["<<g.townList<<','<<g.townScroll<<','<<g.cargoList<<','<<g.cargoScroll
           <<','<<g.islandList<<','<<g.islandScroll<<','<<g.estateState.showLoot<<','<<g.showMugs
           <<','<<g.showStan<<"],\"slots\":[";
        comma={};
        for(const auto& s:slots(g)){
            out<<comma()<<'['<<original(g,s.id)<<','<<s.origin.x<<','<<s.origin.y
               <<','<<s.end<<','<<s.height<<','<<json(s.name)<<']';
        }
        out<<']';
    }
    static void dialogue(std::ostream& out,const Game& g){
        using namespace recorrido_vga;
        out<<",\"dialogue\":[";
        Comma comma;
        auto line=[&](const char* source,std::u32string_view text,int left,int pose,int cue,int voice,int pages){
            out<<comma()<<"{\"source\":\""<<source<<"\",\"text\":"<<json(text)<<",\"remaining\":"<<left
               <<",\"pose\":"<<pose<<",\"cue\":"<<cue<<",\"voice\":"<<voice<<",\"pages\":"<<pages<<'}';
        };
        auto capture=[&](const char* name,const Dialogue& d){
            if(d.empty())return;
            const auto& p=d.current();
            line(name,p.text,p.duration,p.pose,p.cue,int(p.voice),d.remainingPages());
        };
        if(g.location==L::Lookout&&g.speaker&&!g.line.empty())
            line("lookout",g.line,g.remaining,0,0,g.speaker==&g.hero?0:1,1);
        if(g.location==L::Ship){
            if(g.showHideout&&!g.hideout.line.empty())line("hideout",g.hideout.line,g.hideout.remaining,0,g.hideout.turn,1,1);
            if(!g.showHideout&&!g.interlude.line.empty())line("interlude",g.interlude.line,g.interlude.remaining,0,g.interlude.turn,1,1);
        }
        capture("talk",g.talk.pages);capture("bar",g.barTalk.pages);
        capture("cook",g.cookTalk.pages);capture("street",g.pirates.pages);capture("rat",g.ratPages);
        capture("reservation",g.reservation.pages);capture("seller",g.vendor.pages);
        capture("circus",g.show.lines);capture("argument",g.show.argument);capture("echo",g.show.echo);
        capture("bridge",g.toll.pages);capture("gym",g.training.pages);capture("orders",g.training.orders);
        capture("road",g.road.pages);capture("carla",g.carla.pages);capture("duel",g.carla.battle.pages);
        capture("shop",g.shop.pages);capture("remarks",g.shop.remarks);capture("treasure",g.excavation.pages);
        capture("jail",g.prison.pages);capture("alley",g.encounter.text);
        capture("meeting",g.meeting.pages);capture("pier",g.plunge.pages);capture("fortune",g.voodoo.pages);
        capture("house",g.house.pages);capture("yard",g.yard.pages);capture("voyage",g.voyage.pages);
        capture("landing",g.landing.text);capture("wedding",g.landing.atlas.wedding.mutter);
        out<<']';
    }
    static std::vector<Choice> choices(const Game& g){
        auto rows=[&](auto texts){return layoutChoices(g.screen,texts);};
        const auto& a=g.landing.atlas;
        if(g.onIsland()){
            if(a.wedding.finale.menu())return rows(a.wedding.finale.options());
            if(a.wedding.phase!=departure::Wedding::Free)return a.wedding.choices(g.screen);
            if(a.home.active())return rows(a.home.options());
            if(a.visitor.talk.active)return rows(a.visitor.talk.options());
            if(a.tribe.choosing())return rows(a.tribe.options());
            return {};
        }
        if(g.road.active()||g.carla.battle.active()){
            // labels limita el desplazamiento del menú. Hacerlo en una copia.
            auto copy=g.road.active()?g.road:g.carla.battle;
            return copy.layout(g.training.record);
        }
        if(g.carla.active())return g.carla.layout(g.screen);
        return g.choices();
    }
    static std::string state(const Game& g,int tick){
        using namespace recorrido_vga;
        std::ostringstream out;
        const auto& h=g.hero;
        const auto& a=g.landing.atlas;
        const auto& rngMain=g.training.record.scriptRandom;
        out<<"{\"tick\":"<<tick<<",\"room\":"<<int(g.location)<<",\"previous_room\":"<<int(g.previousRoom)
           <<",\"entry\":"<<g.entryObject<<",\"portrait\":"<<g.portraitRoom()<<",\"camera\":"<<g.screen.camera
           <<",\"lights\":"<<int(g.screen.lights)<<",\"hero\":{\"x\":"<<h.pos.x<<",\"y\":"<<h.pos.y
           <<",\"facing\":"<<int(h.facing)<<",\"pose\":"<<h.pose<<",\"tick\":"<<h.tick<<",\"walk\":"<<h.path.size();
        if(!h.path.empty())out<<",\"goal\":["<<h.path.back().x<<','<<h.path.back().y<<']';
        out<<"}";
        if(g.location==L::Cliff&&a.navigatorTalk.portrait&&!a.navigatorTalk.examining){
            // SC 137, 0120–0140. El retrato sitúa al actor en (0,0) con
            // elevación 200. La sala proyecta ese punto al suelo de LF 86.
            // La posición de regreso en LF 70 se mantiene en hero.
            auto anchor=isla::nearest(departure::navigatorView::scene.map,Point{0,0}).point;
            out<<",\"portrait_anchor\":["<<anchor.x<<','<<anchor.y<<']';
        }
        out<<",\"cursor\":["<<g.actions.cursor.x<<','<<g.actions.cursor.y<<"],\"verb\":"<<verb(g.actions.selected)
           <<",\"object\":"<<item(g)<<",\"pending\":"<<(g.onIsland()?g.landing.pending:g.pending?g.pending->id:0)
           <<",\"pending_verb\":"<<verb(g.onIsland()?g.landing.order:g.pendingAction)
           <<",\"crew\":"<<(int(g.carla.recruited)+2*int(g.house.recruited)+4*int(g.prison.mugs.otisFree))
           <<",\"phase\":{\"chapter\":"<<g.chapterTicks<<",\"bar\":"<<int(g.barTalk.menu)
           <<",\"circus\":"<<int(g.show.phase)<<",\"shop\":"<<int(g.shop.menu)<<",\"bridge\":"<<int(g.toll.menu)
           <<",\"gym\":"<<int(g.training.menu)<<",\"road\":"<<int(g.road.phase)<<",\"carla\":"<<int(g.carla.phase)
           <<",\"fight\":"<<int(g.carla.battle.phase)<<",\"treasure\":"<<int(g.excavation.phase)
           <<",\"estate\":"<<int(g.estateState.phase)<<",\"plunge\":"<<int(g.plunge.phase)
           <<",\"meeting\":"<<int(g.meeting.phase)<<",\"yard\":"<<int(g.yard.phase)<<",\"house\":"<<int(g.house.phase)
           <<",\"voyage\":"<<int(g.voyage.active())<<",\"crossing\":"<<int(g.crossing.stage)
           <<",\"launch\":"<<g.supplies.launch<<",\"fuse\":"<<g.supplies.burning<<",\"landing\":"<<int(g.landing.stage)
           <<",\"tribe\":"<<int(a.tribe.phase)<<",\"home\":"<<int(a.home.phase)<<",\"caves\":"<<a.caves.progress
           <<",\"wedding\":"<<int(a.wedding.phase)<<",\"finale\":"<<int(a.wedding.finale.stage)<<'}';
        inventory(out,g);
        dialogue(out,g);
        out<<",\"choices\":[";
        Comma comma;
        for(const auto& option:choices(g)){
            out<<comma()<<"{\"index\":"<<option.index<<",\"y\":"<<option.y<<",\"row_height\":"<<option.rowHeight
               <<",\"rows\":[";
            Comma sep;
            for(const auto& text:option.rows)out<<sep()<<json(text);
            out<<"]}";
        }
        out<<"],\"rng\":{\"script\":";
        rng(out,rngMain);out<<",\"caves\":";rng(out,a.caves.random);
        std::ostringstream flags;
        g.flags.write(flags);
        out<<",\"town\":"<<g.town.seed<<",\"shop\":"<<g.shop.visitSeed<<",\"remarks\":"<<g.shop.remarkSeed
           <<",\"carla\":"<<g.carla.battle.seed<<",\"road\":"<<g.road.seed<<",\"flags\":\""<<flags.str()
           <<"\",\"finale\":"<<a.wedding.finale.seed<<"}}";
        return out.str();
    }
};
}
