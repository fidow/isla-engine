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
    Screen(const Color* colors,Bitmap foreground,const Font& f):palette(colors),mask(foreground),font(f){}
    void background(Bitmap bg,int top) {
        pixels.fill(0xff000000);
        for(int y=0;y<bg.height && y+top<height;++y)
            for(int x=0;x<std::min(bg.width-camera,width);++x)
                pixels[(y+top)*width+x]=palette[bg.pixels[y*bg.width+x+camera]];
    }
    void tile(Bitmap src,Point at,int top){
        for(int y=0;y<src.height;++y)for(int x=0;x<src.width;++x){
            int sx=at.x+x-camera,sy=at.y+y+top;
            if(sx>=0&&sx<width&&sy>=0&&sy<height)
                pixels[sy*width+sx]=palette[src.pixels[y*src.width+x]];
        }
    }
    void draw(Bitmap src,Cell c,Point origin,bool flip,int scale,int top,int depth,int ink=-1){
        const Byte* occlusion=mask.plane(depth);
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
                if(pixel)pixels[(y+top)*width+x]=palette[ink>=0?ink:(src.colors?src.colors[pixel]:pixel)];
            }
        }
    }
    int textWidth(std::u32string_view text)const{
        int total=0;
        for(char32_t ch:text)if(auto it=font.glyphs.find(ch);it!=font.glyphs.end())total+=it->second.w;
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
    void speech(std::u32string_view msg,int center,int y,int ink){
        std::vector<std::u32string> lines;
        while(!msg.empty()){
            size_t end=std::min(msg.size(),msg.find(U'\n'));
            while(end>1&&textWidth(msg.substr(0,end))>290){
                auto prev=msg.rfind(U' ',end-1);
                end=prev==msg.npos?end-1:prev;
            }
            lines.emplace_back(msg.substr(0,end));
            msg.remove_prefix(end);
            if(!msg.empty()&&msg.front()==U'\n')msg.remove_prefix(1);
            while(!msg.empty()&&msg.front()==U' ')msg.remove_prefix(1);
        }
        y=std::max(2,y-10*int(lines.size()));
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
