// Ejecutable local para cotejar la inmersión y las luces de la iglesia.
#include "game/debug.hpp"
#include "engine/graphics/video_vga.hpp"
#include <fstream>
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
    bool agotar=argc==5&&std::string_view(argv[3])=="--aire";
    bool pulsos=agotar||((argc==4||argc==5)&&std::string_view(argv[3])=="--pulsos");
    std::ofstream video;
    if(pulsos&&argc==5){
        video.open(argv[4],std::ios::binary);
        if(!video)return 4;
    }
    bool original=argc==3||pulsos;
    Retardo banco,visita,pausa,aire;
    int mensaje=0;
    if(original){
        random.first=std::stoul(argv[1]);
        random.second=std::stoul(argv[2]);
    }
    if(original&&!pulsos){
        // Entrada de producción, con el primer intervalo de presentación.
        dive.phase=Dive::Farewell;
        dive.enterCloseup();
        dive.next(random);
    }else{
        // La traza suministra el intervalo real. No se descuenta dos veces.
        dive.fauna.start(random);
        dive.updateMargin();
        if(original){
            dive.enterCloseup();
            dive.leaveCloseup(random);
        }
    }
    using Aire=pier::Air;
    const int ultimo=agotar?6139:6005;
    for(int t=0;t<=ultimo;++t){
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
        if(agotar){
            auto palette=Aire::palette(dive.air,dive.ticks);
            int height=dive.phase==Dive::Drowned?Aire::elevation(dive.ticks):0;
            std::cout<<" "<<(dive.air<Aire::blue?255:palette[4])
                     <<" "<<(dive.air<Aire::blue?255:palette[12])<<" "<<height;
        }
        std::cout<<"\n";
        bool completo=agotar?
            ((t>=4700&&t<4860)||(t>=5390&&t<5406)||(t>=5691&&t<5706)||
             (t>=5840&&t<5861)||t>=5990):(t<179||(t>=889&&t<1349));
        if(video.is_open()&&completo){
            dive.draw(world.screen,actions);
            std::array<unsigned char,320*144*3> rgb;
            auto p=rgb.begin();
            for(int i=0;i<320*144;++i){
                auto color=isla::displayVga(world.screen.pixels[i]);
                *p++=static_cast<unsigned char>(color>>16);
                *p++=static_cast<unsigned char>(color>>8);
                *p++=static_cast<unsigned char>(color);
            }
            video.write(reinterpret_cast<const char*>(rgb.data()),p-rgb.begin());
            if(!video)return 5;
        }
        if(t==ultimo||dive.phase==Dive::Lift)break;
        if(pulsos){
            int unidades;
            if(!(std::cin>>unidades)||unidades<6)return 2;
            banco.ajustar(water.rest,1,unidades);
            if(pair.phase==pier::Passers::Waiting)visita.ajustar(pair.wait,3,unidades);
            if(pair.phase==pier::Passers::Pause)pausa.ajustar(pair.wait,3,unidades);
            // LS 205 empieza cada demora con un contador independiente.
            if(agotar)for(int fin:{Aire::warning,Aire::blue,Aire::cyan,Aire::red,Aire::expired}){
                if(fin<=dive.air)continue;
                int resta=fin-dive.air;
                aire.ajustar(resta,3,unidades);
                dive.air=fin-resta;
                break;
            }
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
