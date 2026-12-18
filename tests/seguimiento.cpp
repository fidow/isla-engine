// Contraste por ciclos con research/camara_actor.py. Sin recursos del juego.
#include "engine/graphics/camera.hpp"
#include <cstdio>

int main(){
    int width,left,active,x;
    while(std::scanf("%d%d%d%d",&width,&left,&active,&x)==4){
        if(active==2){
            for(int tick=0;tick<=66;++tick){
                bool done=isla::FollowCamera::pan(left,x,tick);
                if(done!=(tick==66))return 3;
                std::printf("%d %d\n",left,int(done));
            }
            continue;
        }
        isla::FollowCamera camera{active!=0};
        camera.step(left,x,width);
        int first=left;
        for(int i=1;i<3;++i){
            camera.step(left,x,width);
            if(left!=first)return 1;
        }
        if(camera.wait)return 2;
        std::printf("%d %d\n",left,int(camera.tracking));
    }
}
