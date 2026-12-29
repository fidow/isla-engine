// SC 149. El reloj de las nubes y la orden de texto llegan de la copia.
#include "game/cinematics/prologo.hpp"
#include <iostream>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

using namespace lookout;
int main(){
#ifdef _WIN32
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    Screen screen{palette,foreground,font};
    int state,age,caption,variant;
    namespace title=lookout::prologue;
    while(std::cin>>state>>age>>caption>>variant){
        if(state<0||state>4||age<0||age>500||caption< -2||caption>=int(title::cards.size()))return 1;
        if(state<=2){
            const int tick=state==0?0:state==1?title::cameraAt:title::logoAt+(5*age+1)/2;
            title::drawBackdrop(screen,tick,tick+1,tick+1);
        }else{
            // El reloj real de LS 202 se mide por el desplazamiento del actor 8.
            // La máscara de OC 113 se compone al recibir la orden de SC 149.
            int tick=title::islandAt+9*age;
            title::drawBackdrop(screen,tick,title::islandAt,tick+(state==3));
        }
        if(caption==-2){
            // En 056A la octava orden ya terminó y la novena aún no empezó.
            title::Opening opening;
            opening.start();
            opening.tick=title::cues[8].music-1;
            caption=opening.current(false,true);
        }
        if(caption>=0){
            const auto& card=title::cards.at(caption);
            if(variant<0||variant>=int(card.variants.size()))return 2;
            title::Opening::lettering(screen,card,card.variants[variant]);
        }
        std::cout.write(reinterpret_cast<const char*>(screen.pixels.data()),320*200*4);
    }
}