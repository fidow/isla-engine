// Sonda para auditoria_litoral.py. Reconstruye una entrada de vídeo sin panel ni cursor.
#include "game/cinematics/playa.hpp"
#include "engine/graphics/video_vga.hpp"
#include <iostream>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif

using namespace lookout;
using namespace lookout::departure;

struct Pose {
    int x,y,face,suit,action,scale,phase;
    void read(){std::cin>>x>>y>>face>>suit>>action>>scale>>phase;}
    void place(Actor& a)const{
        a.pos={x,y};a.facing=Direction(face);a.tick=phase*5;
        a.pose=action==1?0:action;
        if(action==2)a.path.push_back(a.pos);
    }
};
static void render(int id){
    auto where=Location(id);
    int left,dock,flags,sector,px,py,caption;
    std::cin>>left>>dock>>flags>>sector>>px>>py>>caption;
    Pose cast[4];
    for(auto& actor:cast)actor.read();
    Landing land;
    auto& atlas=land.atlas;
    atlas.dock=Location(dock);
    atlas.water.flowing=flags&1;
    land.banana=flags&2;
    if(flags&4)land.bunch=Landing::Bunch::OnSand;
    if(flags&8)atlas.notes|=Atlas::paper(where);
    atlas.sector=sector;
    land.gap.rowing=cast[0].suit==4;
    Actor hero{guybrush,{},Front,{}};
    cast[0].place(hero);
    if(cast[1].suit){
        atlas.monkeyRoom=where;
        cast[1].place(land.visit.tiny);
    }else atlas.monkeyRoom=Location::Beach;
    if(caption){atlas.labelRoom=where;atlas.labelTick=caption;}
    for(int j=0;j<2;++j){
        const auto& src=cast[2+j];
        if(!src.suit)continue;
        if(mapRegion(where)){
            atlas.flightRoom=where;
            auto& bird=atlas.vultures.birds[j];
            bird.pos={src.x,src.y};bird.pose=src.action;
            bird.visible=true;bird.scale=src.scale;
            bird.age=src.phase;bird.costume=src.suit;
        }else{
            atlas.sky.previous=where;
            auto& bird=atlas.sky.birds[j];
            src.place(bird);
            if(src.action==27)bird.path.push_back(bird.pos);
        }
    }
    Actions actions;
    actions.cursor={px,py};
    Screen s{palette,foreground,font,prologue::smallFont,prologue::smallHeight};
    s.camera=left;
    land.draw(s,hero,actions,where);
    for(auto& pixel:s.pixels)pixel=isla::displayVga(pixel);
    std::cout.write(reinterpret_cast<const char*>(s.pixels.data()),sizeof(s.pixels));
}
static void walk(){
    int id,sector,x,y,face,tx,ty,steps;
    while(std::cin>>id>>sector>>x>>y>>face>>tx>>ty>>steps){
        auto where=Location(id);
        Landing land;
        Actions actions;
        Actor hero{guybrush,{x,y},Direction(face),{}};
        land.atlas.sector=sector;
        land.gap.equipped=true;land.gap.rowing=sector>=Atlas::Sea;
        land.atlas.wake.region=where;
        land.click({tx,ty},false,hero,actions,0,where);
        std::cout<<land.pending;
        for(int i=1;i<=steps;++i){
            for(int j=0;j<3;++j)land.step(hero,where);
            std::cout<<' '<<int(where)<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<int(hero.facing)
                     <<' '<<land.pending<<' '<<int(!hero.path.empty())<<' '<<land.atlas.sector;
            if(int(where)!=id)break;
            if(!land.atlas.entryWalk&&hero.path.empty()&&!land.pending)break;
        }
        std::cout<<'\n';
    }
}

static void wake(){
    int id,sector,x,y,face,tx,ty,n,elapsed,flags,omit;
    while(std::cin>>id>>sector>>x>>y>>face>>tx>>ty>>n>>elapsed>>flags>>omit){
        auto room=Location(id);
        Landing land;
        Actions actions;
        Actor hero{guybrush,{x,y},Direction(face),{}};
        land.atlas.sector=sector;
        land.gap.equipped=land.gap.rowing=true;
        land.atlas.wake.region=room;
        land.atlas.wake.elapsed=elapsed;
        land.atlas.water.flowing=flags&1;
        land.atlas.monkeyRoom=Location::Beach;
        actions.cursor={312,190};
        land.click({tx,ty},false,hero,actions,0,room);
        for(int i=0;i<n;++i){
            for(int step=0;step<3;++step)land.step(hero,room);
            int32_t head[20]={int(room),hero.pos.x,hero.pos.y,int(hero.facing)};
            int k=4;
            for(const auto& mark:land.atlas.wake.marks){
                head[k++]=mark.pos.x;head[k++]=mark.pos.y;
                head[k++]=int(mark.facing);head[k++]=mark.age;
            }
            std::cout.write(reinterpret_cast<const char*>(head),sizeof(head));
            Screen s{palette,foreground,font,prologue::smallFont,prologue::smallHeight};
            // Solo la segunda lectura omite al actor 10, para aislar su máscara.
            auto& target=land.atlas.wake.marks[2];
            int previous=target.age;
            if(omit)target.age=-1;
            land.draw(s,hero,actions,room);
            target.age=previous;
            for(auto& pixel:s.pixels)pixel=isla::displayVga(pixel);
            std::cout.write(reinterpret_cast<const char*>(s.pixels.data()),sizeof(s.pixels));
        }
    }
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--marcha"){walk();return 0;}
#ifdef _WIN32
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    std::ios::sync_with_stdio(false);
    if(argc==2&&std::string_view(argv[1])=="--estela"){wake();return 0;}
    int id;
    while(std::cin>>id)render(id);
    return std::cin.eof()?0:1;
}
