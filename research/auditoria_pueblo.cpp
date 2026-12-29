// Ejecutable local para cotejar la inmersión y las luces de la iglesia.
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;
// Las esperas de LS 207 y LS 209 son múltiplos de 60 unidades. La sonda
// permite sustituir las seis unidades nominales por las de VAR 11 sin
// tocar las elecciones de ruta ni el generador del juego.
struct Retardo {
    int saldo=-1;
    void ajustar(int& espera,int pasos,int unidades){
        if(!espera){saldo=-1;return;}
        if(saldo<0)saldo=6*(espera/pasos-1);
        saldo-=std::min(unidades,15);
        espera=pasos*(saldo<0?1:2+saldo/6);
    }
};

int main(int argc,char** argv){
    auto scene=std::make_unique<Coast>();
    auto& world=*scene;
    world.freeWalk=true;
    world.hero.path.clear();
    auto& random=world.training.record.scriptRandom;
    if(argc==5&&std::string_view(argv[1])=="--iglesia"){
        world.location=Location::EarlyChurch;
        world.hero.pos={145,142};
        auto& lights=world.landing.atlas.wedding.lights;
        lights.flames=std::stoul(argv[4]);
        lights.wait=isla::ScriptClock::cycles(1)-1;
        random={std::uint32_t(std::stoul(argv[2])),std::uint32_t(std::stoul(argv[3]))};
        auto inverted=lights;
        auto other=random;
        for(int i=1;i<=240;++i){
            for(int t=0;t<isla::ScriptClock::cycles(1);++t){
                world.step();
                inverted.step(other);
            }
            // Control negativo. Se invierte el orden de SC 156 y LS 200.
            other(233);
            std::cout<<random.first<<" "<<random.second<<" "<<lights.flames<<" "<<inverted.flames<<"\n";
        }
        return 0;
    }
    using Dive=pier::Fall;
    world.location=Location::Foyer;
    auto& dive=world.plunge;
    dive.phase=Dive::Tied;
    dive.player.pos={150,128};
    dive.player.facing=Front;
    dive.armed=true;
    Actions actions;
    auto& memory=world.barTalk.memory;
    bool pulsos=argc==4&&std::string_view(argv[3])=="--pulsos";
    bool original=argc==3||pulsos;
    Retardo banco,visita,pausa;
    int mensaje=0;
    if(original){
        random.first=std::stoul(argv[1]);
        random.second=std::stoul(argv[2]);
    }
    dive.fauna.start(random);
    if(original){
        dive.enterCloseup();
        dive.leaveCloseup(random);
    }
    for(int t=0;t<=6005;++t){
        auto& water=dive.fauna;
        auto& pair=dive.passers;
        const auto& state=random;
        std::cout<<t<<" "<<state.first<<" "<<state.second;
        for(auto& f:water.fish)std::cout<<" "<<f.pos.x<<" "<<f.pos.y<<" "<<int(f.facing)<<" "<<f.pose;
        std::cout<<" "<<water.shoal.x<<" "<<water.shoal.y<<" "<<(water.speed>0);
        for(auto* w:{&pair.a,&pair.b}){
            std::cout<<" "<<w->actor.pos.x<<" "<<w->actor.pos.y<<" "<<int(w->actor.facing)
                     <<" "<<w->variant<<" "<<w->shirt<<" "<<w->trousers<<" "<<w->hair;
        }
        std::cout<<" "<<(pair.words.empty()?-1:pair.line)<<" "<<dive.player.pos.x<<" "<<dive.player.pos.y
                 <<" "<<(dive.phase==Dive::Lift)<<" "<<(dive.phase==Dive::Drowned)
                 <<" "<<(dive.pages.empty()?0:dive.pages.current().duration)
                 <<" "<<pair.words.remainingPages();
        if(pulsos)std::cout<<" "<<(pair.words.empty()?0:pair.words.current().duration);
        std::cout<<"\n";
        if(t==6005||dive.phase==Dive::Lift)break;
        if(pulsos){
            int unidades;
            if(!(std::cin>>unidades)||unidades<6)return 2;
            banco.ajustar(water.rest,1,unidades);
            if(pair.phase==pier::Passers::Waiting)visita.ajustar(pair.wait,3,unidades);
            if(pair.phase==pier::Passers::Pause)pausa.ajustar(pair.wait,3,unidades);
            // Los mensajes vencen en cero, las pausas de guion después de cero.
            if(!pair.words.empty()){
                auto& words=pair.words;
                if(!mensaje)mensaje=60+3*words.current().characters();
                mensaje=std::max(0,mensaje-std::min(unidades,15));
                int pasos=3*(1+(mensaje+5)/6);
                if(words.current().duration!=pasos&&!words.resume(words.remainingPages(),pasos))return 3;
            }
        }
        if(!original&&argc>1&&t==std::stoi(argv[1])){
            if(argc==2)dive.click({127,120},true,actions);
            else{
                actions.selected=Verb(std::stoi(argv[2]));
                dive.click({std::stoi(argv[3]),std::stoi(argv[4])},false,actions);
            }
        }
        for(int i=0;i<isla::ScriptClock::cycles(1);++i){
            // En una partida real también avanza SC 156 en la ranura 2.
            if(original)world.step();
            else dive.step(memory,random);
        }
    }
}
