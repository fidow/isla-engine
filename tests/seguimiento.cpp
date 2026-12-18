// Contraste por ciclos con research/camara_actor.py. Sin recursos del juego.
#include "engine/graphics/camera.hpp"
#include <cstdio>
#include <string_view>

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--texto"){
        int width,left,x,cycle;
        while(std::scanf("%d%d%d%d",&width,&left,&x,&cycle)==4){
            isla::FollowCamera camera;
            for(int i=0;i<cycle*camera.period;++i)camera.step(left,x,width);
            const int previous=left;
            camera.step(left,x,width);
            for(int i=1;i<camera.period;++i){
                camera.step(left,x,width);
                if(camera.moved!=(previous!=left))return 4;
            }
            std::printf("%d %d %d\n",left,int(!camera.moved),int(camera.moved));
        }
        return 0;
    }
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
