// LF 58. Ejercita la entrada, los clics sobre la sala y el dibujado de Coast.
#define ISLA_RECORRIDO_VGA
#include "game/partida.hpp"
#include <fstream>
#include <iostream>
#include <memory>
#include <sstream>

namespace lookout {
struct InspectorRecorridoVga {
    // Solo se siembra la llegada a la sala original. A partir de aquí se usa
    // el movimiento del juego, incluido el acceso al siguiente escenario.
    static void enter(Coast& g,int previous,int room,int door,int map,int bridge,int petal,int seen,int explored){
        g.freeWalk=true;
        g.location=Location(previous);
        g.vendor.owns=map;
        g.forest.ravineOpen=bridge;
        g.forest.petal=petal;
        g.forest.rootSeen=seen;
        g.forest.explored=explored;
        g.enterForest(room,door);
    }
    static void write(Coast& g,std::ostream& out,bool hide){
        // Aislar el plano estable. Los dos insectos se comprueban aparte.
        auto saved=g.fireflies;
        if(hide)for(auto& f:g.fireflies.insects)f.glow=woods::Glow::Hidden;
        g.draw();
        auto pixels=[&]{
            out.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*144*sizeof(Color));
        };
        pixels();
        g.fireflies=saved;
        if(!woods::contains(int(g.location)))return;
        auto& current=g.room();
        g.screen.background(current.background,0);
        for(const auto& layer:g.forest.get(int(g.location)).layers)g.screen.tile(layer.image,layer.pos,0);
        pixels();
    }
    static int area(const Coast& g){
        return woods::contains(int(g.location))?g.forestPath.area(g.hero,g.room()):-1;
    }
};
}

int main(int argc,char** argv){
    using namespace lookout;
    if(argc!=2)return 2;
    std::unique_ptr<Coast> current;
    char op;
    while(std::cin>>op){
        if(op=='i'){
            int previous,room,door,map,bridge,petal,seen,explored;
            if(!(std::cin>>previous>>room>>door>>map>>bridge>>petal>>seen>>explored))return 2;
            current=std::make_unique<Coast>();
            InspectorRecorridoVga::enter(*current,previous,room,door,map,bridge,petal,seen,explored);
        }else if(op=='c'||op=='s'){
            char key;
            int x,y;
            if(!current||!(std::cin>>key>>x>>y))return 2;
            if(key!='-'&&key!='r')current->key(key);
            current->click({x,y},key=='r');
        }else if(op=='f'){
            if(!current)return 2;
            for(auto& f:current->fireflies.insects){
                int glow;
                if(!(std::cin>>f.pos.x>>f.pos.y>>glow)||glow<0||glow>4)return 2;
                f.glow=woods::Glow(glow);
            }
            for(auto& f:current->fireflies.insects){
                if(!(std::cin>>f.leg.from.x))return 2;
                f.elapsed=f.leg.from.x<0?0:1;
                f.initial=false;
                f.ticks=(f.glow==woods::Glow::Hidden)?6:1;
            }
            for(auto& f:current->fireflies.insects){
                int previousFacing;
                if(!(std::cin>>previousFacing)||previousFacing<0||previousFacing>3)return 2;
                f.leg.velocity={previousFacing==Left?-1:1,0};
            }
        }else if(op=='t'){
            int steps;
            if(!current||!(std::cin>>steps))return 2;
            for(int i=0;i<steps;++i)current->step();
        }else if(op=='k'){
            char key;
            if(!current||!(std::cin>>key))return 2;
            if(key=='!')current->skip();else current->key(key);
        }else return 2;
        auto& g=*current;
        int n=0;
        if(op=='i'||op=='c'||op=='s')for(;n<800;++n){
            g.step();
            if(op=='s'&&g.signTicks)break;
            if(n>=8&&!g.pending&&g.hero.path.empty()&&!g.signTicks)break;
        }
        std::ofstream out(argv[1],std::ios::binary);
        InspectorRecorridoVga::write(g,out,op!='f');
        out.close();
        if(!out)return 3;
        constexpr int codes[]={1,2,6,7,10,11,13,3,8,9,4,5};
        std::cout<<int(g.location)<<' '<<g.hero.pos.x<<' '<<g.hero.pos.y<<' '<<g.hero.facing<<' '
                 <<InspectorRecorridoVga::area(g)<<' '<<g.forest.petal<<' '<<g.forest.ravineOpen<<' '
                 <<g.forest.rootSeen<<' '<<g.entryObject<<' '<<g.forest.explored<<' '<<codes[int(g.actions.selected)]<<' '<<n;
        if(!g.talk.pages.empty())for(auto c:g.talk.pages.current().text)std::cout<<' '<<int(c);
        std::cout<<std::endl;
    }
}
