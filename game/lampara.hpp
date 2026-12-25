#pragma once
#include "engine/graphics/detail.hpp"
#include <algorithm>
#include <cmath>

namespace lookout {
// OC 335–340. Dos aros de latón y seis candelas giran alrededor del
// enganche de la cadena. Todas las medidas son píxeles HD de la sala 28.
class BarLamp {
    using Canvas=isla::detail::Canvas;
    using Color=isla::Color;
    using Point=isla::Point;
    static constexpr int center=711;
    const Color* room;
    Color* out;
    int stride,left,up,phase;
    struct View {double c,s;};
    // Los dos brazos se ven de frente, en tres cuartos y de canto.
    // La segunda media vuelta intercambia los planos delantero y trasero.
    static constexpr View views[]={{1,0},{.83,.56},{.37,.93},{-1,0},{-.83,-.56},{-.37,-.93}};
    View view;
    Color source(int x,int y)const{return room[y*stride+x];}
    void put(int x,int y,Color color){
        x-=left;
        y+=up;
        if(x>=0&&x<Canvas::width&&y>=0&&y<Canvas::height)out[y*Canvas::width+x]=color;
    }

    // El panorama de la taberna desierta incluye la lámpara en reposo.
    // Al girar se ven el techo, el travesaño y la pared detrás de sus
    // brazos. Continuar cada superficie con su propia textura de la sala.
    void scenery(){
        auto strip=[&](int y,int first,int last,int dx,int dy){
            for(int x=first;x<last;++x)put(x,y,source(x+dx,y+dy));
        };
        for(int y=110;y<165;++y){
            int beam=618+y*2/3;
            strip(y,642,beam-6,-93,0);
            strip(y,beam-6,beam+40,-69,-105);
            strip(y,beam+40,783,78,0);
        }
        for(int y=165;y<188;++y){
            strip(y,620,670,-64,0);
            strip(y,687,735,-142,0);
            strip(y,756,805,58,0);
        }
        for(int y=188;y<259;++y){
            int start=y<225?610:y<233?627:y<243?631+y-233:640+(y-243)*2;
            strip(y,start,665,58,95);
            strip(y,665,683,13,90);
            strip(y,683,779,-4,95);
            if(y<232)strip(y,779,813,35,0);
            else if(y<245)strip(y,779,790,38,0);
        }
        for(int y=110;y<135;++y){
            int span=y<114?9:y<130?12:7;
            strip(y,center-span,center+span+1,0,0);
        }
        for(int y=250;y<259;++y){
            int span=269-y;
            strip(y,center-span,center+span+1,0,0);
        }
    }

    // Proyección de la circunferencia elíptica en el plano horizontal.
    // En cada columna sus dos intersecciones dan el arco del fondo y
    // el del primer plano, con distinto brillo en los cantos.
    void hoop(bool upper,bool front){
        double a=upper?54:74,b=upper?17:29;
        double r2=a*a*view.c*view.c+b*b*view.s*view.s;
        double slope=(a*a-b*b)*view.s*view.c/r2;
        int radius=int(std::sqrt(r2));
        constexpr Color bronze[]={0xff271004,0xff78420d,0xffc18a32,0xff6e3b09,
            0xff240c01,0xff230f02,0xff381802,0xff482102,0xff3d1c02,0xff2b1301,
            0xff150600,0xff080200};
        for(int x=-radius;x<=radius;++x){
            double z=slope*x+(front?1:-1)*a*b*std::sqrt(r2-x*x)/r2;
            int y=(upper?150:233)+int(std::lround(z*.21));
            int light=(front?205:150)+int(45*std::cos(.095*x+phase))-(x*x*54)/(radius*radius);
            for(int i=0;i<12;++i){
                auto c=bronze[i];
                auto tint=[&](int bit){return (((c>>bit)&255)*light>>8)<<bit;};
                put(center+x,y+i,0xff000000|tint(16)|tint(8)|tint(0));
            }
        }
    }
    enum Level {Upper,Inner,Outer};
    struct Light {Level level;int arm,offset,base;Point wick;int height,width,pan;};
    static constexpr Light lights[]={
        {Upper,-54,0,148,{657,140},28,5,12},{Upper,54,0,148,{766,137},25,5,12},
        {Inner,-36,20,233,{674,238},38,5,10},{Inner,36,20,233,{747,239},37,5,10},
        {Outer,-80,0,212,{631,211},44,6,16},{Outer,80,0,212,{792,213},43,6,16}
    };
    void candle(const Light& lamp,double depth){
        int cx=center+int(std::lround(lamp.arm*view.c-lamp.offset*view.s));
        int cy=lamp.base+int(std::lround(.17*depth));
        // Pie con plato y borde de latón. Los brazos largos se curvan hacia el aro.
        if(lamp.level==Outer){
            int side=cx<center?1:-1;
            for(int j=0;j<26;++j)for(int dx=-5;dx<=5;++dx)
                put(cx+side*j*j/52+dx,cy+4+j,source(center+dx,207+j));
        }
        for(int y=-3;y<=10;++y){
            int span=lamp.pan-(y<0?-2*y:y>4?y-4:0);
            for(int x=-span;x<=span;++x){
                Color c=source(631+x*16/lamp.pan,212+y);
                put(cx+x,cy+y,c);
            }
        }
        // Velas de la propia lámpara. Mantener la vertical de la llama
        // aunque el brazo que la transporta se acerque a la cámara.
        for(int i=0;i<lamp.height;++i){
            int span=i<5?2:i<14?5:i<17?3:lamp.width;
            for(int x=-span;x<=span;++x){
                auto c=source(lamp.wick.x+x,lamp.wick.y-lamp.height+1+i);
                put(cx+x,cy-lamp.height+1+i,c);
            }
        }
    }
    void candles(bool upper,bool front){
        for(const auto& l:lights){
            double depth=l.arm*view.s+l.offset*view.c;
            if((l.level==Upper)==upper&&(depth>0)==front)candle(l,depth);
        }
    }
public:
    BarLamp(const Color* backdrop,int pitch,Color* pixels,int camera,int top,int frame):
        room(backdrop),out(pixels),stride(pitch),left(camera*Canvas::scale),up(top*Canvas::scale),
        phase(frame),view(views[frame]){}
    template<class Rider> void draw(Rider rider){
        scenery();
        hoop(false,false);
        candles(false,false);
        hoop(true,false);
        candles(true,false);
        for(int y=129;y<157;++y)for(int x=706;x<717;++x)put(x,y,source(x,std::min(y,154)));
        hoop(true,true);
        candles(true,true);
        bool behind=phase>=1&&phase<=3;
        if(behind)rider();
        for(int y=163;y<241;++y)for(int x=705;x<718;++x)
            put(x,y,source(x,std::clamp(y,170,231)));
        hoop(false,true);
        if(!behind)rider();
        candles(false,true);
    }
};
}
