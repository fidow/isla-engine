#pragma once
#include "engine/graphics/screen.hpp"
#include "engine/core/script_clock.hpp"
#include "recursos.hpp"

namespace lookout {
inline void drawNarration(Screen& screen,std::u32string_view text,Point at,int ink,int right=320){
    screen.paragraph(departure::narrationFont,text,at,right,departure::narrationHeight,ink);
}
inline void centeredCaption(Screen& screen,std::u32string_view text,int y,int ink){
    int width=Screen::paragraphWidth(departure::narrationFont,text);
    drawNarration(screen,text,{std::max(0,Screen::width/2-(width+1)/2),y},ink);
}
inline int captionTime(std::u32string_view text,int span){
    auto wrapped=Screen::paragraphText(departure::narrationFont,text,span);
    int chars=int(wrapped.size()-std::count(wrapped.begin(),wrapped.end(),U'\n'));
    return isla::TextSpeed::ticks(chars)+isla::ScriptClock::cycles(1);
}
}
