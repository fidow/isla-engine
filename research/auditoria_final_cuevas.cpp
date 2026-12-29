// LF 39, 48 y 65. La imagen de cada ciclo se guarda solo en la carpeta privada.
#include "game/debug_menu.hpp"
#include <fstream>
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

// Las posiciones de entrada son las de Guybrush en cada ciclo completo.
// El encuadre y los cambios de paleta se calculan aquí desde el estado inicial.
static int hallTrace(){
    isla::FollowCamera follow;
    CaveLighting lights;
    int first,x,left,active,slow,fast,cursor,camera=0;
    while(std::cin>>first>>x>>left>>active>>slow>>fast>>cursor){
        if(first){
            follow={};follow.tracking=active!=0;camera=left;
            lights={};lights.previous=Location::HellHall;
            lights.phase=isla::FollowCamera::period-1;
            lights.slow=slow;lights.fast=fast;lights.cursor=cursor;
        }else for(int i=0;i<isla::FollowCamera::period;++i){
            lights.step(Location::HellHall,camera+160);
            follow.step(camera,x,hall::scene.background.width);
        }
        std::cout<<camera<<' '<<int(follow.tracking)<<' '<<lights.slow<<' '
                 <<lights.fast<<' '<<lights.cursor<<'\n';
    }
    return 0;
}

static int bearings(){
    Catacombs c;
    int x,y,west,east,camera,target;
    while(std::cin>>west>>east>>camera>>x>>y>>target){
        if(west!=c.left||east!=c.right){
            c.left=west;c.right=east;c.rebuild();
        }
        c.side=camera?1:0;c.target=target;
        auto at=isla::Point{x,y};
        int next=c.nextStep(at);
        auto o=c.door(next);
        auto p=o?c.destination(*o):isla::Point{};
        std::cout<<c.direction(at)<<' '<<next<<' '<<int(o&&c.reachable(at,*o))
                 <<' '<<p.x<<' '<<p.y<<'\n';
    }
    return 0;
}

static int moves(){
    int west,east,x,y,face,mx,my;
    while(std::cin>>west>>east>>x>>y>>face>>mx>>my){
        Catacombs c;
        c.left=west;c.right=east;c.side=mx==1;c.equipped=true;c.rebuild();
        Actor h{guybrush,{x,y},Direction(face)};
        // Al desandar el cruce, Local[0] conserva la abscisa ya proyectada.
        if(c.beyondEdge(h.pos))c.returnEdge=x;
        Actions a;
        Verb v=Verb::Walk;int pending=0;
        c.click({mx,my},Location::Maze,h,pending,v,a);
        for(int i=1;i<=180;++i){
            for(int j=0;j<3;++j){
                bool moving=!h.path.empty();
                if(c.pan)c.advanceCamera(h);
                else c.stepMaze(h,pending);
                c.animateHead(Location::Maze,h,moving);
            }
            std::cout<<i<<' '<<h.pos.x<<' '<<h.pos.y<<' '<<h.facing<<' '<<c.cameraLeft()
                     <<' '<<h.walkFrame<<' '<<c.guideTime(17,h).stride<<' '<<c.pan<<' '<<pending<<'\n';
            if((!pending&&!c.pan&&!c.walking(h))||(c.pan>0&&c.pan<=3))break;
        }
    }
    return 0;
}

static int mushrooms(){
    auto game=debug::create(debug::destinations[debug::HallStart]);
    if(!game)return 7;
    auto& h=game->hero;
    auto& gate=game->landing.atlas.gate;
    gate.mushrooms=false;
    game->location=Location::HellHall;
    h.pos={67,97};h.facing=Front;
    game->screen.camera=0;
    game->followCamera={};game->followCamera.tracking=true;
    game->followCamera.wait=isla::FollowCamera::period-1;
    game->click({310,118});
    for(int i=0;i<145;++i){
        for(int j=0;j<3;++j)game->step();
        std::cout<<i<<' '<<h.pos.x<<' '<<h.pos.y<<' '<<h.facing<<' '<<game->screen.camera
                 <<' '<<game->followCamera.tracking<<' '<<int(gate.phase)<<' '<<gate.frame
                 <<' '<<!game->landing.text.empty()<<' '<<gate.mushrooms<<'\n';
        if(gate.mushrooms)break;
    }
    return 0;
}

int main(int argc,char** argv){
    if(argc==2&&std::string(argv[1])=="--movimientos")return moves();
    if(argc==2&&std::string(argv[1])=="--setas")return mushrooms();
    if(argc==2&&std::string(argv[1])=="--puertas")return bearings();
    if(argc==2&&std::string(argv[1])=="--pasillo")return hallTrace();
    if(argc!=2)return 2;
    std::ofstream out(argv[1],std::ios::binary);
    auto game=debug::create(debug::destinations[debug::LookoutStart]);
    auto& screen=game->screen;
    Actions a;
    Dialogue d;
    int lf,cursor,west,east,camera,x,y,face,pose,age,stride,slow,fast,strip,expression;
    Catacombs c;
    while(std::cin>>lf>>cursor>>west>>east>>camera>>x>>y>>face>>pose>>age>>stride>>slow>>fast>>strip>>expression){
        if(lf==39&&(west!=c.left||east!=c.right)){
            c.left=west;c.right=east;c.rebuild();
        }
        Actor hero{guybrush,{x,y},Direction(face)};
        c.side=camera?1:0;
        c.pan=strip?1:(camera>0&&camera<320)?1+3*((320-camera)/8):0;
        c.equipped=pose!=0;
        c.spoke=expression==5;
        c.turn.action=c.headPose=pose;
        c.headFacing=hero.facing;
        c.headTick=age*3;
        c.strideTick=stride*3;
        if(stride>=0){
            hero.path={{0,0}};
            hero.walkFrame=stride;
            hero.tick=5*stride;
        }
        CaveLighting lights;
        lights.previous=Location(lf);lights.slow=slow;lights.fast=fast;lights.cursor=cursor;
        screen.pixels.fill(0xff000000);
        if(lf==39)c.draw(screen,Location::Maze,hero,a,d,0,false,lights);
        else if(lf==48){
            game->location=Location::Shore;
            game->pole.far=true;
            game->hero.pos=hero.pos;game->hero.facing=hero.facing;
            game->cablePalette.colorTime=cursor?0:3;
            screen.camera=0;
            game->draw();
        }else if(lf==65){
            screen.camera=camera;
            PlazaGate gate;
            VillageVisit visit;
            gate.draw(screen,Location::HellHall,hero,a,d,visit,false,lights,pose!=0,
                      false,c.guideTime(pose,hero));
        }else return 5;
        if(screen.camera!=camera)return 3;
        out.write(reinterpret_cast<const char*>(screen.pixels.data()),144*320*sizeof(isla::Color));
    }
    return out?0:4;
}
