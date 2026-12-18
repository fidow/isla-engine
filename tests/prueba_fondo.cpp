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
    // La misma serie que editor_fondo.py. El plano 2 solo tapa el origen.
    auto silhouette=[&](int x){
        unsigned scales=2166136261u;
        auto model=test.hero;
        model.pos={x,106};
        for(int side=0;side<4;++side)for(int scale=1;scale<=255;++scale){
            model.facing=isla::Direction(side);
            model.tick=scale;
            model.path.clear();
            if(scale%2)model.path.push_back({200,106});
            test.screen.pixels.fill(0);
            model.render(test.screen,0,scale,2,false);
            for(int p=0;p<320*144;++p)if(test.screen.pixels[p])
                scales=(scales^unsigned(p))*16777619u;
            scales=(scales^0xffffu)*16777619u;
        }
        return scales;
    };
    const auto scales=silhouette(160);
    std::printf("Escalas: %08x\n",scales);
    if(scales!=0xc327520bu)return 34;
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
    const int stage=find(U" Reparto");
    if(stage<0||actors.at(stage).size()!=2)return 21;
    test.open(stage);
    test.draw();
    const auto clipped=silhouette(220);
    std::printf("Escalas con recorte: %08x\n",clipped);
    if(clipped!=0x323d0c46u)return 35;
    const auto& hiddenActor=actors.at(stage).at(0);
    const auto& speaker=actors.at(stage).at(1);
    if(hiddenActor.depth!=1||speaker.depth!=2)return 22;
    test.draw();
    const auto scene=capture();
    if(test.hit(hiddenActor.pos)||test.hit(speaker.pos))return 23;

    // Dibujar el mismo traje sin recorte para distinguir huecos del traje
    // de píxeles que debería ocultar el decorado.
    auto sample=speaker;
    sample.depth=0;
    test.screen.background(test.room().background,0);
    test.drawActor(test.screen,sample);
    const auto full=capture();
    isla::Point shown{},blocked{};
    int shownCount=0,blockedCount=0;
    unsigned visibleMap=2166136261u,fullMap=2166136261u;
    for(int p=0;p<320*144;++p){
        const isla::Point point{p%320,p/320};
        const bool painted=full[p]!=covered[p];
        const bool show=painted&&point.x<220;
        if(scene[p]!=(show?full[p]:covered[p]))return 24;
        visibleMap=(visibleMap^unsigned(show))*16777619u;
        fullMap=(fullMap^unsigned(painted))*16777619u;
        if(!painted)continue;
        if(test.hit(point)!=(show?&speaker:nullptr))return 25;
        if(show){shown=point;++shownCount;}
        else{blocked=point;++blockedCount;}
    }
    std::printf("Mapas de silueta: %08x %08x\n",visibleMap,fullMap);
    // Las mismas siluetas de 320 × 144 se comprueban en editor_fondo.py.
    if(visibleMap!=0xb398b54cu||fullMap!=0x377e3be8u)return 26;
    // Cuando el protagonista pasa por delante, su silueta también bloquea el clic.
    test.hero.pos=speaker.pos;
    test.screen.background(test.room().background,0);
    test.drawHero(test.screen);
    int overlap=0;
    for(int p=0;p<320*144;++p)if(scene[p]!=covered[p]&&test.screen.pixels[p]!=covered[p]){
        if(test.hit({p%320,p/320}))return 31;
        ++overlap;
    }
    if(!overlap)return 32;
    test.open(stage);
    test.click(blocked);
    if(test.speaker)return 27;
    test.open(stage);
    test.click(shown);
    if(test.speaker!=&speaker||test.phase!=Preview::Phase::Approach)return 28;
    for(int i=0;i<100&&test.phase==Preview::Phase::Approach;++i)test.step();
    if(test.phase!=Preview::Phase::Greeting)return 29;

    // La animación de recibir un objeto también respeta el plano.
    test.phase=Preview::Phase::Giving;
    test.handover.start(test.hero.pos,speaker.pos);
    int receiving=0;
    for(int i=0;i<lookout::Handover::end;++i){
        test.screen.background(test.room().background,0);
        test.drawActor(test.screen,speaker);
        int drawn=0;
        for(int p=0;p<320*144;++p)if(test.screen.pixels[p]!=covered[p]){
            if(p%320>=220)return 30;
            ++drawn;
        }
        if(drawn&&i>=lookout::Handover::transfer)++receiving;
        test.handover.step();
    }
    if(!receiving)return 33;
    std::printf("Reparto: %d visibles, %d ocultos\n",shownCount,blockedCount);
    std::puts("OK F7 RGB 46080");
}
