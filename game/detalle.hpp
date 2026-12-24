#pragma once
#include "engine/graphics/detail.hpp"
#include "engine/audio/tavern_track.hpp"
#include "recursos.hpp"

namespace lookout {
// Presentación alternativa de las primeras salas. Los identificadores son
// locales a isla.hd y los rectángulos usan los píxeles de los PNG editables.
class Pilot final:public isla::detail::Canvas {
    using Sheet=isla::detail::Sheet;
    using Axis=isla::detail::Axis;
    // Tres franjas por retrato. Solo la expresión y los ojos cambian. Así se
    // conservan incluso el encuadre del interlocutor y los píxeles de los textos.
    struct Portrait {
        int id,height,next,closed;
        int face,leftEye,blink,last;
        int x0,x1,y0,y1,eyeBottom,leftLid,rightLid;
    };
    static constexpr Portrait portraits[]={
        {79,485,486,971, 837,838,839,841, 44,136,51,138,80,73,69},
        {81,496,498,996, 849,850,851,852, 166,258,37,124,75,58,66},
        {82,497,499,997, 853,855,856,858, 208,288,40,118,71,61,61}
    };
    const Portrait* portrait=nullptr;
    void expression(const Screen& s,Bitmap src,Point at,int top){
        const auto& p=*portrait;
        const auto& tiles=p.id==79?tavern::mancomb::tiles:p.id==81?tavern::estevan::tiles:tavern::vendor::tiles;
        int id=0;
        for(auto& [key,bitmap]:tiles)
            if(bitmap.pixels==src.pixels){id=key;break;}
        // 897 y el bucle de la insignia se siguen componiendo por separado.
        if(id!=p.face&&id!=p.leftEye&&id!=p.blink&&id!=p.last)return;
        acceptTile(s,src,at,top);
        if(id==p.last)return;
        bool eyes=id!=p.face;
        const auto& t=*bank.find(p.id);
        int start=eyes?p.closed:p.next;
        for(int y=p.y0*scale;y<(eyes?p.eyeBottom:p.y1)*scale;++y){
            int v=start+(2*y+1)*p.height/(2*144*scale);
            for(int x=p.x0*scale;x<p.x1*scale;++x){
                // La primera fase del parpadeo desciende hasta el iris.
                if(id==p.leftEye&&y>=(x<(p.x0+p.x1)*scale/2?p.leftLid:p.rightLid)*scale)continue;
                int u=(2*x+1)*t.w/(2*width);
                pixels[(y+top*scale)*width+x]=t.at(u,v);
            }
        }
    }
    bool barDoor=false;
    bool covered(const Screen& s,const Byte* mask,int x,int y)const override{
        if(panorama==28&&barDoor&&x>=594*scale){
            // Jamba derecha del vano. La hoja gira hacia el interior a la izquierda.
            return x>=620*scale||y<70*scale+(x-594*scale)*5/26;
        }
        if(panorama==41){
            // El barril queda delante tanto del OC 894 como de los actores.
            if(x>=92&&x<145&&y>=458){
                if(y<467)return x<=99+3*(y-458);
                if(y<493)return x<=122+(y-467)/2;
                if(y<518)return x<135;
                if(y<541)return x<144;
            }
            // La pared que separa la cocina del muelle es opaca, sin las
            // pequeñas irregularidades de un píxel del plano de 320×144.
            if(x>=202*scale&&x<218*scale&&y>=82*scale)return x>=204*scale&&x<216*scale;
        }
        return Canvas::covered(s,mask,x,y);
    }
    // Los marcos pertenecen al panorama. Proyectar cada abertura entre
    // sus jambas evita pisar la mesa o dejar un borde clásico al abrirla.
    void doorway(const Screen& s,int top,int x0,int x1,int y0,int y1,int bottom0,int bottom1,
                 int u0,int u1,int v0,int v1,int sheet=111,int depth=0){
        const auto& tex=*bank.find(sheet);
        const auto* mask=s.plane(depth);
        int width4=(x1-x0)*scale;
        for(int col=0;col<width4;++col){
            int x=(x0-s.camera)*scale+col;
            if(x<0||x>=width)continue;
            int edge=(top+y0)*scale+col*(y1-y0)/(x1-x0);
            int end=(top+bottom0)*scale+col*(bottom1-bottom0)/(x1-x0);
            int step=(2*col+1)*std::abs(u1-u0)/(2*width4);
            int u=u1>u0?u0+step:u0-1-step;
            for(int y=std::max(0,edge);y<std::min(height,end);++y){
                if(mask&&covered(s,mask,x+s.camera*scale,y-top*scale))continue;
                int v=v0+(2*(y-edge)+1)*(v1-v0)/(2*(end-edge));
                Color c=tex.at(u,v);
                if((c>>24)>=155)pixels[y*width+x]=0xff000000|c;
            }
        }
    }
    void openKitchen(const Screen& s,int top){
        barDoor=true;
        // OC 323. La hoja abre hacia el fondo desde la jamba izquierda.
        // Primero la luz de la cocina, sin la hoja del dibujo de referencia.
        doorway(s,top,594,620,70,75,120,131,912,1040,145,630);
        // Proyectar la misma hoja cerrada. Su canto inferior se aleja del
        // umbral y el ojo de buey sube al girar, como en la vista clásica.
        constexpr int hinge=595*scale,span=19*scale;
        for(int i=0;i<span;++i){
            int x=hinge+i-s.camera*scale;
            if(x<0||x>=width)continue;
            int u=hinge+1+i*98/span;
            int v0=284+i*18/span,v1=478+i*46/span;
            int roof=281-i*28/span,floor=480-i*19/span;
            int lintel=280+(i+scale)*5/26;
            for(int y=lintel;y<floor;++y){
                int v=v0+(y-roof)*(v1-v0)/(floor-roof);
                pixels[(y+top*scale)*width+x]=backdrop[v*stride+u];
            }
        }
    }
    // OC 438 es parte de la fachada. Se compone en el panorama antes de
    // desplazar la cámara, sin mover el área de lectura ni tapar a los actores.
    void electionPoster(){
        const auto& poster=*bank.find(90);
        constexpr int left=257*scale,up=91*scale,sx=23*scale,sy=29*scale;
        for(int y=0;y<sy;++y)for(int x=0;x<sx;++x)
            backdrop[(up+y)*stride+left+x]=poster.at((2*x+1)*poster.w/(2*sx),(2*y+1)*poster.h/(2*sy));
    }

    // La sala 41 clásica trae los objetos en el fondo y pinta el hueco
    // cuando se recogen. La lámina HD está vacía. Aplicar las mismas órdenes
    // de borrado permite usar el estado y los guardados de las dos vistas.
    struct Prop {int id;Point feet;Sheet sprite;};
    static constexpr Prop kitchenItems[]={
        {331,{80,103},{113,26,101,292,230,159,9,0,26}},
        {333,{111,120},{113,347,49,613,252,480,9,0,14}},
        {378,{239,132},{113,640,110,925,220,783,6,0,16}}
    };
    void undoProp(const Screen& s,const Prop& item,int top){
        // Todos los objetos son opacos o transparentes dentro de su propia
        // caja. Restaurar el fondo limpio y no un rectángulo de la vista VGA.
        const auto& p=item.sprite;
        int x=(item.feet.x-s.camera)*scale+scale/2-p.width*scale/2;
        int y=(item.feet.y+1-p.height)*scale;
        for(int row=y;row<y+p.height*scale;++row)
            std::copy_n(backdrop.data()+row*stride+x+s.camera*scale,p.width*scale,
                        pixels.data()+(row+top*scale)*width+x);
    }
    void seesaw(int top){
        // El extremo que pisa Guybrush baja y el de la gaviota sube. Los
        // dos pilotes y la sección fija de la izquierda no se inclinan.
        for(int x=248*scale;x<width;++x){
            const bool rear=x>=1029&&x<1062,front=x>=1109&&x<1157;
            int rise=(282*scale-x)*6/34;
            for(int y=123*scale;y<144*scale;++y){
                if(front||(rear&&y<525))continue;
                int source=y+rise;
                if(source<129*scale||source>=137*scale){
                    if(y<129*scale||y>=137*scale)continue;
                    source=rear?y+7*scale:y-12*scale;
                }
                pixels[(y+top*scale)*width+x]=backdrop[source*stride+x];
            }
        }
    }
    void kitchenTile(const Screen& s,Bitmap src,Point at,int top){
        int id=0;
        for(auto& [key,bitmap]:galley::tiles)
            if(src.pixels==bitmap.pixels){id=key;break;}
        // OC 894 ve las mismas bisagras desde el lado contrario.
        if(id==894)doorway(s,top,24,51,82,79,132,124,240,57,982,1226,113,1);
        else if(id==324){
            // Desde la puerta se ve el mismo mar al otro lado de la pared.
            // Las olas son horizontales aunque el dintel esté en perspectiva.
            for(int x=194*scale;x<204*scale;++x){
                int col=x-194*scale;
                for(int y=79*scale+col/2;y<130*scale+col;++y)
                    pixels[(y+top*scale)*width+x]=backdrop[y*stride+x+26*scale];
            }
        }
        else if(id>=898&&id<=900){
            // Los tres cuadros del hervor siguen el reloj del estofado.
            constexpr Sheet froth[]={{113,990,67,1215,250,1102,3,0,10},
                                     {113,990,67,1215,250,1102,5,0,11},
                                     {113,990,67,1215,250,1102,4,0,12}};
            blit(s,froth[id-898],{168,93},id==900,255,top,0);
        }else if(id==902)seesaw(top);
        else{
            for(const auto& item:kitchenItems)if(id==item.id){
                undoProp(s,item,top);
                acceptTile(s,src,at,top);
                return;
            }
            if(id!=903)return;
        }
        acceptTile(s,src,at,top);
    }
    // Traje 31. Los índices los resuelve Actor con la misma velocidad y
    // orientación que en la vista clásica. La elevación llega en top.
    static Sheet seagull(int frame){
        constexpr Sheet standing{113,56,368,270,576,153,14};
        constexpr Sheet peck{113,360,424,592,574,469,10};
        constexpr Sheet ready{113,655,387,912,576,757,15};
        constexpr Sheet landing{113,982,321,1231,576,1074,21};
        constexpr Sheet up{113,34,647,261,853,138,20,-2};
        constexpr Sheet level{113,320,725,619,826,465,9,-3};
        constexpr Sheet down{113,660,735,898,901,769,16,-10};
        constexpr Sheet front{113,1029,662,1164,887,1096,14};
        constexpr Sheet poses[]={
            standing,up,level,down,ready,level,level,up,front,level,level,up,front,standing,
            landing,up,level,ready,standing,ready,landing,up,level,down,level,
            standing,peck,peck,standing,peck,peck,standing,front,front,standing,front,front
        };
        return poses[frame];
    }
public:
    isla::audio::TavernTrack band;
    bool initialize(std::span<const Byte> bytes){
        isla::audio::TavernTrack recording;
        if(!recording.load(bytes,barMusic))return false;
        isla::detail::Bank candidate;
        if(!candidate.load(bytes))return false;
        for(int id:{10,28,33,38,41,79,81,82,90,96,101,102,103,104,105,106,107,108,109,110,111,112,113})
            if(!candidate.find(id))return false;
        band=std::move(recording);
        bank=std::move(candidate);
        reset();
        panorama=0;
        return true;
    }
    void background(const Screen& s,Bitmap bg,int top)override{
        reset();
        barDoor=false;
        portrait=nullptr;
        if(s.roomColors||!(s.lights&Screen::roomLight))return;
        if(bg.pixels==prologue::scene.background.pixels||bg.pixels==chapter.pixels){
            if(s.camera!=0){smooth=true;return;}
            int id=bg.pixels==chapter.pixels?96:10;
            const auto& t=*bank.find(id);
            if(panorama!=id)buildBackdrop(id,Axis(w,{{0,0},{w,t.w}}),Axis(h,{{0,0},{h,t.h}}));
        }else if(bg.pixels==lookout::background.pixels){
            if(panorama!=38)buildBackdrop(38,Axis(320,{{0,0},{82,475},{142,830},{194,1144},{227,1332},{295,1726},{320,1870}}),
                Axis(144,{{0,0},{44,267},{88,519},{115,679},{144,841}}));
        }else if(bg.pixels==dock::scene.background.pixels){
            if(panorama!=33){
                buildBackdrop(33,Axis(1008,{{0,0},{136,295},{222,481},{277,598},{443,955},{579,1238},
                    {650,1390},{697,1498},{729,1566},{819,1750},{1008,2170}}),
                    Axis(144,{{0,213},{70,355},{84,387},{128,482},{144,513}}));
                electionPoster();
            }
        }else if(bg.pixels==galley::scene.background.pixels){
            if(panorama!=41)buildBackdrop(41,Axis(w,{{0,0},{8,45},{24,149},{51,301},{57,330},{115,650},
                {138,789},{148,862},{157,917},{168,982},{192,1114},{207,1211},{216,1266},
                {257,1483},{266,1540},{277,1633},{290,1687},{320,1870}}),
                Axis(144,{{0,0},{60,353},{76,442},{81,480},{90,515},{94,540},{101,588},
                    {104,608},{112,646},{119,692},{122,713},{129,760},{133,788},{144,841}}));
        }else if(bg.pixels==bar::scene.background.pixels){
            if(panorama!=28)buildBackdrop(28,Axis(640,{{0,0},{32,97},{69,217},{127,402},{179,555},{252,778},{309,960},
                {342,1057},{369,1144},{383,1162},{495,1556},{528,1633},{594,1841},{623,1935},{640,1983}}),
                Axis(144,{{0,147},{46,295},{72,378},{93,443},{104,472},{112,501},{121,527},{128,550},{144,643}}));
        }else{
            int id=bg.pixels==tavern::mancomb::scene.background.pixels?79:
                   bg.pixels==tavern::estevan::scene.background.pixels?81:
                   bg.pixels==tavern::vendor::scene.background.pixels?82:0;
            if(!id)return;
            for(const auto& p:portraits)if(p.id==id)portrait=&p;
            if(panorama!=id)buildBackdrop(id,Axis(w,{{0,0},{w,bank.find(id)->w}}),
                Axis(144,{{0,0},{144,portrait->height}}));
        }
        prepare(s,top,s.camera,bg.height);
        if(recording&&panorama==41)
            for(const auto& item:kitchenItems)blit(s,item.sprite,item.feet,false,255,top,0);
    }

    // Los OC con fondo incorporado se sustituyen antes de pintar los actores.
    // La animación sigue los sorteos y los relojes de LS 206, 207 y 210.
    void tile(const Screen& s,Bitmap src,Point at,int top)override{
        if(portrait){expression(s,src,at,top);return;}
        if(at.x-s.camera>=w||at.x+src.width<=s.camera)return;
        if(panorama==41){kitchenTile(s,src,at,top);return;}
        if(panorama==33&&src.pixels==dock::openDoor.pixels){
            doorway(s,top,700,728,86,86,129,129,77,364,108,641);
            acceptTile(s,src,at,top);
            return;
        }
        if(panorama!=28)return;
        int id=0;
        for(auto& [key,bitmap]:bar::tiles)
            if(bitmap.pixels==src.pixels){id=key;break;}
        if(id<322||id>377)return;
        auto put=[&](Sheet cell,int x,int y,bool mirror=false){
            blit(s,cell,{x,y},mirror,255,top,0);
        };
        if(id==322)doorway(s,top,31,68,76,73,119,119,497,759,120,636);
        else if(id==323)openKitchen(s,top);
        else if(id>=325&&id<=327){
            auto fire=flames[id-325];
            fire.height=14;fire.lift=0;
            put(fire,528,94);
        }else if(id>=335&&id<=340){
            constexpr Sheet swing[]={{110,97,26,415,334,272,40},{110,200,353,399,667,254,41},
                                      {110,72,690,400,1007,273,40}};
            constexpr int cels[]={0,1,2,2,1,0};
            int frame=id-335;
            put(swing[cels[frame]],179,72,frame>=3);
        }else if(id>=341&&id<=367){
            struct Seat {Point floor;Sheet poses[3];};
            constexpr Seat seats[]={
                {{101,124},{{107,170,23,478,324,318,42},{107,170,360,478,664,318,42},{107,156,703,478,1007,318,42}}},
                {{265,131},{{107,1124,24,1366,324,1252,43},{107,1124,367,1366,665,1252,43},{107,1124,707,1366,1007,1252,43}}},
                {{185,117},{{109,30,44,417,321,207,24},{109,30,350,417,653,207,26},{109,30,685,417,995,207,26}}},
                {{299,127},{{108,1133,205,1390,309,1260,9},{108,1164,432,1362,635,1260,15},{108,1152,736,1365,957,1260,16}}},
                {{15,143},{{109,935,116,1514,321,1219,18},{109,935,423,1514,654,1219,20},{109,935,740,1514,994,1219,22}}},
                {{145,125},{{107,593,14,944,325,759,43},{107,593,351,944,666,759,44},{107,593,696,958,1008,759,44}}},
                {{231,93},{{108,136,66,433,321,291,28},{108,132,387,438,645,291,28},{108,111,699,461,982,291,30}}},
                {{296,105},{{108,650,34,916,319,782,33},{108,649,358,940,644,782,33},{108,649,681,941,982,782,34}}},
                {{226,119},{{109,457,45,923,321,685,24},{109,457,361,923,650,685,25},{109,457,699,923,995,685,26}}}
            };
            if(id>=359&&id<=361)put({111,30,885,421,1071,225,12},234,101);
            const auto& seat=seats[(id-341)/3];
            put(seat.poses[(id-341)%3],seat.floor.x,seat.floor.y);
            // OC 347 contiene también el marinero del lado cercano de la mesa.
            if(id>=347&&id<=349){
                constexpr Sheet near[]={{110,1118,56,1456,294,1278,26},{110,1120,364,1438,638,1278,29},
                                         {110,1100,703,1460,979,1278,29}};
                put(near[id-347],189,144);
            }
        }else if(id==368||id==369){
            constexpr Sheet nap[]={{110,545,126,962,294,755,19},{110,543,802,962,980,755,20}};
            // La cintura del durmiente llega al borde inferior del encuadre.
            put({112,17,878,377,1220,192,24,0,20},47,153);
            put(nap[id-368],51,132);
        }else if(id>=373){
            constexpr Point mug[]={{111,109},{183,122},{271,109},{392,114},{479,110}};
            auto p=mug[id-373];
            put({111,888,806,1201,1101,1040,10},p.x,p.y);
        }else if(id<370||id>372)return;
        acceptTile(s,src,at,top);
    }

    static constexpr Sheet flames[]={{104,77,49,457,585,267,59,9},{104,623,43,998,585,810,61,9},
                                      {104,1166,35,1542,585,1354,63,9},{104,1708,43,2087,585,1898,60,9}};
    bool actor(const Screen& s,Bitmap atlas,std::span<const int> layers,Point pos,bool flip,int size,int top,int depth)override{
        int body=layers[0],head=layers[1],mouth=0;
        Sheet cell{};
        if(atlas.pixels==guybrush.atlas.pixels){
            constexpr Sheet idle[]={{101,164,50,259,401,209},{101,514,50,650,400,583},{101,898,50,1038,400,969}};
            constexpr Sheet walk[]={
                {101,114,457,260,812,193},{101,471,463,672,805,559},{101,831,469,1098,809,952,46},
                {101,122,880,261,1231,186},{101,469,882,670,1225,559},{101,829,888,1095,1226,946,46},
                {102,147,48,279,406,210},{102,529,48,669,401,598},{102,915,48,1051,406,985,46},
                {102,141,467,272,806,205},{102,532,467,668,810,599},{102,918,467,1050,810,982,46}
            };
            constexpr Sheet reach[]={{102,150,878,335,1238,197,45},{102,528,865,691,1239,571,49},
                                      {102,870,937,1062,1237,935,36}};
            if(body==0||body==2||body==4){
                cell=idle[body/2];
                if((head>=24&&head<=28)||(head>=29&&head<=33))mouth=2+head%4;
            }else if(body>=6&&body<=11)cell=walk[body-6];
            else if(body>=12&&body<=23){
                constexpr int phases[]={0,1,2,2,1,0};
                cell=walk[(body<18?6:9)+phases[(body-12)%6]];
            }else if(body>=37&&body<=39)cell=reach[0];
            else if(body>=40&&body<=42)cell=reach[2];
            else if(body>=43&&body<=45)cell=reach[1];
            else return false;
        }else if(atlas.pixels==watchman.atlas.pixels){
            constexpr Sheet poses[]={{103,186,37,396,473,289,44},{103,624,32,887,472,758,44},
                {103,1091,33,1353,471,1222,43},{103,186,553,398,990,289,44},
                {103,624,551,889,992,758,44}};
            if(body==0)cell=poses[head>=20?3:0];
            else if(body==2)cell=poses[head>=20?4:1];
            else if(body==4)cell=poses[2];
            else return false;
        }else if(atlas.pixels==bonfire.atlas.pixels&&body>=0&&body<4){
            cell=flames[body];
        }else if(atlas.pixels==galley::gull.atlas.pixels&&body>=0&&body<37){
            cell=seagull(body);
            flip=!flip;
        }else if(atlas.pixels==bar::leaders.atlas.pixels){
            constexpr Sheet bosses[][4]={
                {{105,25,55,498,486,272,31},{105,25,541,509,993,272,32},
                 {112,29,30,399,403,216,31},{112,16,437,395,807,211,32}},
                {{105,521,51,1016,487,766,31},{105,519,541,1016,992,766,31},
                 {112,421,36,824,402,623,31},{112,422,449,823,811,623,32}},
                {{105,1036,43,1511,484,1270,31},{105,1025,533,1516,986,1270,32},
                 {112,846,26,1242,403,1046,31},{112,845,439,1242,810,1039,32}}
            };
            flush(s);
            const int a=layers[2],b=layers[1],c=layers[0];
            constexpr int pose[]={0,0,0,2,2,2,0,0,2,2,1,1,1,1,0,1,1,3,3,3,3,3};
            auto face=[&](int n){return n<int(std::size(pose))?pose[n]:0;};
            // El torso y las piernas comparten el eje de cada asiento, incluso
            // al brindar. Los muslos continúan por debajo del tablero.
            constexpr Point seats[]={{-48,-23},{-14,-22},{20,-26}};
            constexpr Sheet legs[]={{112,17,878,377,1220,192,23,0,23},
                                    {112,438,881,812,1216,625,22,0,23},
                                    {112,894,876,1216,1220,1045,22,0,21}};
            constexpr int feet[]={1,-1,-3};
            const int frames[]={a,b,c};
            // Canto oblicuo y patas delanteras de la mesa, en coordenadas 4× de sala.
            auto shade=[](Color color,int,int,int x,int y)->Color{
                int edge=x<1608?468+(x-1550)*25/58:493-(x-1608)*40/376;
                if(y<edge||(x<1544&&y<466)||(x>=1618&&x<1641)||(x>=1944&&x<1965))return 0;
                unsigned l=std::min(186,86+3*(y-edge));
                return 0xff000000|((((color&0xff00ff)*l)>>8)&0xff00ff)|((((color&0xff00)*l)>>8)&0xff00);
            };
            for(int i=0;i<3;++i)if(frames[i]>=0){
                int x=pos.x+seats[i].x;
                blit(s,bosses[i][face(frames[i])],{x,pos.y+seats[i].y},false,size,top,depth);
                blit(s,legs[i],{x,pos.y+feet[i]},false,size,top,depth,shade);
            }
            return true;
        }else if(atlas.pixels==bar::chef.atlas.pixels){
            constexpr Sheet chef[]={
                {106,123,24,284,388,199,49},{106,480,24,695,388,589,49},{106,864,24,1070,388,963,49},
                {106,94,429,289,812,188,49},{106,458,429,691,812,566,49},{106,832,429,1109,812,955,48},
                {106,95,857,284,1259,177,49},{106,448,857,681,1259,560,49},{106,816,857,1109,1259,948,48}
            };
            int pose=layers[3];
            if(pose<0||pose>=24)return false;
            if(pose<6)cell=chef[pose/2];
            else if(pose<=11)cell=chef[pose-3];
            else{cell=chef[pose<18?1:2];cell.lift=pose%3==1?1:0;flip=pose%6>=3;}
        }else return false;
        flush(s);
        if(mouth){
            // Cada cuadro de voz del traje conserva su duración en la vista HD.
            int mx=cell.x<300?237:589,my=cell.x<300?106:111;
            blit(s,cell,pos,flip,size,top,depth,[=](Color c,int u,int v,int,int)->Color{
                if(std::abs(u-mx)>=6||v<my-1||v>=my+mouth)return c;
                return v==my-1?0xff542318:0xff361321;
            });
        }else blit(s,cell,pos,flip,size,top,depth);
        return true;
    }
};
}
