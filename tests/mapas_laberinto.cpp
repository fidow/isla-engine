// Usar recursos.hpp generado por editor_laberinto.py --cxx.
#include "game/debug_menu.hpp"
#include <cstdio>
int main(){
    using lookout::departure::Catacombs;
    const int count=int(lookout::departure::maze::pieces.size());
    if(count!=20||!Catacombs::validPiece(19,false)||!Catacombs::validPiece(20,true)
        ||Catacombs::validPiece(19,true)||Catacombs::validPiece(20,false)
        ||Catacombs::validPiece(0,true)||Catacombs::validPiece(count+1,false))return 2;
    for(bool east:{false,true}){
        Catacombs selector;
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
    }
    return pairs==40?0:6;
}
