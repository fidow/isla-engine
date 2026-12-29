#include "game/debug.hpp"
#include "engine/graphics/video_vga.hpp"
#include <fstream>
#include <iostream>

using namespace lookout;
int main(int argc,char** argv){
    if(argc!=2)return 2;
    std::ofstream images(argv[1],std::ios::binary);
    if(!images)return 3;
    for(bool raided:{false,true}){
        auto world=std::make_unique<Coast>();
        auto& game=*world;
        game.freeWalk=true;
        game.location=Location::Mansion;
        game.hero.pos={108,104};
        game.hero.path.clear();
        game.estateState.asleep=game.estateState.open=true;
        game.estateState.raided=game.estateState.vaseGone=raided;
        game.prison.file=raided;
        game.screen.camera=0;
        for(bool hall:{true,false,true}){
            game.click(hall?Point{108,90}:Point{87,68});
            for(int i=0;i<350;++i)game.step();
            game.draw();
            std::cout<<int(game.location)<<' '<<game.hero.pos.x<<' '<<game.hero.pos.y<<' '
                     <<int(game.hero.facing)<<' '<<game.screen.camera<<' '<<game.hero.path.size()<<'\n';
            for(int i=0;i<320*144;++i){
                auto c=isla::displayVga(game.screen.pixels[i]);
                for(int s:{16,8,0})images.put(char(c>>s));
            }
        }
    }
    return images?0:4;
}
