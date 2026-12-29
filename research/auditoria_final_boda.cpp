// Salas 83, 35 y 78. Los cuadros RGBA se guardan solo en la carpeta privada.
#include "game/debug_menu.hpp"
#include <fstream>
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(int argc,char** argv){
    auto game=std::make_unique<Coast>();
    auto& screen=game->screen;
    Actions a;
    if(argc==4&&std::string(argv[1])=="--iglesia"){
        std::ofstream out(argv[2],std::ios::binary);
        auto& w=game->landing.atlas.wedding;
        auto& h=game->hero;
        h.pos=church::approach819;
        h.facing=Right;
        game->purse.balance=std::stoi(argv[3]);
        h.walk(church::scene.map,{145,142});
        auto& d=game->landing.text;
        auto& place=game->location;
        place=Location::Church;
        w.start(Wedding::ChurchEntry);
        int flames;
        for(int cycle=0;std::cin>>flames;++cycle){
            for(int j=0;j<3;++j){d.step();w.step(h,place,d);}
            w.lights.flames=flames;
            screen.pixels.fill(0xff000000);
            game->draw();
            out.write(reinterpret_cast<const char*>(screen.pixels.data()),sizeof(screen.pixels));
            int page=-1;
            if(!d.empty()){
                for(auto& text:lines.at("church004A")){
                    ++page;
                    if(text==d.current().text)break;
                }
            }
            std::cout<<cycle<<' '<<h.pos.x<<' '<<h.pos.y<<' '<<int(h.facing)<<' '<<page
                     <<' '<<w.guestExit.pos.x<<' '<<w.guestExit.age<<'\n';
        }
        return out?0:3;
    }
    if(argc==2){
        std::ofstream out(argv[1],std::ios::binary);
        int room,x,y,face,flames,age,clock;
        while(std::cin>>room>>x>>y>>face>>flames>>age>>clock){
            Wedding w;
            Actor h{guybrush,{x,y},Direction(face)};
            Dialogue d;
            auto place=Location::ReturnDock;
            if(room==83)w.start(Wedding::PierTalk);
            else if(room==35)place=Location::ReturnStreet;
            else if(room==135){place=Location::ReturnStreet;w.start(Wedding::Invitation);}
            else if(room==78){
                place=Location::Church;w.start(Wedding::Ceremony);
                w.lights.flames=flames;
                w.churchAge=clock+1;
                for(int i=0;i<=age;++i)w.guestExit.step(true);
            }else return 2;
            screen.pixels.fill(0xff000000);
            w.draw(screen,h,place,d,a,clock);
            out.write(reinterpret_cast<const char*>(screen.pixels.data()),sizeof(screen.pixels));
        }
        return out?0:3;
    }
    for(int answer=1;answer<=4;++answer){
        Wedding w;
        Actor h{guybrush,{128,121},Right};
        Dialogue d;
        auto place=Location::ReturnDock;
        w.start(Wedding::PierTalk);
        w.choose(answer-1,d);
        for(int tick=1;tick<=540;++tick){
            d.step();w.step(h,place,d);
            if(tick%3)continue;
            int pose=w.phase==w.PierExit&&w.tick?w.pierHero(h).pose:0;
            int pirate=w.pierClear||w.tick>=w.gone?-1:w.ghostX();
            int stain=w.pierClear||w.tick>=w.stain;
            std::cout<<100+answer<<' '<<tick/3<<' '<<h.pos.x<<' '<<int(h.facing)<<' '<<pirate
                     <<' '<<pose<<' '<<stain<<'\n';
            if(w.pierClear)break;
        }
    }
    for(int x:{3,315}){
        Wedding w;
        Actor h{guybrush,{80,121},Left};
        Dialogue d;
        auto place=Location::ReturnDock;
        w.click({x,92},0,false,h,a,place,0,d);
        for(int tick=1;tick<=540;++tick){
            d.step();w.step(h,place,d);
            if(tick%3)continue;
            int phrase=0;
            if(!d.empty()){
                for(auto key:{"left000D","pier003A","pier004E","pier006C"}){
                    ++phrase;
                    if(d.current().text==lines.at(key).front())break;
                }
                if(d.current().text.empty())phrase=0;
            }
            int pirate=w.phase==w.Stop||w.phase==w.PierTalk?w.ghostX():-1;
            std::cout<<x<<' '<<tick/3<<' '<<h.pos.x<<' '<<int(h.facing)<<' '<<pirate
                     <<' '<<phrase<<' '<<(w.phase==w.PierTalk&&d.empty())<<'\n';
            if(w.phase==w.PierTalk&&d.empty())break;
        }
    }
}
