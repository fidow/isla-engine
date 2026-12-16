#include "game/rooms/mirador.hpp"
#include <iostream>
#define CHECK(x) if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";return 1;}
int main(){
    using namespace lookout;
    Mirador scene;
    CHECK(walkmap.areas.size()==5)
    CHECK((nearest(walkmap,approach498).point==Point{154,106}))
    CHECK(route(walkmap,{320,72},approach498).size()>=3)
    CHECK(opening.size()==12)
    int pages=0,expected=0;
    for(auto& speech:opening)expected+=int(speech.size());
    std::u32string last;
    int ticks=0,pose7=0,pose8=0,turn=0;
    bool walkingAfterPose=false;
    while(!scene.openingScene.done()&&ticks<5000){
        scene.step();++ticks;
        if(scene.hero.pose==7)++pose7;
        if(scene.hero.pose==8)++pose8;
        if(pose8&&!walkingAfterPose&&scene.hero.pose!=8){
            CHECK(!scene.hero.path.empty())
            walkingAfterPose=true;
        }
        if(pages==6&&scene.line.empty()&&scene.guard.facing==Right)++turn;
        if(scene.line!=last&&!scene.line.empty()){
            scene.draw();
            ++pages;
            if(pages==1){
                CHECK(scene.line==U"¡Hola!")
                CHECK(scene.speaker==&scene.hero)
                CHECK((scene.hero.pos==Point{154,106}))
            }
        }
        last=scene.line;
    }
    CHECK(pages==expected)
    CHECK(pose7==15&&pose8==15&&walkingAfterPose&&turn==2)
    CHECK(scene.stairsReached)
    CHECK(scene.hero.pos==nearest(walkmap,approach494).point)
    Mirador walk;
    walk.exploreLookout();
    walk.click({154,122});
    for(int i=0;i<150;++i)walk.step();
    CHECK((walk.hero.pos==Point{154,106}))
    std::cout<<pages<<" pages, "<<ticks<<" ticks\n";
}
