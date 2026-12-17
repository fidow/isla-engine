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
    r.page(3);
    const auto& frame=g.screen;
    auto model=std::make_unique<Screen>(frame.palette,frame.mask,frame.font);
    const auto& suit=lookout::departure::navigator;
    auto profile=[&](int cell,int xmin=0,int xmax=Screen::width){
        // Probar cada tamaño rasterizado una sola vez. Las celdas miden
        // 8 × 10 o 10 × 10 y pueden cambiar de ancho antes que de alto.
        auto sprite=suit.cells.at(cell);
        Point last{};
        for(int scale=140;scale<=255;++scale){
            Point size{sprite.w*scale/255,sprite.h*scale/255};
            if(size==last)continue;
            last=size;
            model->pixels.fill(0);
            model->draw(suit.atlas,sprite,{100,80},false,scale,0,0);
            if(visible(frame,*model,144,xmin,xmax))return true;
        }
        return false;
    };
    // Al entrar de frente, las acciones 13 y 14 comparten siete imágenes.
    // Verificarlas antes de identificar a qué lado termina mirando.
    for(int cell:{7,52,51,50,11,49,3}){
        g.draw();
        r.check(profile(cell),"Ver los fotogramas del giro al entrar en la cueva");
        r.run(5);
    }
    bool extended=profile(53);
    if(extended){
        for(int cell:{53,7}){
            r.check(profile(cell),"Continuar el giro del navegante");
            r.run(5);
        }
        bool turn=profile(52);
        r.run(5);
        r.check(profile(turn?51:7),"Completar el giro hacia la izquierda o al frente");
        r.run(5);
    }else r.run(20);
    r.wait();
    auto readProfile=[&]{
        int result=-1;
        for(int side:{Left,Right,Front,Back}){
            constexpr int cells[]={51,3,7,11};
            if(profile(cells[side])){
                r.check(result<0,"Ver un solo perfil del navegante");
                result=side;
            }
        }
        r.check(result>=0,"Reconocer la orientación del navegante");
        if(!r.alterna){
            r.click(166,193);
            g.draw();
            const auto& lines=lookout::departure::lines.at("mazeDirections");
            int message=-1;
            for(int side:{Left,Right,Front,Back}){
                model->pixels.fill(0);
                model->speech(lines.at(side),160,100,15);
                if(visible(frame,*model,144)){
                    r.check(message<0,"La pista debe indicar un solo lado");
                    message=side;
                }
            }
            r.check(message==result,"El perfil del navegante concuerda con la frase");
            r.wait();
        }
        return result;
    };
    int side=readProfile();
    r.check(extended==(side==Left||side==Front),"Duración del giro al entrar");
    // En el lado oeste la entrada queda sola. Según el lugar de aparición
    // se baja por la rampa de la izquierda o por la del centro.
    if(!volver&&(side==Front||side==Right)){
        int y=side==Front&&!profile(7,0,136)?117:53;
        model->pixels.fill(0xff000000);
        constexpr auto paso=U"Ir a paso";
        model->label(paso,{(320-model->textWidth(paso))/2,144},4);
        g.actions.cursor={316,y};
        g.draw();
        bool crossing=std::equal(model->pixels.begin()+144*320,model->pixels.begin()+153*320,
                                 frame.pixels.begin()+144*320);
        if(crossing){
            r.go(316,y,39);
            r.run(60);
            side=readProfile();
            r.check((side==Back&&profile(11,0,64))||(side==Right&&profile(3,0,64)),
                    "Ver al navegante en el otro extremo tras el cruce");
        }
    }
    int step=side==Left||side==Back?-16:16;
    model->pixels.fill(0xff000000);
    constexpr auto label=U"Ir a cueva";
    model->label(label,{(320-model->textWidth(label))/2,144},4);
    auto begin=model->pixels.begin()+144*320,end=model->pixels.begin()+153*320;
    r.check(std::any_of(begin,end,[](Color pixel){return pixel!=0xff000000;}),"Rótulo de cueva legible");
    // Explorar desde el extremo indicado. Para volver, buscar en el opuesto.
    if(volver)step=-step;
    for(int x=step>0?311:8;x>=0&&x<320;x-=step){
        for(int y=12;y<144;y+=24){
            g.actions.cursor={x,y};
            g.draw();
            if(std::equal(begin,end,frame.pixels.begin()+144*320))return {x,y};
        }
    }
    r.check(false,"Localizar el rótulo Ir a cueva con el cursor");
    return {};
}
}
