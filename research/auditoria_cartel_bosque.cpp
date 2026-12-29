// R143. Vista real de los dos objetos durante LS 203 y LS 205 del barranco.
#include "game/partida.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    auto partida=std::make_unique<Coast>();
    auto& juego=*partida;
    juego.key('v');
    juego.location=Location(209);
    juego.hero.pos={111,125};
    juego.hero.path.clear();
    juego.shop.away=true;
    juego.trail.start();
    juego.trail.index=10;
    juego.trail.music=true;
    constexpr char hex[]="0123456789abcdef";
    int inicio=-1;
    for(int paso=0;paso<300;++paso){
        juego.step();
        if(juego.signTicks&&inicio<0)inicio=paso;
        if(inicio<0)continue;
        // Separar los dos puntos aleatorios de LS 201. Para compararlos se
        // colocan sobre esta imagen en las posiciones de la partida real.
        auto bichos=juego.fireflies;
        for(auto& f:juego.fireflies.insects)f.glow=woods::Glow::Hidden;
        juego.draw();
        juego.fireflies=bichos;
        auto& actor=juego.trail.guide;
        std::cout<<paso-inicio<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '
                 <<actor.facing<<' '<<juego.forest.ravineOpen<<' '<<juego.signTicks<<' ';
        for(int y=64;y<128;++y)for(int x=128;x<312;++x){
            auto color=juego.screen.pixels[y*320+x]&0x00fcfcfc;
            for(int i=20;i>=0;i-=4)std::cout<<hex[(color>>i)&15];
        }
        std::cout<<'\n';
        if(!juego.signTicks)return 0;
    }
    return 1;
}
