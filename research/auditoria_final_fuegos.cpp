// SC 159–160 con LS 200–202. Muestra los dos registros al final de cada ciclo.
#include "game/debug_menu.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    int visible,cycles;
    isla::ScriptRandom random;
    while(std::cin>>visible>>cycles>>random.first>>random.second){
        Finale f;
        f.start(visible?Finale::Portrait:Finale::StanCut);
        int sound=0;
        for(int i=0;i<cycles;++i){
            int elapsed;
            if(!(std::cin>>elapsed)||elapsed<1||elapsed>15)return 2;
            for(int j=0;j<(i?3:1);++j){
                f.updateSky(random,elapsed);
                if(f.sky.sound)sound=f.sky.sound;
            }
            int ink=-1;
            if(visible){
                auto original=portraitEnd::scene.colors;
                auto palette=f.lights.colors(original);
                for(int index:{2,3,10,11,15})
                    if(palette[10]==original[index]&&palette[3]==original[index]&&
                       palette[11]==original[index])ink=index;
                if(ink<0&&(palette[10]!=original[6]||palette[3]!=original[12]||
                            palette[11]!=original[7]))return 1;
            }
            std::cout<<random.first<<' '<<random.second<<' '<<ink;
            if(f.sky.pose){
                std::cout<<' '<<f.sky.at.x<<' '<<f.sky.at.y<<' '<<f.sky.pose
                         <<' '<<f.sky.left<<' '<<f.sky.green<<' '<<sound;
            }else std::cout<<" 0 0 0 0 0 0";
            std::cout<<'\n';
        }
    }
}
