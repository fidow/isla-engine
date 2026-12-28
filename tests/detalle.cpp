#include "game/partida.hpp"
#include "game/detalle.hpp"
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string_view>

using namespace lookout;
#define CHECK(test) do{if(!(test)){std::cerr<<"Error "<<__LINE__<<" "<<#test<<"\n";std::exit(1);}}while(0)

static void checkCrossing(Pilot& pilot,bool chef){
    auto world=std::make_unique<Coast>();
    auto& g=*world;
    g.location=Location::Bar;
    auto& s=g.screen;
    s.camera=320;
    s.palette=bar::palette;
    s.mask=bar::foreground;
    g.service.phase=chef?4:0;
    g.service.cook.pos={551,128};
    auto& pirates=g.town.pirates;
    auto& guest=chef?g.service.cook:pirates;
    auto begin=[&]{s.background(bar::scene.background,0);};
    for(int y:{guest.pos.y-16,guest.pos.y,guest.pos.y+8}){
        g.hero.pos={guest.pos.x,y};
        g.hero.facing=Front;
        auto& map=bar::scene.map;
        int depth=map.areas.at(nearest(map,g.hero.pos).area).depth;
        auto hero=[&]{g.hero.render(s,0,255,depth);};
        auto diner=[&]{guest.render(s,0,255,0);};
        auto actual=[&]{begin();g.drawTownActors(bar::scene,false,hero);};
        s.detail=nullptr;
        actual();
        auto classic=std::make_unique<decltype(s.pixels)>(s.pixels);
        s.detail=&pilot;
        actual();
        CHECK(s.pixels==*classic&&pilot.recording);
        pilot.present(s);
        auto reference=pilot.pixels;
        // En este encuadre el cocinero queda a la derecha de la mesa.
        // Limitar la comparación a la franja donde se cruzan los dos actores.
        auto compare=[&](bool behind){
            begin();
            if(behind){hero();diner();}else{diner();hero();}
            pilot.present(s);
            int different=0;
            for(int j=0;j<144*4;++j)
                for(int i=(guest.pos.x-320-14)*4;i<(guest.pos.x-320+14)*4;++i){
                    int index=j*Pilot::width+i;
                    different+=pilot.pixels[index]!=reference[index];
                }
            return different;
        };
        bool behind=y<=guest.pos.y;
        CHECK(compare(behind)==0);
        int inverted=compare(!behind);
        std::cout<<(chef?"cocinero":"piratas")<<" y="<<y<<" diferencias al invertir "<<inverted<<"\n";
        CHECK(inverted>=32);
    }
}

static void checkBar(Pilot& pilot){
    auto world=std::make_unique<Coast>();
    auto& g=*world;
    auto& s=g.screen;
    s.detail=&pilot;
    s.palette=bar::palette;
    s.mask=bar::foreground;
    for(int camera:{0,320}){
        s.camera=camera;
        auto door=[&](bool open){
            s.background(bar::scene.background,0);
            g.town.barView(s,open,open);
            pilot.present(s);
            return pilot.pixels;
        };
        auto closed=door(false),opened=door(true);
        CHECK(closed!=opened&&closed==door(false));
        int count=0;
        for(int i=0;i<int(opened.size());++i)if(closed[i]!=opened[i]){
            int x=(i%Pilot::width)/4+camera,y=i/Pilot::width/4;
            CHECK(camera?(x>=594&&x<622&&y>=70&&y<132):(x>=31&&x<68&&y>=73&&y<119));
            ++count;
        }
        CHECK(count>12000);
    }
    s.lights=0;
    s.background(bar::scene.background,0);
    CHECK(!pilot.recording);
    pilot.present(s);
    for(auto c:pilot.pixels)CHECK(c==s.pixels.front());
    s.resetLights();
    s.camera=0;
    s.background(street::scene.background,0);
    CHECK(!pilot.recording);
}

static void checkPoster(Pilot& pilot){
    auto world=std::make_unique<Coast>();
    auto& screen=world->screen;
    screen.detail=&pilot;
    screen.palette=dock::palette;
    screen.mask=dock::foreground;
    auto& sign=*pilot.bank.find(90);
    for(int left:{0,136,240,264,279,280}){
        screen.camera=left;
        screen.background(dock::scene.background,0);
        auto p=pilot.present(screen);
        for(int y=0;y<116;++y)for(int x=0;x<92;++x){
            int col=(257-left)*4+x;
            if(col<0)continue;
            CHECK(p[(91*4+y)*Pilot::width+col]==sign.at((2*x+1)*sign.w/184,(2*y+1)*sign.h/232));
        }
    }
}

static void checkTables(Pilot& pilot){
    auto world=std::make_unique<Coast>();
    auto& g=*world;
    auto& s=g.screen;
    s.detail=&pilot;s.palette=bar::palette;s.mask=bar::foreground;
    // Medir cada pierna por separado desde el borde de la mesa hasta la
    // suela para que una bota no compense la ausencia de otra.
    struct Band {int first,last,up,down;};
    constexpr Band bands[]={{1563,1616,478,532},{1642,1684,503,526},
                            {1703,1749,496,531},{1750,1800,490,517},
                            {1822,1874,482,505},{1874,1932,476,501}};
    for(int left:{256,320}){
        s.camera=left;
        auto show=[&]{
            s.background(bar::scene.background,0);
            g.town.barView(s,false,false);
        };
        show();pilot.present(s);
        auto empty=pilot.pixels;
        auto changed=[&](int x,int y){
            int idx=y*Pilot::width+x-left*4;
            return pilot.pixels[idx]!=empty[idx];
        };
        auto checkLegs=[&]{
            // Franja continua de madera entre los soportes del fondo HD.
            // El contorno de cada bota tiene que empezar justo debajo, en
            // las alturas medidas en la mesa vacía de 0028.
            for(int x=1642;x<1944;++x)
                for(int y=450;y<501-(x-1642)*35/302;++y)CHECK(!changed(x,y));
            for(Point p:{Point{1650,503},Point{1722,495},Point{1764,490},
                         Point{1848,479},Point{1886,475}}){
                CHECK(!changed(p.x,p.y-1));
                CHECK(changed(p.x,p.y));
            }
            for(auto b:bands)for(int y=b.up;y<b.down;++y){
                int count=0;
                for(int x=b.first;x<b.last;++x)count+=changed(x,y);
                CHECK(count>=10);
            }
            // La rodilla del jefe azul toca el canto lateral sin tapar las patas.
            CHECK(changed(1576,477));
            for(auto b:{Band{1542,1563,455,508},Band{1616,1642,490,537},Band{1944,1965,457,497}})
                for(int y=b.up;y<b.down;++y)for(int x=b.first;x<b.last;++x)
                    CHECK(!changed(x,y));
        };
        // Medidas del tablero vacío de 0028 en coordenadas HD de sala.
        // La mano y su sombra deben quedar a la misma distancia del
        // borde posterior en las cuatro posturas y en ambas cámaras.
        // Recorrer también los cambios de pies que no alteran el torso.
        for(int frame=0;frame<22;++frame){
            show();
            std::array<int,16> layers{};
            layers.fill(frame);
            CHECK(pilot.actor(s,bar::leaders.atlas,layers,g.town.pirates.pos,false,255,0,0));
            pilot.present(s);
            checkLegs();
            int previous=0;
            for(Point rear:{Point{1598,431},Point{1726,420},Point{1850,409}}){
                int bottom=0;
                for(int y=390;y<455;++y){
                    int count=0;
                    for(int x=rear.x-34;x<rear.x+34;++x)count+=changed(x,y);
                    if(count>=40)bottom=y;
                }
                CHECK(bottom-rear.y>=12&&bottom-rear.y<=19);
                if(previous)CHECK(previous-bottom>=9&&previous-bottom<=15);
                previous=bottom;
            }
            // El codo del jefe de azul no debe asomar por la izquierda.
            for(int y=394;y<449;++y)for(int x=1482;x<1525;++x)CHECK(!changed(x,y));
        }
        for(int pose:{0,6,9,13,16,19,21}){
            g.town.pirates.pose=pose;
            show();g.town.pirates.render(s,0,255,0);pilot.present(s);
            checkLegs();
            for(int y=449;y<470;++y)for(int x=1605;x<1780;++x)CHECK(!changed(x,y));
        }
    }
}

// Muestrear la misma pose con las dos presentaciones. La animación CO 24
// de la copia local proporciona el movimiento y la altura de referencia.
static void checkFeet(Pilot& pilot){
    auto world=std::make_unique<Coast>();
    auto& s=world->screen;
    auto& pirates=world->town.pirates;
    s.detail=&pilot;s.camera=320;s.palette=bar::palette;s.mask=bar::foreground;
    auto show=[&](int tick,int pose){
        s.background(bar::scene.background,0);
        pirates.tick=tick;pirates.pose=pose;
        if(tick>=0)pirates.render(s,0,255,0);
        pilot.present(s);
    };
    show(-1,0);
    auto empty=pilot.pixels;
    std::vector<Color> bg(s.pixels.begin(),s.pixels.end());
    show(0,0);
    auto idle=pilot.pixels;
    std::vector<Color> still(s.pixels.begin(),s.pixels.end());
    // Ventanas sobre cada bota, en coordenadas clásicas de la sala.
    struct Foot {int x0,x1,y0,tick,pose;};
    constexpr Foot feet[]={{378,401,119,20,0},{406,417,125,50,0},
                           {420,435,123,75,0},{439,448,122,45,0},
                           {454,467,120,35,0},{471,482,119,0,8}};
    for(auto f:feet){
        show(f.tick,f.pose);
        int classic=0,hd=0,bottom=-1,horizon=-1;
        for(int y=f.y0;y<138;++y)for(int x=f.x0;x<f.x1;++x){
            int i=y*Screen::width+x-s.camera;
            if(s.pixels[i]!=bg[i])bottom=4*y+3;
            classic+=s.pixels[i]!=still[i];
            for(int j=0;j<4;++j)for(int k=0;k<4;++k){
                int p=(4*y+j)*Pilot::width+(x-s.camera)*4+k;
                if(pilot.pixels[p]!=empty[p])horizon=std::max(horizon,4*y+j);
                hd+=pilot.pixels[p]!=idle[p];
            }
        }
        std::cout<<"Bota "<<f.x0<<" cambios VGA/HD "<<classic<<"/"<<hd
                 <<" apoyo "<<bottom<<"/"<<horizon<<"\n";
        CHECK(classic>0&&hd>=80);
        // Un píxel clásico de tolerancia incluye la sombra de contacto.
        CHECK(bottom>=0&&std::abs(bottom-horizon)<=4);
    }
}

// Guardar incluso entre dos cambios de postura. La comparación usa la
// lámpara completa, desde la primera fila de la cadena hasta el remate.
static void checkLampResume(Pilot& pilot,const char* trace=nullptr){
    auto active=std::make_unique<Coast>();
    active->key('v');
    active->location=Location::Bar;
    active->hero.pos={160,135};
    active->screen.camera=0;
    active->service.reset(900,0);
    auto draw=[&](Coast& g,int tile=0){
        auto& s=g.screen;
        s.detail=&pilot;
        s.palette=bar::palette;
        s.mask=bar::foreground;
        s.background(bar::scene.background,0);
        if(tile)Town::tile(s,bar::scene,bar::tiles,tile);
        else g.town.barView(s,false,false);
        const auto* pixels=pilot.present(s);
        std::vector<Color> lamp;
        lamp.reserve(224*288);
        for(int y=0;y<288;++y){
            auto row=pixels+y*Pilot::width+600;
            lamp.insert(lamp.end(),row,row+224);
        }
        return lamp;
    };
    std::array<std::vector<Color>,6> poses;
    for(int i=0;i<6;++i)poses[i]=draw(*active,335+i);
    if(trace){
        // RGB sin cabecera. La misma región que lee recorrido_hd.py del lienzo.
        std::ofstream out(trace,std::ios::binary);
        for(const auto& frame:poses)for(Color c:frame){
            out.put(char((c>>16)&255));
            out.put(char((c>>8)&255));
            out.put(char(c&255));
        }
        out.close();
        CHECK(out);
    }
    for(int tick=1;tick<=18;++tick){
        active->step();
        const auto& expected=poses[(tick-1)/3];
        CHECK(draw(*active)==expected);
        auto copy=loadGame(saveGame(*active));
        CHECK(copy&&copy->screen.camera==0);
        CHECK(draw(*copy)==expected);
        copy->step();
        CHECK(draw(*copy)==poses[tick/3%6]);
    }
}

static void checkFurnishings(Pilot& pilot){
    auto world=std::make_unique<Coast>();
    auto& s=world->screen;
    s.detail=&pilot;s.palette=bar::palette;s.mask=bar::foreground;
    auto render=[&](int id,int camera=0){
        s.camera=camera;
        s.background(bar::scene.background,0);
        if(id)world->town.tile(s,bar::scene,bar::tiles,id);
        pilot.present(s);
    };
    render(0);
    auto empty=pilot.pixels;
    auto difference=[&](const std::vector<Color>& reference,int x0,int y0,int x1,int y1){
        int n=0;
        for(int y=y0;y<y1;++y)for(int x=x0;x<x1;++x){
            int p=y*Pilot::width+x;
            n+=pilot.pixels[p]!=reference[p];
        }
        return n;
    };
    auto changes=[&](int x0,int y0,int x1,int y1){
        return difference(empty,x0,y0,x1,y1);
    };
    // OC 335–340. Seguir una vela visible de cada aro y la botella en
    // la misma vista. Al girar de canto se despejan los dos extremos.
    constexpr Point upper[]={{655,131},{669,121},{725,119},{767,131},{753,135},{725,119}};
    constexpr Point lower[]={{634,181},{653,168},{692,190},{788,173},{769,186},{692,190}};
    constexpr int bottle[]={787,787,705,626,633,800};
    auto count=[&](int x0,int y0,int x1,int y1,auto match){
        int n=0;
        for(int y=y0;y<y1;++y)for(int x=x0;x<x1;++x){
            Color c=pilot.pixels[y*Pilot::width+x];
            n+=match((c>>16)&255,(c>>8)&255,c&255);
        }
        return n;
    };
    auto flame=[](int r,int g,int b){return r>220&&g>145&&b<130;};
    auto wax=[](int r,int,int b){return b>r+20&&b>45;};
    auto green=[](int r,int g,int b){return g>80&&2*g>3*r&&2*b<g;};
    auto hand=[](int r,int g,int b){return r>180&&g>75&&5*g<4*r&&b<140;};
    auto barFrame=[&](int tick,bool deserted=false){
        s.camera=0;
        world->town.pirates.tick=tick;
        s.background(bar::scene.background,0);
        world->town.barView(s,false,false,deserted);
        pilot.present(s);
    };
    // También se comprueba el paso del último fotograma al primero.
    render(340);
    auto last=pilot.pixels;
    for(int i=0;i<6;++i){
        render(335+i);
        // Comprobar la cadena desde el techo, la argolla, los soportes
        // y la punta. Las franjas no incluyen al pirata ni las velas.
        for(int y=0;y<108;y+=18)CHECK(difference(last,701,y,730,y+18)>120);
        CHECK(difference(last,699,110,724,126)>150);
        CHECK(difference(last,630,260,691,278)+difference(last,731,260,790,278)>40);
        CHECK(difference(last,699,273,723,280)>20);
        CHECK(changes(600,0,700,110)==0&&changes(730,0,860,110)==0);
        for(auto p:{upper[i],lower[i]}){
            CHECK(count(p.x-6,p.y-6,p.x+7,p.y+7,flame)>=20);
            CHECK(count(p.x-5,p.y+10,p.x+6,p.y+19,wax)>=25);
        }
        if(i%3!=0){
            CHECK(count(626,170,637,188,flame)==0);
            CHECK(count(786,170,798,188,flame)==0);
        }
        CHECK(count(bottle[i]-12,225,bottle[i]+12,260,green)>90);
        CHECK(count(703,125,719,151,hand)>70);
        CHECK(changes(640,227,791,240)>850);
        CHECK(changes(600,280,860,306)==0);
        last=pilot.pixels;
        render(335+i,170);
        for(int y=0;y<288;++y)for(int x=680;x<864;++x)
            CHECK(pilot.pixels[y*Pilot::width+x-680]==last[y*Pilot::width+x]);
        // El reloj de la sala debe dar la vista completa durante tres
        // pasos y repetir la primera al terminar la vuelta.
        auto checkFrame=[&](int tick){
            barFrame(tick);
            for(int y=0;y<288;++y)for(int x=600;x<824;++x)
                CHECK(pilot.pixels[y*Pilot::width+x]==last[y*Pilot::width+x]);
        };
        for(int tick=1;tick<=3;++tick)checkFrame(i*3+tick);
        if(i==0)checkFrame(19);
    }
    barFrame(4,true);
    CHECK(changes(600,0,864,288)==0); // Taberna vacía, lámpara en reposo.
    for(int i=0;i<3;++i){
        render(356+i);
        CHECK(changes(568,412,622,421)>270); // Manga sobre la mesa redonda.
        CHECK(changes(624,416,686,443)==0); // Sin manga cortada en el aire.
        CHECK(changes(475,503,563,519)>250); // Taburete de delante.
        render(347+i);
        CHECK(changes(823,490,868,514)>350); // Brazo en el tablero.
        CHECK(changes(679,550,748,575)>600); // Respaldo en primer plano.
    }
    render(0,320);
    empty=pilot.pixels;
    std::vector<Color> previous;
    for(int id=325;id<=327;++id){
        render(id,320);
        int touched=0,flicker=0;
        for(int x=0;x<Pilot::width;++x){
            bool lit=false,animated=false;
            for(int y=0;y<144*4;++y){
                int p=y*Pilot::width+x;
                if(pilot.pixels[p]==empty[p])continue;
                int base=358+(x-765)*16/106;
                CHECK(x>=765&&x<871&&y>=base-61&&y<base);
                lit|=y>=base-9;
                animated|=!previous.empty()&&pilot.pixels[p]!=previous[p];
            }
            touched+=lit;flicker+=animated;
        }
        CHECK(touched>=90);
        if(!previous.empty())CHECK(flicker>=85);
        previous=pilot.pixels;
        // La zona visible al entrar desde la izquierda coincide con
        // el mismo fragmento de la chimenea al terminar el desplazamiento.
        render(id,208);
        for(int y=296;y<376;++y)for(int x=755;x<832;++x)
            CHECK(pilot.pixels[y*Pilot::width+x+448]==previous[y*Pilot::width+x]);
    }
}

static void checkDoorway(Pilot& pilot){
    auto world=std::make_unique<Coast>();
    auto& g=*world;
    auto& s=g.screen;
    g.location=Location::Bar;
    s.detail=&pilot;s.camera=320;s.palette=bar::palette;s.mask=bar::foreground;
    auto show=[&](bool open){
        s.background(bar::scene.background,0);
        g.town.barView(s,false,open);
        pilot.present(s);
    };
    // Ojo de buey azul. Al abrir la puerta gira hacia el fondo por la
    // izquierda del marco y deja libre la parte derecha.
    auto porthole=[&](bool open){
        show(open);
        int n=0,sx=0,sy=0;
        for(int y=297;y<400;++y)for(int x=1096;x<1204;++x){
            Color c=pilot.pixels[y*Pilot::width+x];
            if((c&255)>90&&(c&255)>((c>>16)&255)+40){++n;sx+=x;sy+=y;}
        }
        CHECK(n>180);
        return Point{sx/n,sy/n};
    };
    Point closed=porthole(false),opened=porthole(true);
    CHECK(opened.x<1150&&opened.x<closed.x&&opened.y+12<closed.y);
    auto empty=pilot.pixels;
    auto& svc=g.service;
    svc.reset(0,0);
    int seen=0,hidden=0,partial=0,previous=-1;
    for(int tick=0;tick<600;++tick){
        svc.step();
        if(!svc.phase)break;
        int x=svc.cook.pos.x;
        if(svc.phase!=4||previous==x)continue;
        previous=x;
        show(svc.open);
        g.drawTownActors(bar::scene,false,[]{});
        pilot.present(s);
        int visible=0;
        for(int row=0;row<576;++row)for(int col=1000;col<Pilot::width;++col){
            int i=row*Pilot::width+col;
            if(pilot.pixels[i]==empty[i])continue;
            CHECK(col<1200);
            ++visible;
        }
        if(x<600&&visible>2500)++seen;
        if(x>=612&&visible)++partial;
        if(x>=638&&!visible)++hidden;
    }
    CHECK(seen&&partial&&hidden&&!svc.phase&&!svc.open);
    std::cout<<"Umbral HD, cocinero visible "<<seen<<", parcial "<<partial<<", oculto "<<hidden<<"\n";
}

static void checkKitchen(Pilot& pilot){
    auto g=std::make_unique<Coast>();
    g->location=Location::Kitchen;
    auto& s=g->screen;
    s.detail=&pilot;s.camera=0;s.palette=galley::palette;s.mask=galley::foreground;
    auto& food=g->food;
    auto scene=[&]{
        s.background(galley::scene.background,0);
        CHECK(pilot.recording);
        food.draw(s,g->service);
        pilot.present(s);
    };
    scene();auto closed=pilot.pixels;
    g->service.open=true;scene();
    for(int y=470;y<517;++y)for(int x=97;x<119;++x)
        CHECK(pilot.pixels[y*Pilot::width+x]==closed[y*Pilot::width+x]);
    food.outside=true;
    scene();auto full=pilot.pixels;
    food.place.fill(Kitchen::Bag);
    scene();auto empty=pilot.pixels;
    for(int state=0;state<8;++state){
        for(int k=0;k<3;++k)food.place[k]=(state>>k)&1?Kitchen::Bag:Kitchen::Counter;
        scene();
        for(const auto& item:galley::scene.objects){
            int k=Kitchen::item(item.id);
            if(k<0)continue;
            const auto& original=galley::tiles.at(item.id);
            int changed=0;
            for(int y=item.origin.y*4;y<(item.origin.y+original.height)*4;++y)
                for(int x=item.origin.x*4;x<(item.origin.x+original.width)*4;++x){
                    int i=y*Pilot::width+x;
                    changed+=empty[i]!=full[i];
                    CHECK(pilot.pixels[i]==(food.place[k]==Kitchen::Counter?full:empty)[i]);
                }
            CHECK(changed>240);
        }
    }
    food.place.fill(Kitchen::Counter);
    food.time=3;scene();auto simmer=pilot.pixels;
    food.time=6;scene();
    CHECK(simmer!=full&&pilot.pixels!=simmer&&pilot.pixels!=full);
    food.time=0;food.air=1;scene();
    auto delta=[&](int x,int y){int i=y*Pilot::width+x;return pilot.pixels[i]!=full[i];};
    CHECK(delta(1000,504)&&delta(1232,546));
    CHECK(!delta(1130,496)&&!delta(1039,498));
    food.air=0;scene();CHECK(pilot.pixels==full);
    std::array<int,16> layer{};
    for(int n=0;n<37;++n){
        layer[0]=n;
        CHECK(pilot.actor(s,galley::gull.atlas,layer,{252,133},true,255,0,0));
    }
}

int main(int argc,char** argv){
    CHECK(argc==2||argc==3||(argc==4&&std::string_view(argv[2])=="--lampara"));
    std::ifstream input(argv[1],std::ios::binary|std::ios::ate);
    CHECK(input&&input.tellg()>20);
    std::vector<Byte> data(static_cast<size_t>(input.tellg()));
    input.seekg(0);
    CHECK(input.read(reinterpret_cast<char*>(data.data()),data.size()));
    auto pilot=std::make_unique<Pilot>();
    CHECK(!pilot->initialize({data.data(),15}));
    CHECK(pilot->initialize(data));
    if(argc==4){
        checkLampResume(*pilot,argv[3]);
        return 0;
    }
    if(argc==3){
        std::ofstream out(argv[2],std::ios::binary);
        for(int id=1;id<=65535;++id)if(auto p=pilot->bank.find(id))
            out.write(reinterpret_cast<const char*>(p->bytes.data()),p->bytes.size());
        for(auto sample:pilot->band.pcm){
            auto bits=static_cast<std::uint16_t>(sample);
            out.put(char(bits&255));
            out.put(char(bits>>8));
        }
        CHECK(out);
        return 0;
    }
    const auto* samples=pilot->band.pcm.data();
    data[20]^=1;
    CHECK(!pilot->initialize(data));
    data[20]^=1;
    data.back()^=1;
    CHECK(!pilot->initialize(data));
    CHECK(samples==pilot->band.pcm.data());
    checkBar(*pilot);
    checkPoster(*pilot);
    checkTables(*pilot);
    checkFeet(*pilot);
    checkFurnishings(*pilot);
    checkLampResume(*pilot);
    checkDoorway(*pilot);
    checkKitchen(*pilot);
    checkCrossing(*pilot,false);
    checkCrossing(*pilot,true);
    std::cout<<"OK detalle, paquete, puertas y profundidad a 1280 por 800\n";
}
