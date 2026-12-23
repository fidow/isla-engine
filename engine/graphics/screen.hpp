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
    static constexpr Byte normalLights=11,roomLight=2;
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
    // El umbral para cada columna o fila se repite cada 256 posiciones.
    // La mitad anterior al origen invierte el orden dentro de grupos de
    // 1, 2, 4, ... entradas. La siguiente usa índices consecutivos.
    static constexpr auto thresholds=[]{
        std::array<Byte,256> result{};
        result[0]=255;
        for(int i=1;i<256;++i){
            int index=i-128;
            if(i<128){
                int distance=128-i,group=1;
                while(group*2<=distance)group*=2;
                index=256-2*group+(distance-group);
            }
            for(int bit=0;bit<8;++bit)
                result[i]|=((index>>bit)&1)<<(7-bit);
        }
        return result;
    }();
    static int scaledOffset(int offset,int phase,int scale){
        if(scale>=255)return offset;
        int distance=std::abs(offset),count=0;
        for(int i=0;i<distance;++i)count+=thresholds[Byte(phase+i)]<scale;
        return offset<0?-count:count;
    }
    void draw(Bitmap src,Cell c,Point origin,bool flip,int scale,int top,int depth,int ink=-1){
        const Byte* occlusion=plane(depth);
        const int direction=flip?-1:1;
        const int phaseX=128-direction*std::abs(c.x),phaseY=128-std::abs(c.y);
        int start=origin.x+direction*scaledOffset(c.x,phaseX,scale)-(ink<0?camera:0);
        int y=origin.y+scaledOffset(c.y,phaseY,scale);
        int first=0,end=c.w;
        if(ink<0){
            // E0F0–E169 recorta columnas fuente. Al entrar en pantalla la
            // primera columna conservada vuelve a usar la fase inicial.
            if(start<=0||start>=width||start-c.w<0||start+c.w>width){
                const int span=scaledOffset(c.w,phaseX,scale);
                const int left=flip?start-span:start,right=flip?start:start+span;
                if(left>=width||right<=0)return;
                first=std::max(0,flip?start-width:-start);
                if(first)start=flip?width-1:0;
                else end-=std::max(0,flip?-1-left:right-width);
            }
            if(y<0&&y+scaledOffset(c.h,phaseY,scale)<=0)return;
        }
        for(int row=0;row<c.h;++row){
            if(scale<255&&thresholds[Byte(phaseY+row)]>=scale)continue;
            int destY=y++;
            if(destY+top<0||destY+top>=height||(ink<0&&(destY<0||destY>=mask.height)))continue;
            int next=start;
            for(int col=first;col<end;++col){
                // La columna se pinta incluso si la siguiente reutiliza su destino.
                int x=next;
                if(scale>=255||thresholds[Byte(phaseX+col-first)]<scale)next+=direction;
                int py=destY;
                // En X 320 el primer píxel reflejado cae al principio de la
                // fila siguiente en la superficie lineal. Respetar sus límites.
                if(ink<0&&flip&&x==width){
                    x=0;
                    if(++py>=mask.height||py+top>=height)continue;
                }
                if(x<0||x>=width)continue;
                if(occlusion&&py>=0&&x+camera>=0&&x+camera<mask.width&&py<mask.height&&occlusion[py*mask.width+x+camera])continue;
                auto pixel=src.pixels[(c.v+row)*src.width+c.u+col];
                if(!pixel)continue;
                // La edición VGA mantiene la paleta del actor al apagar el fondo.
                int color=ink>=0?ink:(src.colors?src.colors[pixel]:pixel);
                pixels[(py+top)*width+x]=inkColor(color);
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
    // 9EB4 cuenta el desplazamiento horizontal de cada glifo, incluido el
    // primero, y deja un píxel a cada extremo al calcular los saltos.
    static int paragraphWidth(const Font& face,std::u32string_view text){
        int width=0;
        for(char32_t ch:text){
            auto it=face.glyphs.find(ch);
            if(it!=face.glyphs.end())width+=it->second.w+it->second.x;
        }
        return width;
    }
    static size_t paragraphRowEnd(const Font& face,std::u32string_view text,int span){
        size_t space=text.npos;
        int advance=0;
        for(size_t n=0;n<text.size();++n){
            if(text[n]==U'\n')return n;
            if(text[n]==U' ')space=n;
            auto it=face.glyphs.find(text[n]);
            if(it==face.glyphs.end())continue;
            advance+=it->second.w+it->second.x;
            if(advance>span-2&&space!=text.npos)return space;
        }
        return text.size();
    }
    // El reloj solo cuenta caracteres dibujados. Un salto sustituye al espacio.
    static std::u32string paragraphText(const Font& face,std::u32string_view text,int span){
        std::u32string result(text);
        for(size_t start=0;start<text.size();){
            size_t end=start+paragraphRowEnd(face,text.substr(start),span);
            if(end==text.size())break;
            result[end]=U'\n';
            start=end+1;
        }
        return result;
    }
    // Texto alineado a la izquierda con el contorno incluido en el atlas.
    void paragraph(const Font& face,std::u32string_view text,Point at,int right,int lineHeight,int ink=-1,bool wrap=true){
        right=std::min(right,width);
        if(at.x>=right||lineHeight<=0)return;
        const int left=at.x;
        while(!text.empty()&&at.y<height){
            // print(254) compone la fila sin sustituir espacios por saltos.
            auto n=wrap?paragraphRowEnd(face,text,right-left):std::min(text.find(U'\n'),text.size());
            at.x=left;
            bool first=true;
            for(char32_t ch:text.substr(0,n)){
                auto it=face.glyphs.find(ch);
                if(it==face.glyphs.end())continue;
                const auto& cell=it->second;
                // AD7C–ADD3. El primer glifo se alinea al inicio de su fila.
                if(!first)at.x+=cell.x;
                first=false;
                for(int row=0;row<cell.h;++row){
                    const int y=at.y+cell.y+row;
                    if(y<0||y>=height)continue;
                    for(int col=0;col<cell.w;++col){
                        const int px=at.x+col;
                        if(px<left||px>=right)continue;
                        auto i=face.atlas.pixels[(cell.v+row)*face.atlas.width+cell.u+col];
                        if(i)pixels[y*width+px]=inkColor(i==1&&ink>=0?ink:(face.atlas.colors?face.atlas.colors[i]:i));
                    }
                }
                at.x+=cell.w;
            }
            text.remove_prefix(n+(n<text.size()));
            at.y+=lineHeight;
        }
    }
    enum class TextAnchor { Bottom, Top };
    std::vector<std::u32string> speechLines(std::u32string_view msg,int maxWidth=290)const{
        return speechLines(font,msg,maxWidth);
    }
    static std::vector<std::u32string> speechLines(const Font& face,std::u32string_view msg,int maxWidth){
        std::vector<std::u32string> lines;
        while(!msg.empty()){
            size_t end=std::min(msg.size(),msg.find(U'\n'));
            while(end>1&&textWidth(face,msg.substr(0,end))>maxWidth){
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
    // A309 y A422. Coordenadas de sala para actores sin elevación.
    int actorSpeechCenter(Point feet)const{return std::clamp(feet.x-camera,80,240);}
    static int fixedSpeechWidth(int center){return 2*std::min(center,318-center)-1;}
    int actorSpeechWidth(Point feet)const{return fixedSpeechWidth(actorSpeechCenter(feet));}
    void actorSpeech(std::u32string_view msg,Point feet,int ink,int top=0){
        fixedSpeech(msg,actorSpeechCenter(feet),top+std::max(1,feet.y-80),ink);
    }
    // print con posición fija conserva el centrado y el avance de ocho píxeles.
    void fixedSpeech(std::u32string_view msg,int center,int y,int ink){
        for(const auto& row:speechLines(msg,fixedSpeechWidth(center))){
            label(row,{center-(textWidth(row)+1)/2,y},ink);
            y+=8;
        }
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
