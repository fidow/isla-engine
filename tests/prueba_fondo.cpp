#include "game/prueba_salas.hpp"
#include <cstdio>

int main(){
    using namespace lookout::workshop;
    Preview test;
    auto find=[](std::u32string_view name){
        auto it=std::find_if(rooms.begin(),rooms.end(),[&](const auto& entry){
            return entry.first.ends_with(name);
        });
        return it==rooms.end()?-1:int(it-rooms.begin());
    };
    const int own=find(U" Fondo RGB"),copy=find(U" Fondo plantilla");
    if(own<0||copy<0||own==copy)return 1;
    test.open(own);
    const auto& bg=test.room().background;
    if(!bg.rgb||bg.width!=320||bg.height!=144||!test.room().mask.pixels)return 2;
    auto expected=[](int x,int y){
        return 0xff000000u|((x&255)<<16)|(y<<8)|((x+3*y+(x>>8))&255);
    };
    test.draw();
    if(test.screen.pixels[319]!=expected(319,0))return 3;
    if(!test.room().mask.nextPlane||test.room().mask.nextPlane->nextPlane)return 10;
    const int depths[]={1,0,2,1,1};
    const auto& areas=test.room().map.areas;
    if(areas.size()!=5)return 11;
    for(int i=0;i<5;++i)if(areas[i].depth!=depths[i])return 11;
    // El primer plano cubre todo el fondo. El segundo solo cubre el origen.
    for(int p=0;p<320*144;++p){
        if(!test.screen.plane(1)[p]||bool(test.screen.plane(2)[p])!=(p==0))return 12;
        if(test.screen.pixels[p]!=expected(p%320,p/320))return 13;
    }
    auto capture=[&]{
        const auto first=test.screen.pixels.begin();
        return std::vector<isla::Color>(first,first+320*144);
    };
    const auto covered=capture();
    auto drawAt=[&](int depth){
        test.screen.background(bg,0);
        test.hero.render(test.screen,0,255,depth,false);
        return capture();
    };
    const auto visible=drawAt(0);
    if(covered==visible)return 14;
    if(drawAt(2)!=visible)return 15;
    if(drawAt(1)!=covered)return 16;
    // Cruzar de la primera zona al segundo plano sin cambiar de sala.
    if(test.hero.pos!=isla::Point{160,106})return 19;
    test.hero.walk(test.room().map,{244,106});
    bool crossed=false;
    for(int tick=0;tick<100&&!test.hero.path.empty();++tick){
        test.step();
        test.draw();
        // El borde común x=199 ya pertenece al polígono de la zona 2.
        const bool behind=test.hero.pos.x<199;
        if(behind!=(tick<9))return 20;
        if((capture()==covered)!=behind)return 17;
        crossed|=!behind;
    }
    if(!crossed||!test.hero.path.empty())return 18;
    // Sin el actor, contrastar todos los píxeles y el recorte de cámara.
    test.screen.background(bg,0);
    for(int y=0;y<144;++y)for(int x=0;x<320;++x)
        if(test.screen.pixels[y*320+x]!=expected(x,y))return 4;
    test.screen.camera=15;
    test.screen.background(bg,16);
    for(int y=0;y<144;++y)for(int x=0;x<320;++x){
        auto color=x<305?expected(x+15,y):0xff000000u;
        if(test.screen.pixels[(y+16)*320+x]!=color)return 5;
    }
    test.open(copy);
    test.draw();
    const auto& base=lookout::background;
    const auto& restored=test.room().background;
    if(restored.rgb||restored.width!=base.width||restored.height!=base.height)return 6;
    if(!std::equal(base.pixels,base.pixels+base.width*base.height,restored.pixels))return 7;
    if(test.room().mask.pixels!=lookout::foreground.pixels)return 8;
    test.open(own);
    test.draw();
    if(test.screen.pixels[319]!=expected(319,0))return 9;
    std::puts("OK F7 RGB 46080");
}
