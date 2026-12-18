#pragma once
#include "engine/core/types.hpp"
namespace isla {
struct Screen {
    static constexpr int width=320,height=200;
    std::array<Color,width*height> pixels{};
    const Color* palette;
    Bitmap mask;
    const Font& font;
    int camera=0;
    bool mode4=false,ega=false;
    const Byte* egaPairs=nullptr;
    // Un par SP viaja con el píxel durante la composición y las transiciones.
    // Los colores ARGB opacos de la interfaz y los fondos RGB pasan intactos.
    static constexpr Color pairTag=0x00e60000u;
    Color inkColor(int index)const{
        return ega&&egaPairs?pairTag|egaPairs[index]:palette[index];
    }
    void expandEga(Color* output)const{
        static constexpr Color colors[]={
            0xff000000,0xff0000aa,0xff00aa00,0xff00aaaa,0xffaa0000,0xffaa00aa,0xffaa5500,0xffaaaaaa,
            0xff555555,0xff5555ff,0xff55ff55,0xff55ffff,0xffff5555,0xffff55ff,0xffffff55,0xffffffff
        };
        for(int y=0;y<height;++y){
            const int odd=y&1;
            for(int x=0;x<width;++x,output+=2){
                Color c=pixels[y*width+x];
                if((c&0xffffff00u)==pairTag){
                    output[odd]=colors[(c>>4)&15];
                    output[1-odd]=colors[c&15];
                }else output[0]=output[1]=c;
            }
        }
    }
    static constexpr Byte normalLights=11,roomLight=2,actorColors=8;
    Byte lights=normalLights;
    void resetLights(){lights=normalLights;}
    const Byte* roomColors=nullptr;
    Color roomPixel(Byte index)const{
        if(!(lights&roomLight))return inkColor(0);
        return inkColor(roomColors&&index<16?roomColors[index]:index);
    }
    // Copias de trabajo en coordenadas de sala. Nunca se modifica el fondo compartido.
    std::vector<std::vector<Byte>> composed;
    // El primer plano reemplaza los píxeles, pero deja intacto el contexto
    // de la sala que recibirá la siguiente orden del jugador.
    class FullScreen {
        Screen& screen;
        const Color* palette;
        Bitmap mask;
        int camera;
        const Byte *roomColors,*pairs;
        std::vector<std::vector<Byte>> composed;
    public:
        FullScreen(Screen& s,const Color* colors,Bitmap foreground={}):
            screen(s),palette(s.palette),mask(s.mask),camera(s.camera),roomColors(s.roomColors),pairs(s.egaPairs){
            composed.swap(s.composed);
            s.palette=colors;s.mask=foreground;s.camera=0;s.egaPairs=nullptr;
        }
        FullScreen(const FullScreen&)=delete;
        FullScreen& operator=(const FullScreen&)=delete;
        ~FullScreen(){
            screen.palette=palette;screen.mask=mask;screen.camera=camera;screen.roomColors=roomColors;screen.egaPairs=pairs;
            composed.swap(screen.composed);
        }
    };
    void overlayMask(const Bitmap& patch,Point at){
        const int left=std::max(0,at.x),right=std::min(mask.width,at.x+patch.width);
        const int first=std::max(0,at.y),end=std::min(mask.height,at.y+patch.height);
        if(left>=right||first>=end)return;
        const Bitmap* base=&mask;
        auto layer=&patch;
        for(size_t i=0;base&&layer&&base->pixels;++i){
            if(i==composed.size())composed.emplace_back();
            auto& dst=composed[i];
            if(dst.empty())dst.assign(base->pixels,base->pixels+mask.width*mask.height);
            for(int y=first;y<end;++y){
                auto src=layer->pixels+(y-at.y)*patch.width+(left-at.x);
                std::copy_n(src,right-left,dst.data()+y*mask.width+left);
            }
            base=base->nextPlane;
            layer=layer->nextPlane;
        }
    }
    const Byte* plane(int depth)const{
        if(depth<=0)return nullptr;
        const Bitmap* base=&mask;
        size_t i=0;
        while(--depth&&base->nextPlane){base=base->nextPlane;++i;}
        return i<composed.size()&&!composed[i].empty()?composed[i].data():base->pixels;
    }
    Screen(const Color* colors,Bitmap foreground,const Font& f):palette(colors),mask(foreground),font(f){}
    void background(Bitmap bg,int top,bool localMode4=false) {
        egaPairs=bg.egaPairs;
        roomColors=mode4||localMode4?bg.mode4Colors:nullptr;
        for(auto& plane:composed)plane.clear();
        pixels.fill(0xff000000);
        const int visible=std::min(bg.width-camera,width);
        if(visible<=0)return;
        for(int y=0;y<bg.height && y+top<height;++y){
            auto* dst=pixels.data()+(y+top)*width;
            const int start=y*bg.width+camera;
            if(bg.rgb){
                auto* src=bg.pixels+3*start;
                for(int x=0;x<visible;++x,src+=3)
                    dst[x]=0xff000000u|(Color(src[0])<<16)|(Color(src[1])<<8)|src[2];
            }else{
                for(int x=0;x<visible;++x)dst[x]=roomPixel(bg.pixels[start+x]);
            }
        }
    }
    void tile(Bitmap src,Point at,int top){
        if(src.localMask)overlayMask(*src.localMask,at);
        for(int y=0;y<src.height;++y)for(int x=0;x<src.width;++x){
            int sx=at.x+x-camera,sy=at.y+y+top;
            if(sx>=0&&sx<width&&sy>=0&&sy<height)
                pixels[sy*width+sx]=roomPixel(src.pixels[y*src.width+x]);
        }
    }
    void draw(Bitmap src,Cell c,Point origin,bool flip,int scale,int top,int depth,int ink=-1){
        const Byte* occlusion=plane(depth);
        int w=std::max(1,c.w*scale/255), h=std::max(1,c.h*scale/255);
        int start=origin.x+(flip?-c.x-c.w:c.x)*scale/255-(ink<0?camera:0);
        for(int row=0;row<h;++row){
            int y=origin.y+c.y*scale/255+row;
            if(y+top<0||y+top>=height||(ink<0 && (y<0||y>=mask.height)))continue;
            for(int col=0;col<w;++col){
                int x=start+col;
                if(x<0||x>=width)continue;
                if(occlusion&&y>=0&&x+camera>=0&&x+camera<mask.width&&y<mask.height&&occlusion[y*mask.width+x+camera])continue;
                int u=c.u+(flip?w-col-1:col)*c.w/w;
                int v=c.v+row*c.h/h;
                auto pixel=src.pixels[v*src.width+u];
                if(!pixel)continue;
                int color=ink;
                if(ink<0){
                    // El índice 12 pertenece al traje, antes de consultar su paleta.
                    if(!(lights&actorColors))color=pixel==12?0:8;
                    else color=src.colors?src.colors[pixel]:pixel;
                }
                pixels[(y+top)*width+x]=inkColor(color);
            }
        }
    }
    int textWidth(std::u32string_view text)const{return textWidth(font,text);}
    static int textWidth(const Font& face,std::u32string_view text){
        int total=0;
        for(char32_t ch:text)if(auto it=face.glyphs.find(ch);it!=face.glyphs.end())total+=it->second.w;
        return total;
    }
    void label(std::u32string_view text,Point at,int ink){
        for(char32_t ch:text){
            auto it=font.glyphs.find(ch);
            if(it==font.glyphs.end())continue;
            draw(font.atlas,it->second,at,false,255,0,false,ink);
            at.x+=it->second.w;
        }
    }
    // Texto alineado a la izquierda con el contorno incluido en el atlas.
    void paragraph(const Font& face,std::u32string_view text,Point at,int right,int lineHeight,int ink=-1){
        right=std::min(right,width);
        if(at.x>=right||lineHeight<=0)return;
        const int left=at.x;
        while(!text.empty()&&at.y<height){
            size_t n=0,space=text.npos;
            int x=left;
            for(;n<text.size()&&text[n]!=U'\n';++n){
                if(text[n]==U' ')space=n;
                auto it=face.glyphs.find(text[n]);
                if(it==face.glyphs.end())continue;
                x+=it->second.w;
                if(x>right){n=space==text.npos?std::max(size_t(1),n):space;break;}
            }
            at.x=left;
            for(char32_t ch:text.substr(0,n)){
                auto it=face.glyphs.find(ch);
                if(it==face.glyphs.end())continue;
                const auto& cell=it->second;
                for(int row=0;row<cell.h;++row){
                    const int y=at.y+cell.y+row;
                    if(y<0||y>=height)continue;
                    for(int col=0;col<cell.w;++col){
                        const int px=at.x+cell.x+col;
                        if(px<left||px>=right)continue;
                        auto i=face.atlas.pixels[(cell.v+row)*face.atlas.width+cell.u+col];
                        if(i)pixels[y*width+px]=inkColor(i==1&&ink>=0?ink:(face.atlas.colors?face.atlas.colors[i]:i));
                    }
                }
                at.x+=cell.w;
            }
            text.remove_prefix(n);
            if(!text.empty()&&text.front()==U'\n')text.remove_prefix(1);
            while(!text.empty()&&text.front()==U' ')text.remove_prefix(1);
            at.y+=lineHeight;
        }
    }
    enum class TextAnchor { Bottom, Top };
    std::vector<std::u32string> speechLines(std::u32string_view msg,int maxWidth=290)const{
        std::vector<std::u32string> lines;
        while(!msg.empty()){
            size_t end=std::min(msg.size(),msg.find(U'\n'));
            while(end>1&&textWidth(msg.substr(0,end))>maxWidth){
                auto prev=msg.rfind(U' ',end-1);
                end=prev==msg.npos?end-1:prev;
            }
            lines.emplace_back(msg.substr(0,end));
            msg.remove_prefix(end);
            if(!msg.empty()&&msg.front()==U'\n')msg.remove_prefix(1);
            while(!msg.empty()&&msg.front()==U' ')msg.remove_prefix(1);
        }
        return lines;
    }
    void speech(std::u32string_view msg,int center,int y,int ink,TextAnchor anchor=TextAnchor::Bottom,int maxWidth=290){
        const auto lines=speechLines(msg,maxWidth);
        if(anchor==TextAnchor::Bottom)y=std::max(2,y-10*int(lines.size()));
        for(const auto& line:lines){
            int w=textWidth(line);
            int x=std::clamp(center-w/2,3,width-w-3);
            for(Point p:std::array<Point,4>{{{1,0},{-1,0},{0,1},{0,-1}}})
                label(line,{x+p.x,y+p.y},0);
            label(line,{x,y},ink);
            y+=10;
        }
    }
};
}
