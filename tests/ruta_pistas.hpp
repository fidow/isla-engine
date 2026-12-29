#pragma once

// Compara los píxeles de la pantalla con el texto de la interfaz. No lee la
// cola de diálogos, la lista de puertas ni la dirección interna del navegante.
namespace pistas {
using namespace isla;

inline bool visible(const Screen& frame,const Screen& model,int rows,int xmin=0,int xmax=Screen::width){
    std::vector<Point> ink;
    for(int y=0;y<rows;++y)for(int x=0;x<Screen::width;++x)
        if(model.pixels[y*Screen::width+x])ink.push_back({x,y});
    if(ink.empty())return false;
    const auto first=ink.front();
    auto index=[](Point p){return p.y*Screen::width+p.x;};
    for(int i=0;i<rows*Screen::width;++i){
        if(frame.pixels[i]!=model.pixels[index(first)])continue;
        int dx=i%Screen::width-first.x,dy=i/Screen::width-first.y;
        if(std::all_of(ink.begin(),ink.end(),[&](Point p){
            Point q{p.x+dx,p.y+dy};
            return q.x>=xmin&&q.x<xmax&&q.y>=0&&q.y<rows&&
                   frame.pixels[index(q)]==model.pixels[index(p)];
        }))return true;
    }
    return false;
}

inline Point buscarCueva(Recorrido& r,bool volver=false){
    auto& g=r.g;
    const auto& frame=g.screen;
    auto model=std::make_unique<Screen>(frame.palette,frame.mask,frame.font,frame.voiceFont,frame.voiceHeight);
    const auto& suit=lookout::departure::navigator;
    auto profile=[&](int cell,int xmin=0,int xmax=Screen::width,bool flip=false){
        // El brazo cambia la fase de muestreo de la cabeza. Probar los tres
        // orígenes posibles sin consultar la pose ni la posición del jugador.
        for(int arm:{6,2,10}){
            auto sprite=suit.cells.at(cell);
            sprite.x+=suit.cells.at(arm).dx;
            sprite.y-=suit.cells.at(arm).dy;
            // Solo cambia el dibujo al cruzar el umbral de una fila o columna.
            std::array<bool,256> changes{};
            changes[140]=changes[255]=true;
            auto thresholds=[&](int origin,int length){
                for(int i=0;i<length;++i){
                    int value=Screen::thresholds[Byte(origin+i)];
                    if(value<255)changes[value+1]=true;
                }
            };
            thresholds(128+(flip?1:-1)*std::abs(sprite.x),sprite.w);
            thresholds(128-std::abs(sprite.y),sprite.h);
            for(int scale=140;scale<=255;++scale)if(changes[scale]){
                model->pixels.fill(0);
                model->draw(suit.atlas,sprite,{100,80},flip,scale,0,0);
                if(visible(frame,*model,144,xmin,xmax))return true;
            }
        }
        // Dos entradas recortan el perfil frontal. Construir los patrones
        // desde el arte estático, sin preguntar qué sala o puerta está activa.
        if(!flip&&xmin==0&&xmax==Screen::width){
            struct Entrance { int id; Point origin,foot; int scale; };
            using namespace lookout::departure;
            for(auto entry:{Entrance{508,{144,24},{164,56},180},
                            Entrance{507,{272,24},{293,55},179}}){
                const auto& bitmap=maze::layers.at(entry.id).first;
                if(!bitmap.localMask)continue;
                model->composed.clear();
                model->overlayMask(*bitmap.localMask,entry.origin);
                model->pixels.fill(0);
                model->draw(suit.atlas,suit.cells.at(cell),entry.foot,false,entry.scale,0,1);
                int matched=0;
                for(int i=0;i<320*144;++i)if(auto p=model->pixels[i]){
                    if(p!=frame.pixels[i]){matched=0;break;}
                    ++matched;
                }
                if(matched>0)return true;
            }
        }
        return false;
    };
    // La animación de búsqueda empieza como el giro al fondo. La cabeza
    // solo indica un rumbo cuando mantiene el mismo perfil al terminar.
    bool fromDoor=profile(3,224,320,true);
    if(!fromDoor)r.check(profile(7),"Ver al navegante de frente al llegar");
    auto settle=[&](bool reflected){
        constexpr int cells[]={51,3,7,11};
        int previous=-1,stable=0;
        for(int i=0;i<120;++i){
            r.run(5);
            int side=-1;
            for(int j:{Left,Right,Front,Back}){
                if(profile(cells[j])||(reflected&&j<=Right&&profile(j==Left?3:51,224,320,true))){
                    side=j;break;
                }
            }
            if(side==previous)++stable;
            else{previous=side;stable=1;}
            if(stable>=4&&side>=0)return;
            if(side<0&&stable>=12)return; // Fuera de pantalla tras el paso inferior.
        }
        r.check(false,"Esperar un perfil estable del navegante");
    };
    settle(fromDoor);
    r.wait();
    auto readProfile=[&](bool reflected=false){
        int result=-1;
        for(int side:{Left,Right,Front,Back}){
            constexpr int cells[]={51,3,7,11};
            bool mirrored=reflected&&side<=Right&&profile(side==Left?3:51,224,320,true);
            if(mirrored||profile(cells[side])){
                r.check(result<0,"Ver un solo perfil del navegante");
                result=side;
            }
        }
        // Al salir del paso inferior la cabeza puede quedar fuera de pantalla.
        bool consult=!r.alterna||result<0;
        if(consult){
            // El botón secundario consulta la cabeza. Ir a deja intacto el inventario.
            r.item(311,0,true);
            r.dibujar();
            const auto& lines=lookout::departure::lines.at("mazeDirections");
            int message=-1;
            for(int side:{Left,Right,Front,Back}){
                // A422 ajusta las líneas al espacio disponible a ambos lados.
                // Probar cada reparto distinto sin leer la posición de Guybrush.
                std::vector<std::u32string> previous;
                for(int center=159;center<=240;++center){
                    auto rows=model->speechLines(lines.at(side),Screen::fixedSpeechWidth(center));
                    if(rows==previous)continue;
                    previous=std::move(rows);
                    model->pixels.fill(0);
                    model->actorSpeech(lines.at(side),{center,106},15);
                    if(!visible(frame,*model,144))continue;
                    r.check(message<0,"La pista debe indicar un solo lado");
                    message=side;
                    break;
                }
            }
            r.check(message>=0&&(result<0||message==result),"Contrastar la pista de inventario");
            result=message;
            r.wait();
        }
        r.check(result>=0,"Reconocer la orientación del navegante");
        if(r.observar)std::printf("PISTA %d %d %d\n",r.ciclos,result,int(consult));
        return result;
    };
    int side=readProfile(fromDoor);
    // Las dos rampas empiezan hacia el frente. Con la cabeza a la
    // izquierda se llega al paso alto y con ella en el centro al bajo.
    // Si la guía manda regresar por la unión, repetir a la misma altura.
    int y=side==Front&&!profile(7,0,136)?117:53;
    bool changedLevel=false;
    auto scan=[&](int step)->Point{
        model->pixels.fill(0xff000000);
        constexpr auto label=U"Ir a cueva";
        model->label(label,{(320-model->textWidth(label))/2,144},4);
        for(int x=step>0?311:8;x>=0&&x<320;x-=step){
            for(int row=12;row<144;row+=24){
                r.cursor(x,row);
                r.dibujar();
                if(std::equal(model->pixels.begin()+144*320,model->pixels.begin()+152*320,
                              frame.pixels.begin()+144*320))return {x,row};
            }
        }
        return {-1,-1};
    };
    // Si la rampa empieza en sentido contrario a la unión y no hay cueva
    // en pantalla, cruzar por la otra altura y buscar primero la más cercana.
    // Mantener un límite para detectar bucles y exigir el rótulo en cada paso.
    for(int i=0;!volver&&i<12&&side!=Back;++i){
        model->pixels.fill(0xff000000);
        constexpr auto paso=U"Ir a paso";
        model->label(paso,{(320-model->textWidth(paso))/2,144},4);
        auto atEdge=[&](int x){
            r.cursor(x,y);
            r.dibujar();
            return std::equal(model->pixels.begin()+144*320,model->pixels.begin()+152*320,
                              frame.pixels.begin()+144*320);
        };
        int x=side==Left?3:316;
        if(!atEdge(x)){
            if(side==Front&&atEdge(3))x=3;
            else{
                if(scan(16).x>=0)break;
                model->pixels.fill(0xff000000);
                model->label(paso,{(320-model->textWidth(paso))/2,144},4);
                x=x==3?316:3;
                y=y==53?117:53;
                if(!atEdge(x))break;
                changedLevel=true;
            }
        }
        r.go(x,y,39);
        settle(x==3);
        side=readProfile(x==3);
        // Junto a la unión puede señalar al fondo hacia el mismo paso.
        if(side==Back)side=x==3?Right:Left;
    }
    // Si hay dos puertas a la derecha, el mismo perfil lateral puede
    // señalar a cualquiera. Acercarse por el suelo a la más próxima y
    // volver a mirar la cabeza antes de entrar.
    if(!volver&&side==Right){
        auto first=scan(-16),last=scan(16);
        if(first.x>=0&&last.x-first.x>=64){
            r.go(first.x+16,58,39);
            // Al acercarse desde la derecha el brazo puede quedar reflejado.
            settle(true);
            side=readProfile(true);
            if(side==Back)return first;
            if(side==Right)return last;
        }
    }
    bool nearLeft=!volver&&side==Right&&profile(3,0,64);
    int step=side==Left||side==Back?-16:16;
    model->pixels.fill(0xff000000);
    constexpr auto label=U"Ir a cueva";
    model->label(label,{(320-model->textWidth(label))/2,144},4);
    auto begin=model->pixels.begin()+144*320,end=model->pixels.begin()+152*320;
    r.check(std::any_of(begin,end,[](Color pixel){return pixel!=0xff000000;}),"Rótulo de cueva legible");
    // Tras el paso inferior, comprobar si hay una cueva cercana a la derecha
    // del personaje antes de mirar al fondo de la sala.
    if(nearLeft){
        for(int x=64;x<136;x+=16){
            r.cursor(x,24);
            r.dibujar();
            if(std::equal(begin,end,frame.pixels.begin()+144*320))return {x,24};
        }
    }
    // Al desandar, el brazo reflejado al entrar por 538 identifica el este.
    // La guía puede indicar esa misma puerta. Las otras se buscan por el oeste.
    if(volver)step=fromDoor?16:-16;
    auto cave=scan(changedLevel?-step:step);
    if(cave.x>=0)return cave;
    r.check(false,"Localizar el rótulo Ir a cueva con el cursor");
    return {};
}
}
