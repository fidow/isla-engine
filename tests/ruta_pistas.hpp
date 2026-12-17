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
    auto profile=[&](int cell,int xmin=0,int xmax=Screen::width,bool flip=false){
        // Probar cada tamaño rasterizado una sola vez. Las celdas miden
        // 8 × 10 o 10 × 10 y pueden cambiar de ancho antes que de alto.
        auto sprite=suit.cells.at(cell);
        Point last{};
        for(int scale=140;scale<=255;++scale){
            Point size{sprite.w*scale/255,sprite.h*scale/255};
            if(size==last)continue;
            last=size;
            model->pixels.fill(0);
            model->draw(suit.atlas,sprite,{100,80},flip,scale,0,0);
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
        for(int cell:{53,7,52,51}){
            r.check(profile(cell),"Completar el giro hacia la izquierda");
            r.run(5);
        }
    }else r.run(20);
    r.wait(); // La primera entrada también muestra una explicación automática.
    bool left=profile(51),right=profile(3);
    r.check(left!=right&&left==extended,"Reconocer un solo perfil del navegante");
    int step=left?-16:16;
    if(!r.alterna){
        r.click(166,193);
        g.draw();
        const auto& lines=lookout::departure::lines.at("mazeDirections");
        int message=0;
        for(int side:{Left,Right,Front,Back}){
            model->pixels.fill(0);
            model->speech(lines.at(side),160,100,15);
            if(visible(frame,*model,144)){
                r.check(!message,"La pista debe indicar un solo lado");
                r.check(side==Left||side==Right,"Esta ruta requiere una pista horizontal");
                message=side==Left?-16:16;
            }
        }
        r.check(message!=0,"Leer una indicación lateral en la pantalla");
        r.check(step==message,"El perfil del navegante concuerda con la frase");
        r.wait();
    }
    // Si la cabeza ya está junto al borde izquierdo y mira hacia fuera,
    // cruzar el paso superior. La cueva contigua devuelve al vestíbulo.
    if(!volver&&left&&profile(51,0,64)){
        model->pixels.fill(0xff000000);
        constexpr auto paso=U"Ir a paso";
        model->label(paso,{(320-model->textWidth(paso))/2,144},4);
        g.actions.cursor={3,53};
        g.draw();
        r.check(std::equal(model->pixels.begin()+144*320,model->pixels.begin()+153*320,
                           frame.pixels.begin()+144*320),"Leer la orden para cruzar el paso");
        r.go(3,53,39);
        r.run(60);
        // El cuerpo mira a la izquierda tras caminar. El traje 92 refleja la celda 3.
        r.check(profile(3,256,320,true),"Ver al navegante en el otro extremo tras el cruce");
    }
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
