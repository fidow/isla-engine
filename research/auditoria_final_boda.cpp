// Salas 83, 35 y 78. Los cuadros se escriben solo en la carpeta privada.
#include "game/debug_menu.hpp"
#include <fstream>
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

static void output(std::ostream& out,const Screen& s){
    out.write(reinterpret_cast<const char*>(s.pixels.data()),sizeof(s.pixels));
}

static int churchTrace(const char* path,int coins){
    std::ofstream out(path,std::ios::binary);
    auto game=std::make_unique<Coast>();
    auto& w=game->landing.atlas.wedding;
    auto& h=game->hero;
    h.pos=church::approach819;h.facing=Right;
    game->purse.balance=coins;
    h.walk(church::scene.map,{145,142});
    auto& d=game->landing.text;
    auto& place=game->location;
    place=Location::Church;
    w.start(Wedding::ChurchEntry);
    int count,flames;
    isla::ScriptRandom seed,rand;
    if(!(std::cin>>count>>flames>>seed.first>>seed.second))return 2;
    for(int cycle=0;cycle<count;++cycle){
        if(!w.freezesScripts(h,place))rand(233);
        for(int j=0;j<3;++j){d.step();w.step(h,place,d,rand);}
        // Tras la carga se observa un único par de registros de arranque.
        if(!cycle){w.lights.flames=flames;rand=seed;}
        game->screen.pixels.fill(0xff000000);
        game->draw();
        output(out,game->screen);
        int page=-1;
        if(!d.empty()&&!d.current().text.empty()){
            for(auto& text:lines.at("church004A")){
                ++page;
                if(text==d.current().text)break;
            }
        }
        std::cout<<cycle<<' '<<h.pos.x<<' '<<h.pos.y<<' '<<int(h.facing)<<' '<<page
                 <<' '<<w.guestExit.pos.x<<' '<<w.guestExit.age<<' '<<w.lights.flames
                 <<' '<<rand.first<<' '<<rand.second<<'\n';
    }
    return out?0:3;
}

static int arrivals(const char* path){
    std::ofstream out(path,std::ios::binary);
    int lf,x,y,face,coins,windows;
    while(std::cin>>lf>>x>>y>>face>>coins>>windows){
        auto game=std::make_unique<Coast>();
        auto& w=game->landing.atlas.wedding;
        game->hero.pos={x,y};game->hero.facing=Direction(face);
        game->purse.balance=coins;
        if(lf==83){
            game->location=Location::ReturnDock;
            w.start(Wedding::PierTalk);
        }else if(lf==35){
            game->location=Location::ReturnStreet;
            game->screen.camera=160;
            w.pierClear=true;
            for(int i=0;i<10;++i)game->town.lights[i]=(windows&(1<<i))!=0;
        }else return 2;
        game->screen.pixels.fill(0xff000000);
        game->draw();
        output(out,game->screen);
    }
    return out?0:3;
}

static int streetTrace(){
    int first,x,y,face,mx,my;
    while(std::cin>>first>>x>>y>>face>>mx>>my){
        auto game=debug::create(debug::destinations[debug::WeddingStreet]);
        if(!game)return 3;
        auto& w=game->landing.atlas.wedding;
        auto& hero=game->hero;
        hero.pos={x,y};hero.facing=Direction(face);
        w.streetClear=first==0;
        game->screen.camera=160;
        game->followCamera.tracking=first!=0;
        game->click({mx-160,my});
        for(int i=1;i<=95&&game->location==Location::ReturnStreet;++i){
            for(int j=0;j<3;++j)game->step();
            std::cout<<i<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<int(hero.facing)
                     <<' '<<game->screen.camera<<' '<<game->followCamera.tracking
                     <<' '<<int(w.phase)<<' '<<w.pending<<' '<<int(game->location)<<'\n';
            if(w.phase==Wedding::Invitation)break;
        }
    }
    return 0;
}

int main(int argc,char** argv){
    if(argc==2&&std::string(argv[1])=="--calle")return streetTrace();
    if(argc==4&&std::string(argv[1])=="--iglesia")return churchTrace(argv[2],std::stoi(argv[3]));
    if(argc==3&&std::string(argv[1])=="--llegadas")return arrivals(argv[2]);
    for(int answer=1;answer<=4;++answer){
        Wedding w;
        Actor h{guybrush,{128,121},Right};
        Dialogue d;
        auto place=Location::ReturnDock;
        w.start(Wedding::PierTalk);
        w.choose(answer-1,d);
        // La primera frase se imprime al escoger la respuesta.
        for(int tick=0;tick<=540;++tick){
            if(tick){d.step();w.step(h,place,d);}
            if(tick%3)continue;
            int pose=w.phase==w.PierExit&&w.tick?w.pierHero(h).pose:0;
            int pirate=w.pierClear||w.tick>=w.gone?-1:w.ghostX();
            int stain=w.pierClear||w.tick>=w.stain;
            std::cout<<100+answer<<' '<<1+tick/3<<' '<<h.pos.x<<' '<<int(h.facing)<<' '<<pirate
                     <<' '<<pose<<' '<<stain<<'\n';
            if(w.pierClear)break;
        }
    }
    for(int x:{3,315}){
        Wedding w;
        Actor h{guybrush,{80,121},Left};
        Dialogue d;
        Actions a;
        auto place=Location::ReturnDock;
        w.click({x,92},0,false,h,a,place,0,d);
        for(int tick=1;tick<=540;++tick){
            d.step();w.step(h,place,d);
            if(tick%3)continue;
            int phrase=0;
            if(!d.empty()&&!d.current().text.empty()){
                for(auto key:{"left000D","pier003A","pier004E","pier006C"}){
                    ++phrase;
                    if(d.current().text==lines.at(key).front())break;
                }
            }
            int pirate=w.phase==w.Stop||w.phase==w.PierTalk?w.ghostX():-1;
            std::cout<<x<<' '<<tick/3<<' '<<h.pos.x<<' '<<int(h.facing)<<' '<<pirate
                     <<' '<<phrase<<' '<<(w.phase==w.PierTalk&&d.empty())<<'\n';
            if(w.phase==w.PierTalk&&d.empty())break;
        }
    }
}
