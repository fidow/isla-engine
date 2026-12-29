// LF 57, 64, 43 y 60. Entradas y controles de una partida con inventario.
#define ISLA_RECORRIDO_VGA
#include "game/partida.hpp"
#include <fstream>
#include <iostream>
#include <memory>

namespace lookout {
struct InspectorRecorridoVga {
    static bool enter(Coast& g,int room){
        g.freeWalk=true;
        g.location=Location::Island;
        g.vendor.owns=true;
        g.barTalk.memory.trials[0]=tavern::Progress::Explained;
        g.forest.ravineOpen=true;
        g.shop.spade.held=g.shop.spade.paid=true;
        g.shop.blade.held=g.shop.blade.paid=true;
        g.food.place[Kitchen::Meat]=Kitchen::Bag;
        g.food.place[Kitchen::Fish]=room==57?Kitchen::Bag:Kitchen::Consumed;
        g.food.place[Kitchen::Pan]=Kitchen::Consumed;
        g.toll.paid=room!=57;
        g.purse.balance=room==64?173:203;
        if(room==64){
            g.forest.petal=true;
            g.forest.explored=true;
            g.enterForest(201,668);
            for(int i=0;i<36;++i)g.step();
            g.click({152,40});
        }else if(room==57)g.enterBridge(false);
        else if(room==43)g.visit(island::House);
        else return false;
        return true;
    }
    static bool item(Coast& g,int id){
        for(const auto& s:g.inventorySlots())if(g.originalItem(s.id)==id){
            g.click({s.origin.x+5,s.origin.y+4});
            return true;
        }
        return false;
    }
    static int selected(Coast& g){return g.originalItem(g.selectedItem());}
};
}
int main(int argc,char** argv){
    using namespace lookout;
    if(argc!=2)return 2;
    std::unique_ptr<Coast> current;
    char op;
    while(std::cin>>op){
        if(op=='i'){
            int room;
            current=std::make_unique<Coast>();
            if(!(std::cin>>room)||!InspectorRecorridoVga::enter(*current,room))return 2;
        }
        if(!current)return 2;
        auto& g=*current;
        if(op=='c'||op=='r'||op=='w'){
            int x,y;
            if(!(std::cin>>x>>y))return 2;
            if(op=='w')x-=g.screen.camera;
            g.click({x,y},op=='r');
        }else if(op=='k'){
            char key;
            if(!(std::cin>>key))return 2;
            if(key=='!')g.skip();else g.key(key);
        }else if(op=='b'){
            int id;
            if(!(std::cin>>id)||!InspectorRecorridoVga::item(g,id))return 4;
        }else if(op=='p'){
            int pose;
            if(!(std::cin>>pose))return 2;
            for(int i=0;i<650&&g.toll.guard.pose!=pose;++i)g.step();
            if(g.toll.guard.pose!=pose)return 5;
        }else if(op!='i'&&op!='t')return 2;
        int n;
        if(!(std::cin>>n)||n<-1)return 2;
        if(n<0){
            for(int i=0;i<650;++i){
                g.step();
                if(g.location==Location::Island)continue;
                if(g.pending||!g.hero.path.empty()||i<2)continue;
                if(!g.talk.pages.empty()||!g.toll.pages.empty()||!g.training.pages.empty())break;
                if(i>250)break;
            }
            if(g.location==Location::Treasure)for(int i=0;i<18;++i)g.step();
        }else for(int i=0;i<n;++i)g.step();
        g.draw();
        std::ofstream out(argv[1],std::ios::binary);
        out.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*144*sizeof(Color));
        out.close();
        if(!out)return 3;
        std::cout<<int(g.location)<<' '<<g.hero.pos.x<<' '<<g.hero.pos.y<<' '<<int(g.hero.facing)<<' '
                 <<g.screen.camera<<' '<<int(g.toll.paid)<<' '<<g.excavation.complete<<' '<<g.purse.balance
                 <<' '<<g.toll.guard.pose<<' '<<int(g.toll.menu)<<' '<<g.toll.shout<<' '
                 <<int(g.training.menu)<<' '<<g.training.coach.pose<<' '<<int(g.excavation.phase)<<' '
                 <<int(g.excavation.elapsed)<<' '<<InspectorRecorridoVga::selected(g)<<' '<<int(g.actions.selected);
        auto& pages=g.training.active()?g.training.pages:g.toll.active()?g.toll.pages:g.talk.pages;
        if(!pages.empty())for(auto c:pages.current().text)std::cout<<' '<<int(c);
        std::cout<<std::endl;
    }
}
