#pragma once
#include "game/rooms/isla.hpp"

namespace lookout::pier {
// La sala 42 no desplaza la cámara. Una celda reflejada que empiece
// justo en X=320 escribe en la columna cero de la línea siguiente.
// El búfer de trabajo y la franja visible se actualizan por separado.
struct WaterMargin {
    static constexpr int height=144;
    struct Rows {
        int begin=height,end=0;
        void add(int first,int last){
            begin=std::min(begin,std::max(first,0));
            end=std::max(end,std::min(last,height));
        }
    };
    // Cero deja ver el fondo. El resto es un índice de paleta más uno.
    using Column=std::array<unsigned short,height>;
    Column back{},front{};
    std::array<Rows,5> previous{};
    std::array<bool,5> pending{};
    Rows dirty,actorRows;
    bool touched=false;
    void begin(){
        // Las olas de LS 202 se sustituyen en todos los ciclos.
        dirty={40,48};
        for(auto& area:previous){
            // E348 restaura toda la altura anterior del traje si alguna de
            // sus celdas había marcado la primera franja de ocho píxeles.
            for(int y=area.begin;y<area.end;++y)back[y]=0;
            dirty.add(area.begin,area.end);
            area={};
        }
    }
    void end(){
        for(int y=dirty.begin;y<dirty.end;++y)front[y]=back[y];
    }
    void actor(int id){
        // E474 no retira la marca si 2E96 sigue en FF porque ninguna
        // celda quedó en pantalla. El primer dibujo visible la reanuda.
        int i=id-3;
        if(touched||pending[i]){
            pending[i]=actorRows.end<=actorRows.begin;
            if(!pending[i])previous[i]=actorRows;
        }
        touched=false;
        actorRows={};
    }
    void cell(Bitmap atlas,Cell c,Point origin,bool flip,int depth){
        int x=origin.x+(flip?-c.x:c.x),y=origin.y+c.y;
        int left=flip?x-c.w:x,right=flip?x:x+c.w;
        // E4C6 marca las franjas antes de recortar en E0F0.
        if(left/8<=0&&right/8>=0){
            dirty.add(y,y+c.h);
            touched=true;
        }
        if(left>=Screen::width||right<=0)return;
        actorRows.add(y,y+c.h);
        if(flip&&x==Screen::width)++y;
        int col=flip?(x==Screen::width?0:x):-x;
        if(col<0||col>=c.w)return;
        const auto mask=sea::scene.mask;
        for(int row=0;row<c.h;++row){
            int py=y+row;
            if(py<0||py>=height)continue;
            if(depth&&mask.pixels[py*mask.width])continue;
            auto pixel=atlas.pixels[(c.v+row)*atlas.width+c.u+col];
            if(pixel)back[py]=1+(atlas.colors?atlas.colors[pixel]:pixel);
        }
    }
    void costume(const Actor& actor,const Costume& suit,int first=0,const Byte* colors=nullptr,int depth=0){
        auto atlas=suit.atlas;
        if(colors)atlas.colors=colors;
        Point offset{};
        for(int index:actor.sampleLayers(suit,first))if(index>=0)
            cell(atlas,suit.cells.at(index).positioned(offset),actor.pos,actor.facing==Left&&!suit.keepOrientation,depth);
    }
    void draw(Screen& screen)const{
        for(int y=0;y<height;++y){
            if(!front[y]&&!back[y])continue;
            int at=y*Screen::width;
            screen.pixels[at]=front[y]?screen.inkColor(front[y]-1):screen.roomPixel(sea::scene.background.pixels[at]);
        }
    }
};
}
