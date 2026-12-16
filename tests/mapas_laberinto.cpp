// Usar recursos.hpp generado por editor_laberinto.py --cxx.
#include "game/debug_menu.hpp"
#include <cstdio>
int main(){
    using lookout::departure::Catacombs;
    for(int l=1;l<=10;++l)for(int r=11;r<=18;++r){
        if(Catacombs::piece(l).group!=Catacombs::piece(r).group)continue;
        Catacombs maze;
        maze.left=l;maze.right=r;maze.rebuild();
        if(l==1&&(!maze.door(509)||maze.door(509)->origin.x!=137||maze.door(509)->approach.x!=159))return 1;
        for(int i=0;i<int(maze.map.areas.size());++i){
            std::printf("%d %d %d %d",l,r,i,int(maze.map.areas[i].flags));
            for(auto range:maze.map.routes[i])std::printf(" %d %d %d",range.first,range.last,range.next);
            std::puts("");
        }
    }
}
