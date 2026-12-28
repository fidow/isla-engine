// Sonda para contraste_pueblo.py. Salas y trajes por separado, sin interfaz.
#include "game/debug.hpp"
#include <fstream>
#include <iostream>
#include <sstream>

// Los cinco retardos independientes de LS 202 duran de cuatro a siete ciclos.
static int delays(){
    using namespace lookout;
    auto visit=std::make_unique<Coast>();
    for(int key=0;key<1024;++key){
        estate::Estate yard;
        yard.start(estate::Estate::Phase::Feed);
        yard.tick=182;
        yard.step(visit->food);
        for(int i=0;i<5;++i)yard.tracks[i].delay=3*(4+((key>>(2*i))&3));
        for(int step=0;step<22;++step){
            std::stringstream save;
            yard.writeDogs(save);
            save<<' ';
            auto cells=yard.idleLayers();
            estate::Estate restored;
            if(!restored.readDogs(save)||restored.idleLayers()!=cells)return 3;
            if(step%3==0){
                std::cout<<key<<' '<<step;
                for(int n:cells)std::cout<<' '<<n;
                std::cout<<'\n';
            }
            yard.step(visit->food);
        }
    }
    return 0;
}

int main(int argc,char** argv){
    using namespace lookout;
    if(argc!=2)return 2;
    if(std::string_view(argv[1])=="--esperas")return delays();
    std::ofstream out(argv[1],std::ios::binary);
    auto visit=std::make_unique<Coast>();
    auto& screen=visit->screen;
    auto exportPage=[&]{
        std::array<unsigned char,320*4> row{};
        for(int y=0;y<144;++y){
            for(int x=0;x<320;++x){
                auto p=screen.pixels[y*320+x];
                row[x*4]=p>>16;
                row[x*4+1]=p>>8;
                row[x*4+2]=p;
                row[x*4+3]=p>>24;
            }
            out.write(reinterpret_cast<const char*>(row.data()),row.size());
        }
        screen.pixels.fill(0); // Alfa cero distingue la transparencia del negro.
    };
    auto beginRoom=[&](const Room& room){
        screen.palette=room.colors;
        screen.mask=room.mask;
        screen.background(room.background,0);
        exportPage();
    };
    beginRoom(estate::guarded);
    auto& yard=visit->estateState;
    for(int tick=0;tick<96;++tick){
        yard.drawDogs(screen);
        exportPage();
        for(int i=0;i<3;++i)yard.step(visit->food);
    }
    yard.seasoned=true;
    yard.start(estate::Estate::Phase::Feed);
    for(int tick=0;tick<228;++tick){
        if(tick%3==0&&tick>=54){
            yard.drawDogs(screen);
            exportPage();
        }
        yard.step(visit->food);
    }
    // Sin pétalo, se fijan los registros justo antes de reiniciar LS 202.
    estate::Estate plain;
    plain.start(estate::Estate::Phase::Feed);
    for(int tick=0;tick<183;++tick){
        if(tick==182)plain.ambient={};
        plain.step(visit->food);
    }
    for(int tick=0;tick<12;++tick){
        plain.drawDogs(screen);
        exportPage();
        for(int i=0;i<3;++i)plain.step(visit->food);
    }
    const auto& room=jail::scene;
    beginRoom(room);
    auto& jailState=visit->prison;
    using Escape=jail::Prison::Escape;
    auto& hero=visit->hero;
    hero.pos={98,127};
    const auto& area=room.map.areas.at(nearest(room.map,hero.pos).area);
    int scale=room.actorScale(area,hero.pos.y);
    for(auto [stage,duration]:{std::pair{Escape::Hatch,9},{Escape::Raise,3},{Escape::Rust,20},{Escape::Melt,2}}){
        jailState.stage(stage);
        for(int i=0;i<duration;++i){
            jailState.elapsed=3*i;
            jailState.drawPour(screen,hero,scale);
            exportPage();
        }
    }
    // Segunda celda con Otis ya en la mirilla. SC 67 solo espera a Otis.
    jailState.stage(Escape::Rat);
    jailState.flight=jail::Prison::Flight::Face;
    jailState.elapsed=ScriptClock::delay(18);
    jailState.prisoner.pos={54,125};
    hero.pos={194,120};
    const auto& second=room.map.areas.at(nearest(room.map,hero.pos).area);
    scale=room.actorScale(second,hero.pos.y);
    audio::Effects effects;
    for(int tick=0;tick<37;++tick){
        if(!jailState.pouring())return 3;
        jailState.drawPour(screen,hero,scale);
        exportPage();
        for(int i=0;i<3;++i)jailState.advanceRat(hero,effects);
    }
    if(jailState.pouring())return 4;
    // LS 209, después del regreso del sheriff a la puerta. En cada cuadro
    // se medirá la zona de la mirilla, con el fondo y la máscara recompuestos.
    jail::Prison visitEnd;
    visitEnd.conversation=true;
    visitEnd.prisoner.pos={54,125};
    visitEnd.visit=jail::Prison::Visit::Return;
    bool met=true;
    visitEnd.advanceVisit(hero,met);
    for(int tick=0;tick<5;++tick){
        screen.background(room.background,0);
        visitEnd.draw(screen);
        exportPage();
        for(int i=0;i<3;++i)visitEnd.advanceVisit(hero,met);
    }
    out.close();
    return out?0:1;
}
