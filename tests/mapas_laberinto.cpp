// Usar recursos.hpp generado por editor_laberinto.py --cxx.
#include "game/debug_menu.hpp"
#include <cstdio>
#include <string_view>
int main(int argc,char** argv){
    using lookout::departure::Catacombs;
    const std::string_view mode=argc>1?argv[1]:"";
    const bool guided=mode=="guide";
    const int count=int(lookout::departure::maze::pieces.size());
    if(count!=20||!Catacombs::validPiece(19,false)||!Catacombs::validPiece(20,true)
        ||Catacombs::validPiece(19,true)||Catacombs::validPiece(20,false)
        ||Catacombs::validPiece(0,true)||Catacombs::validPiece(count+1,false))return 2;
    for(bool legacy:{false,true})for(bool east:{false,true}){
        Catacombs selector;
        if(legacy)selector.legacySeed=7193;
        const int clone=east?20:19;
        int previous=0;
        bool seen=false;
        for(int i=0;i<256;++i){
            int current=selector.roll(1,east,previous);
            if(current==previous||!Catacombs::validPiece(current,east)||Catacombs::piece(current).group!=1)return 3;
            if(current==clone)seen=true;
            previous=current;
        }
        if(!seen)return 4;
    }
    // Las dos piezas nuevas deben sobrevivir al guardado con sus identificadores.
    using namespace lookout::debug;
    // LS 213. La pieza 11 contiene las manos (541). Solo desaparecen
    // al sustituir la mitad derecha, y la reacción acumulada se conserva.
    for(int entrance:{509,508,538}){
        auto visit=create(destinations[CrossingStart]);
        if(!visit)return 10;
        auto& m=visit->landing.atlas.caves;
        m.left=1;m.right=11;m.entry=entrance;m.rebuild();
        m.lastDetail=Catacombs::Hands;m.reactions=3;
        m.side=entrance==509?1:0;
        visit->hero.pos=isla::nearest(m.map,m.side?isla::Point{564,110}:isla::Point{43,114}).point;
        m.pan=2;
        m.advanceCamera(visit->hero);
        if(m.pan!=1||m.entry!=entrance||!m.detail(541)||m.lastDetail!=541||!saveGame(*visit).empty())return 11;
        m.advanceCamera(visit->hero);
        if(m.pan||m.entry||m.reactions!=3||m.lastDetail!=(m.side?541:0))return 12;
        if(bool(m.detail(541))!=bool(m.side)||bool(m.detail(530))==bool(m.side))return 13;
        if(m.side?m.right!=11||m.left==1:m.left!=1||m.right==11)return 14;
        const auto saved=saveGame(*visit);
        auto copy=lookout::loadGame(saved);
        if(!copy||saveGame(*copy)!=saved)return 15;
        // Las versiones anteriores podían guardar referencias de la mitad retirada.
        m.entry=entrance;m.lastDetail=541;
        copy=lookout::loadGame(saveGame(*visit));
        if(!copy||saveGame(*copy)!=saved)return 16;
        m.entry=905;
        if(lookout::loadGame(saveGame(*visit)))return 17;
    }
    auto game=create(destinations[MazeStart]);
    auto& caves=game->landing.atlas.caves;
    for(int i=0;i<512&&(caves.left!=19||caves.right!=20);++i)
        caves.enter(game->hero,game->location);
    if(caves.left!=19||caves.right!=20)return 7;
    auto restored=lookout::loadGame(saveGame(*game));
    if(!restored||restored->landing.atlas.caves.left!=19||restored->landing.atlas.caves.right!=20)return 8;
    std::swap(caves.left,caves.right);
    if(lookout::loadGame(saveGame(*game)))return 9;
    int pairs=0;
    for(int l=1;l<=count;++l)for(int r=1;r<=count;++r){
        if(!Catacombs::validPiece(l,false)||!Catacombs::validPiece(r,true))continue;
        if(Catacombs::piece(l).group!=Catacombs::piece(r).group)continue;
        ++pairs;
        Catacombs maze;
        maze.left=l;maze.right=r;maze.rebuild();
        if((l==1||l==19)&&(!maze.door(509)||maze.door(509)->origin.x!=137||maze.door(509)->approach.x!=159))return 1;
        if(r==20&&(!maze.door(508)||maze.door(508)->origin.x!=464||maze.door(508)->approach.x!=484))return 5;
        auto preview=[&](isla::Point start,isla::Point goal){
            auto actor=game->hero;
            actor.pos=isla::nearest(maze.map,start).point;
            actor.walk(maze.map,goal);
            while(!actor.path.empty()){
                actor.step(8,2);
                const auto& area=maze.map.areas.at(isla::nearest(maze.map,actor.pos).area);
                int scale=lookout::departure::maze::scene.actorScale(area,actor.pos.y);
                std::printf("paso %d %d %d %d %d %d\n",l,r,actor.pos.x,actor.pos.y,int(actor.facing),scale);
            }
        };
        preview({43,114},{120,120});
        preview({35,111},{611,113});
        preview({611,113},{35,111});
        for(int i=0;i<int(maze.map.areas.size());++i){
            std::printf("%d %d %d %d",l,r,i,int(maze.map.areas[i].flags));
            for(auto range:maze.map.routes[i])std::printf(" %d %d %d",range.first,range.last,range.next);
            std::puts("");
        }
        if(mode=="cross"||guided)for(bool legacy:{false,true})for(int n=0;n<4;++n){
            auto crossing=maze;
            if(legacy)crossing.legacySeed=7193;
            crossing.entry=0;
            crossing.equipped=guided;
            crossing.side=n%2;
            auto actor=game->hero;
            const isla::Point start=crossing.side?isla::Point{600,110}:isla::Point{43,114};
            actor.pos=isla::nearest(crossing.map,start).point;
            if(guided)crossing.guide(actor.pos);
            isla::Actions actions;
            isla::Verb order=isla::Verb::Walk;
            int pending=0;
            // click recibe coordenadas de pantalla y realiza la detección del paso.
            crossing.click({crossing.side?0:319,n<2?117:53},lookout::Location::Maze,actor,pending,order,actions);
            if(!Catacombs::crossing(pending))continue;
            struct Frame {
                int x,y,facing,scale,camera,tick,walking,left,right;
                unsigned first,second;
                int target,direction;
            };
            std::vector<Frame> frames;
            while(crossing.pan||!actor.path.empty()){
                if(crossing.pan)crossing.advanceCamera(actor);
                else {
                    actor.step(8,2);
                    crossing.checkEdge(actor,pending);
                }
                const auto& area=crossing.map.areas.at(isla::nearest(crossing.map,actor.pos).area);
                int scale=lookout::departure::maze::scene.actorScale(area,actor.pos.y);
                int camera=crossing.side?320-crossing.pan*16:crossing.pan*16;
                frames.push_back({actor.pos.x,actor.pos.y,int(actor.facing),scale,camera,actor.tick,
                                  int(!actor.path.empty()),crossing.left,crossing.right,
                                  crossing.legacySeed.value_or(crossing.random.first),crossing.random.second,
                                  crossing.target,guided?crossing.direction(actor.pos):0});
            }
            if(crossing.side==n%2)continue;
            for(const auto& f:frames){
                std::printf("cruce %s %d %d %d %d %d %d %d %d %d %d %d %d %u",legacy?"legacy":"script",l,r,n,
                            f.x,f.y,f.facing,f.scale,f.camera,f.tick,f.walking,f.left,f.right,f.first);
                if(!legacy)std::printf(" %u",f.second);
                if(guided)std::printf(" %d %d",f.target,f.direction);
                std::puts("");
            }
        }
    }
    return pairs==40?0:6;
}
