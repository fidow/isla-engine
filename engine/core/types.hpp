#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <map>
#include <string>
#include <vector>

namespace isla {
using Byte = unsigned char;
using Color = std::uint32_t;
struct Point {
    int x=0, y=0;
    bool operator==(const Point&) const = default;
};
struct Area {
    std::array<Point,4> corners;
    int depth, scale, flags=0;
    bool blocked()const{return (flags&128)!=0;}
};
struct Range { int first,last,next; };
struct WalkMap {
    std::vector<Area> areas;
    std::vector<std::vector<Range>> routes;
};
struct Bitmap {
    int width,height;
    const Byte* pixels;
    const Byte* colors=nullptr;
    const Bitmap* nextPlane=nullptr;
    const Bitmap* localMask=nullptr;
    // Tabla opcional para los índices 0 a 15 del fondo y sus objetos.
    const Byte* mode4Colors=nullptr;
    // Los fondos RGB personalizados usan tres bytes por píxel en orden R, G, B.
    bool rgb=false;
    const Byte* egaPairs=nullptr;
    // Profundidad cero deja al actor delante de toda la escena.
    const Byte* plane(int depth)const{
        if(depth<=0)return nullptr;
        const Bitmap* current=this;
        while(--depth&&current->nextPlane)current=current->nextPlane;
        return current->pixels;
    }
};
struct Cell {
    int u,v,w,h,x,y;
    int dx=0,dy=0;
    // El desplazamiento de esta celda afecta solo a las capas posteriores.
    Cell positioned(Point& offset)const{
        Cell result=*this;
        result.x+=offset.x;
        result.y+=offset.y;
        offset.x+=dx;
        offset.y-=dy;
        return result;
    }
};
struct Track {
    int layer;
    bool loop;
    std::vector<int> frames;
    bool pause=false;
};
struct Costume {
    Bitmap atlas;
    std::vector<Cell> cells;
    std::map<int,std::vector<Track>> actions;
    bool keepOrientation=false;
};
struct Font {
    Bitmap atlas;
    std::map<char32_t,Cell> glyphs;
};
struct Hotspot {
    int id;
    std::u32string name;
    Point origin, size, approach;
    int facing;
    bool interactAtDistance=false;
    bool contains(Point p)const{
        return p.x>=origin.x && p.y>=origin.y && p.x<origin.x+size.x && p.y<origin.y+size.y;
    }
};
struct Room {
    Bitmap background,mask;
    const Color* colors;
    const WalkMap& map;
    std::vector<std::array<int,4>> scaling;
    std::vector<Hotspot> objects;
    const Hotspot* find(Point p)const{
        for(auto& obj:objects)if(obj.contains(p)&&!obj.name.empty())return &obj;
        return nullptr;
    }
    int actorScale(const Area& area,int y)const{
        if(!(area.scale&32768))return area.scale;
        const auto& [a,low,b,high]=scaling.at(area.scale&32767);
        if(low==high)return a;
        // DD67–DD97. El producto pierde la palabra alta antes de la división.
        auto signedWord=[](std::int64_t n){return int(std::int16_t(n));};
        int delta=signedWord((std::int64_t(y)-low)*(std::int64_t(b)-a));
        return std::clamp(signedWord(a+delta/(high-low)),0,255);
    }
};
}
