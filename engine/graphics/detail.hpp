#pragma once
#include "engine/core/inflate.hpp"
#include "engine/graphics/screen.hpp"
#include <cstring>

namespace isla::detail {
// El paquete se carga solo si se selecciona la presentación de alta resolución.
struct Texture {
    int w=0,h=0,channels=0;
    std::vector<Byte> bytes;
    // El bloque contiene las filas IDAT del PNG de 8 bits, sin entrelazar.
    // Se recuperan en el mismo búfer. La cabecera de cada fila aporta un byte
    // de margen, de modo que nunca se pisa un dato aún por leer.
    bool unpack(std::span<const Byte> compressed){
        const int pitch=w*channels;
        bytes.resize((pitch+1)*h);
        if(!inflatePixels(compressed,bytes))return false;
        for(int y=0;y<h;++y){
            auto* out=bytes.data()+y*pitch;
            auto* src=out+y;
            const Byte filter=*src++;
            if(filter>4)return false;
            for(int i=0;i<pitch;++i){
                int left=i>=channels?out[i-channels]:0,above=y?out[i-pitch]:0;
                int predictor=0;
                if(filter==1)predictor=left;
                else if(filter==2)predictor=above;
                else if(filter==3)predictor=(left+above)/2;
                else if(filter==4){
                    int diagonal=y&&i>=channels?out[i-pitch-channels]:0;
                    int a=std::abs(above-diagonal),b=std::abs(left-diagonal);
                    int c=std::abs(left+above-2*diagonal);
                    predictor=a<=b&&a<=c?left:b<=c?above:diagonal;
                }
                out[i]=Byte(src[i]+predictor);
            }
        }
        bytes.resize(pitch*h);
        return true;
    }
    Color at(int x,int y)const{
        if(x<0||y<0||x>=w||y>=h)return 0;
        const auto* p=bytes.data()+(y*w+x)*channels;
        return (Color(channels==4?p[3]:255)<<24)|(Color(p[0])<<16)|(Color(p[1])<<8)|p[2];
    }
};

class Bank {
    std::map<int,Texture> images;
public:
    const Texture* find(int id)const{
        auto i=images.find(id);
        return i==images.end()?nullptr:&i->second;
    }
    bool load(std::span<const Byte> data){
        if(data.size()<8||std::memcmp(data.data(),"ISLA4X02",8)!=0)return false;
        data=data.subspan(8);
        std::map<int,Texture> result;
        // Presupuesto para los lienzos y hojas RGBA del paquete HD (147 MiB).
        size_t remaining=152*1024*1024;
        while(!data.empty()){
            if(data.size()<12)return false;
            auto word=[&](int i){return unsigned(data[i])+(unsigned(data[i+1])<<8);};
            unsigned id=word(0),w=word(2),h=word(4),channels=word(6);
            unsigned n=word(8)|(word(10)<<16);
            data=data.subspan(12);
            if(!id||result.contains(id)||!w||!h||w>4096||h>4096||channels!=(id<100?3:4)||
                n>data.size()||w*h*channels>remaining)return false;
            remaining-=w*h*channels;
            Texture t{int(w),int(h),int(channels),{}};
            if(!t.unpack(data.first(n)))return false;
            data=data.subspan(n);
            result.emplace(id,std::move(t));
        }
        if(result.empty())return false;
        images.swap(result);
        return true;
    }
};

// Los anclajes miden los bordes coincidentes en la sala y en el dibujo.
// Se calculan una sola vez. Las tablas de recorrido y las máscaras no cambian.
struct Axis {
    std::vector<int> samples;
    Axis(int length,std::initializer_list<Point> anchors):samples(length*4){
        int x=0;
        for(auto p=anchors.begin();p+1<anchors.end();++p){
            int span=4*(p[1].x-p[0].x);
            for(;x<p[1].x*4&&x<int(samples.size());++x)
                samples[x]=p[0].y+((2*(x-p[0].x*4)+1)*(p[1].y-p[0].y))/(2*span);
        }
    }
};

struct Sheet {
    int id;
    int x,y,right,bottom;
    int pivot;
    int height=47;
    int lift=0;
    int width=0; // Cero conserva la proporción. Los objetos pueden tener una caja fija.
};

class Canvas:public Screen::Detail {
public:
    static constexpr int scale=4,w=Screen::width,h=Screen::height,width=w*scale,height=h*scale;
    Bank bank;
    std::vector<Color> pixels=std::vector<Color>(width*height);
protected:
    std::array<Color,w*h> previous{};
    std::vector<Color> layer=std::vector<Color>(w*h),half=std::vector<Color>(w*h*4);
    bool smooth=false;
    int panorama=0;
    int stride=0;
    std::vector<Color> backdrop;

    // Dos pasadas de Scale2x preservan los colores de las capas indexadas.
    // El cero es transparente, distinto del negro opaco de una silueta.
    static void enlarge(const Color* src,int sx,int sy,Color* dest,int pitch,bool overlay){
        for(int y=0;y<sy;++y){
            auto* p=src+y*sx;
            auto* q=dest+y*2*pitch;
            for(int x=0;x<sx;++x,p++,q+=2){
                auto e=*p,b=y?p[-sx]:e,d=x?p[-1]:e,f=x+1<sx?p[1]:e,g=y+1<sy?p[sx]:e;
                Color a0=e,a1=e,a2=e,a3=e;
                if(b!=g&&d!=f){
                    if(b==d)a0=b;
                    if(b==f)a1=b;
                    if(g==d)a2=g;
                    if(g==f)a3=g;
                }
                if(!overlay||a0)q[0]=a0;
                if(!overlay||a1)q[1]=a1;
                if(!overlay||a2)q[pitch]=a2;
                if(!overlay||a3)q[pitch+1]=a3;
            }
        }
    }
    void flush(const Screen& s){
        bool any=false;
        for(int i=0;i<w*h;++i){
            if(written[i]||previous[i]!=s.pixels[i]){
                layer[i]=s.pixels[i];
                any=true;
            }else layer[i]=0;
        }
        if(!any)return;
        enlarge(layer.data(),w,h,half.data(),2*w,false);
        enlarge(half.data(),2*w,2*h,pixels.data(),width,true);
    }
    void buildBackdrop(int id,const Axis& xs,const Axis& ys){
        const auto& t=*bank.find(id);
        panorama=id;
        stride=int(xs.samples.size());
        backdrop.resize(stride*ys.samples.size());
        auto* out=backdrop.data();
        for(int v:ys.samples)for(int u:xs.samples)*out++=t.at(u,v);
    }
    // Descarta únicamente la copia de baja resolución del objeto sustituido,
    // sin borrar otro objeto superpuesto fuera del rectángulo.
    void acceptTile(const Screen& s,Bitmap src,Point at,int top){
        int x0=std::max(0,at.x-s.camera),x1=std::min(w,at.x-s.camera+src.width);
        if(x0>=x1)return;
        for(int y=std::max(0,at.y+top);y<std::min(h,at.y+top+src.height);++y){
            int i=y*w+x0;
            std::copy_n(s.pixels.data()+i,x1-x0,previous.data()+i);
            std::fill_n(written.data()+i,x1-x0,0);
        }
    }
    void prepare(const Screen& s,int top,int camera,int rows){
        if(top<0||top+rows>h||camera<0||camera*scale+width>stride||
            rows*scale*size_t(stride)>backdrop.size())return;
        recording=true;
        if(top||top+rows<h)std::fill(pixels.begin(),pixels.end(),0xff000000);
        for(int row=0;row<rows*scale;++row){
            auto* src=backdrop.data()+row*stride+camera*scale;
            std::copy_n(src,width,pixels.data()+(top*scale+row)*width);
        }
        checkpoint(s);
    }
    struct Unchanged {
        Color operator()(Color color,int,int,int,int)const{return color;}
    };
    // Los contornos HD pueden afinar un plano de baja resolución. Las
    // coordenadas son absolutas de la sala, antes de aplicar la cámara.
    virtual bool covered(const Screen& s,const Byte* mask,int x,int y)const{
        return x>=0&&x<s.mask.width*scale&&mask[(y/scale)*s.mask.width+x/scale];
    }
    template<class Paint=Unchanged>
    void blit(const Screen& s,Sheet cell,Point feet,bool flip,int size,int top,int depth,Paint paint={}){
        auto* tex=bank.find(cell.id);
        int sh=cell.bottom-cell.y,sw=cell.right-cell.x;
        if(!tex||size<=0||sh<=0||sw<=0)return;
        auto* mask=s.plane(depth);
        int dh=std::max(1,(cell.height*size*scale+127)/255);
        int dw=cell.width?(cell.width*size*scale+127)/255:(dh*sw+sh/2)/sh;
        int pivot=cell.width?(dw*(cell.pivot-cell.x)+sw/2)/sw:(dh*(cell.pivot-cell.x)+sh/2)/sh;
        int left=(feet.x-s.camera)*scale+2-(flip?dw-pivot:pivot);
        int base=(feet.y+1)*scale-cell.lift*size*scale/255;
        for(int row=0;row<dh;++row){
            int y=base-dh+row;
            if(y<0||y>=s.mask.height*scale||y+top*scale<0||y+top*scale>=height)continue;
            int v=cell.y+(2*row+1)*sh/(2*dh);
            for(int col=0;col<dw;++col){
                int x=left+(flip?dw-1-col:col);
                if(x<0||x>=width)continue;
                if(mask&&covered(s,mask,x+s.camera*scale,y))continue;
                int u=cell.x+(2*col+1)*sw/(2*dw);
                Color color=tex->at(u,v);
                if((color>>24)<155)continue;
                color=paint(color|0xff000000,u,v,x+s.camera*scale,y);
                if(color)pixels[(y+top*scale)*width+x]=color;
            }
        }
    }
public:
    void checkpoint(const Screen& s)override{
        previous=s.pixels;
        written.fill(0);
    }
    void reset(){recording=false;smooth=false;}
    const Color* present(const Screen& s){
        if(recording)flush(s);
        else if(smooth){
            enlarge(s.pixels.data(),w,h,half.data(),w*2,false);
            enlarge(half.data(),w*2,h*2,pixels.data(),width,false);
        }else{
            // Fuera de las salas con arte alternativo la cuadrícula se conserva intacta.
            for(int y=0;y<h;++y){
                Color* line=pixels.data()+y*width*scale;
                for(int x=0;x<w;++x)std::fill_n(line+x*scale,scale,s.pixels[y*w+x]);
                for(int i=1;i<scale;++i)std::copy_n(line,width,line+i*width);
            }
        }
        return pixels.data();
    }
};
}
