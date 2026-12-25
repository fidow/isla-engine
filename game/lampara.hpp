#pragma once
#include "engine/graphics/detail.hpp"
#include <algorithm>
#include <array>
#include <cmath>

namespace lookout {
// OC 335–340. La cadena, los dos aros, las seis candelas y el remate
// comparten el giro del pirata. Coordenadas en píxeles HD de la sala 28.
class BarLamp {
    using Canvas=isla::detail::Canvas;
    using Color=isla::Color;
    using Point=isla::Point;
    static constexpr int center=711;
    const Color* room;
    Color* out;
    int stride,left,up,phase;
    struct View {double c,s;};
    // Coseno y seno a partir de −16°, con un paso de 60° por vista.
    // La segunda media vuelta intercambia los planos delantero y trasero.
    static constexpr View views[]={
        {.961262,-.275637},{.719340,.694658},{-.241922,.970296},
        {-.961262,.275637},{-.719340,-.694658},{.241922,-.970296}
    };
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
        for(int y=0;y<110;++y){
            int edge=std::clamp(658+y*2/3,702,730);
            if(edge>702)strip(y,702,edge,-40,-60);
            strip(y,edge,729,56,0);
        }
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
            strip(y,683,779,0,y<230?95:52);
            if(y<232)strip(y,779,813,35,0);
            else if(y<245)strip(y,779,790,38,0);
        }
        for(int y=259;y<280;++y){
            int span=y<263?13:y<273?10:282-y;
            strip(y,center-span,center+span+1,0,52);
        }
    }

    // Eslabones de sección redonda. Al girar, el arco de un eslabón
    // atraviesa el hueco del siguiente, de modo que no hay un orden de
    // dibujo único. Guardar la profundidad solo en la franja de la cadena.
    void chain(){
        constexpr Color steel[]={0xff090708,0xff141317,0xff27232a,0xff393945,
            0xff50505d,0xff777782,0xffb8b8ba,0xffe6e9e9,0xfffffbe4};
        constexpr Color brass[]={0xff110702,0xff251004,0xff3d1c03,0xff592a04,
            0xff793e05,0xff995d14,0xffbd812e,0xffecab43,0xffffd875};
        static const auto circle=[]{
            std::array<View,64> points{};
            for(int j=0;j<64;++j){
                double a=j*6.283185307179586/64;
                points[j]={std::cos(a),std::sin(a)};
            }
            return points;
        }();
        isla::Byte depth[156][32]={};
        // El plano de los eslabones pares es perpendicular al de los impares.
        for(int i=0;i<13;++i){
            bool hook=i==11;
            int cy=hook?122:i==12?141:11*i-4;
            int cx=center+std::max(0,(121-cy)/30);
            int r=hook?3:2;
            auto color=hook?brass:steel;
            View plane=i%2?view:View{-view.s,view.c};
            int rx=hook?9:6,ry=hook?11:i==12?12:9;
            for(auto [u,v]:circle){
                double z=rx*u*plane.s;
                int x0=cx+int(std::lround(rx*u*plane.c));
                int y0=cy+int(std::lround(ry*v+.17*z));
                int surface=64+int(std::lround(z*4))+r*r+r;
                for(int dy=-r;dy<=r;++dy)for(int dx=-r;dx<=r;++dx){
                    int y=y0+dy,x=x0+dx;
                    int d=dx*dx+dy*dy;
                    if(y<0||y>=156||x<center-16||x>=center+16||d>r*r+r)continue;
                    int front=surface-d;
                    auto& seen=depth[y][x-center+16];
                    if(front<=seen)continue;
                    seen=isla::Byte(front);
                    int shade=5-(6*d)/(r*r+r)-dx-dy/2+int(z*.30);
                    if(u>.96&&std::abs(v)<.18)shade-=2; // Junta del eslabón.
                    put(x,y,color[std::clamp(shade,0,8)]);
                }
            }
        }
    }

    // Secciones octogonales del vástago y la punta labrada del aro.
    // Proyectar las caras visibles, con rebordes y un lado más oscuro.
    void brassSection(int y,int a,int b,int light){
        constexpr Point octagon[]={{10,0},{7,7},{0,10},{-7,7},{-10,0},
            {-7,-7},{0,-10},{7,-7},{10,0}};
        constexpr Color color[]={0xff100602,0xff210e01,0xff301401,0xff411f03,
            0xff572806,0xff703709,0xff854a12,0xffa76216,0xffc28a36,0xfff0b955};
        auto rotate=[&](Point p){
            return Point{int(std::lround((p.x*a*view.c-p.y*b*view.s)/10)),
                int(std::lround((p.x*a*view.s+p.y*b*view.c)/10))};
        };
        auto from=rotate(octagon[0]);
        for(int i=0;i<8;++i){
            auto to=rotate(octagon[i+1]);
            int width=from.x-to.x;
            if(width>0){
                int shade=light+std::clamp(3*(from.y-to.y)/width,-3,3)+(i==1?1:i==6?-1:0);
                for(int x=to.x;x<=from.x;++x){
                    int z=to.y+(x-to.x)*(from.y-to.y)/width;
                    int edge=(x==to.x?1:0)-(x==from.x||i==4?2:0);
                    put(center+x,y+z/6,color[std::clamp(shade+edge,0,9)]);
                }
            }
            from=to;
        }
    }
    // Nervios de latón bajo el aro. Los que se acercan cruzan la
    // copa del remate, los del lado opuesto quedan detrás.
    void ribs(bool front){
        constexpr Color bronze[]={0xff160802,0xff3f1f04,0xff8a4c10,0xff582702,
            0xff351501,0xff230f03,0xff100602};
        constexpr Point ends[]={{-74,0},{37,25},{37,-25}};
        for(Point end:ends){
            double x=end.x*view.c-end.y*view.s;
            double z=end.x*view.s+end.y*view.c;
            if((z>0)!=front)continue;
            for(int t=0;t<=80;++t){
                double k=t/80.;
                int px=center+int(std::lround(x*k));
                int py=264+int(std::lround(.21*k*z-25*k*k));
                for(int j=0;j<7;++j)for(int col=-1;col<=1;++col)
                    put(px+col,py+j,bronze[front?j:std::min(j+2,6)]);
            }
        }
    }
    void pendant(){
        for(int y=239;y<251;++y)brassSection(y,22,12,y==248?5:1);
        for(int i=0;i<8;++i)brassSection(251+i,20-i,11-i/2,i==0?5:i<6?3:1);
        for(int i=0;i<11;++i)brassSection(259+i,10-i/4,5,i==1?4:3);
        for(int i=0;i<10;++i)brassSection(270+i,10-i,6-i/2,i==1?5:2);
    }
    void spindle(){
        for(int y=155;y<241;++y){
            bool band=y<171||y>=228;
            int v=y<171?y-166:y-228;
            brassSection(y,band?8:6,band?6:5,band?(v==1?5:v>=0&&v<4?3:1):3);
        }
    }

    // Proyección de la circunferencia elíptica en el plano horizontal.
    // En cada columna sus dos intersecciones dan el arco del fondo y
    // el del primer plano, con distinto brillo en los cantos.
    void hoop(bool upper,bool front){
        double a=upper?58:74,b=upper?17:29;
        double r2=a*a*view.c*view.c+b*b*view.s*view.s;
        double slope=(a*a-b*b)*view.s*view.c/r2;
        int radius=int(std::sqrt(r2));
        constexpr Color bronze[]={0xff271004,0xff78420d,0xffc18a32,0xff6e3b09,
            0xff240c01,0xff230f02,0xff381802,0xff482102,0xff3d1c02,0xff2b1301,
            0xff150600,0xff080200};
        for(int x=-radius;x<=radius;++x){
            double z=slope*x+(front?1:-1)*a*b*std::sqrt(r2-x*x)/r2;
            int y=(upper?150:233)+int(std::lround(z*.21));
            double sheen=std::cos(.095*x)*view.c-std::sin(.095*x)*view.s;
            int light=(front?205:150)+int(45*sheen)-(x*x*54)/(radius*radius);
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
        {Upper,-58,0,148,{657,140},28,5,12},{Upper,58,0,148,{766,137},25,5,12},
        {Inner,-36,27,233,{674,238},38,5,10},{Inner,36,-27,233,{747,239},37,5,10},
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
            if((l.level==Upper)!=upper)continue;
            bool ahead=depth>0;
            // En el OC 338 el brazo con la botella rebasa el plato exterior.
            if(phase==3&&l.level==Outer)ahead=false;
            if(ahead==front)candle(l,depth);
        }
    }
public:
    BarLamp(const Color* backdrop,int pitch,Color* pixels,int camera,int top,int frame):
        room(backdrop),out(pixels),stride(pitch),left(camera*Canvas::scale),up(top*Canvas::scale),
        phase(frame),view(views[frame]){}
    template<class Rider> void draw(Rider rider){
        scenery();
        ribs(false);
        pendant();
        ribs(true);
        hoop(false,false);
        candles(false,false);
        hoop(true,false);
        candles(true,false);
        chain();
        hoop(true,true);
        candles(true,true);
        bool behind=phase>=1&&phase<=3;
        if(behind)rider();
        spindle();
        hoop(false,true);
        if(!behind)rider();
        candles(false,true);
    }
};
}
