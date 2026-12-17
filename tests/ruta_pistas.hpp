#pragma once

// Compara los píxeles de la pantalla con el texto de la interfaz. No lee la
// cola de diálogos, la lista de puertas ni la dirección interna del navegante.
namespace pistas {
using namespace isla;

inline bool visible(const Screen& frame,const Screen& model,int rows){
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
            return q.x>=0&&q.x<Screen::width&&q.y>=0&&q.y<rows&&
                   frame.pixels[index(q)]==model.pixels[index(p)];
        }))return true;
    }
    return false;
}

inline Point buscarCueva(Recorrido& r,bool volver=false){
    auto& g=r.g;
    r.page(3);
    r.click(166,193);
    g.draw();
    const auto& frame=g.screen;
    auto model=std::make_unique<Screen>(frame.palette,frame.mask,frame.font);
    const auto& lines=lookout::departure::lines.at("mazeDirections");
    int step=0;
    for(int side:{Left,Right,Front,Back}){
        model->pixels.fill(0);
        model->speech(lines.at(side),160,100,15);
        if(visible(frame,*model,144)){
            r.check(!step,"La pista debe indicar un solo lado");
            r.check(side==Left||side==Right,"Esta ruta requiere una pista horizontal");
            step=side==Left?-16:16;
        }
    }
    r.check(step!=0,"Leer una indicación lateral en la pantalla");
    r.wait();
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
