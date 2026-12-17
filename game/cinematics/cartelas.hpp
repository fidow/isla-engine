#pragma once
#include "engine/graphics/screen.hpp"
#include "recursos.hpp"

namespace lookout {
inline void drawNarration(Screen& screen,std::u32string_view text,Point at,int ink,int right=320){
    screen.paragraph(departure::narrationFont,text,at,right,departure::narrationHeight,ink);
}
inline void centeredCaption(Screen& screen,std::u32string_view text,int y,int ink){
    int width=Screen::textWidth(departure::narrationFont,text);
    drawNarration(screen,text,{std::max(0,Screen::width/2-width/2),y},ink);
}
}
