#pragma once
#include "engine/graphics/screen.hpp"
#include "engine/core/script_clock.hpp"
#include <algorithm>
#include <deque>
namespace isla {
enum class Voice {Player, Other};
struct Page {
    Voice voice;
    std::u32string text;
    int duration;
    int pose=0;
    int cue=0;
    int initial=0;
    int cadence=0;
    int glyphCount=-1;
    bool interruptible=false;
    int characters()const{
        return glyphCount>=0?glyphCount:int(text.size()-std::count(text.begin(),text.end(),U'\n'));
    }
    void start(){
        if(cadence>0){
            int ticks=TextSpeed::ticks(characters());
            duration=((ticks+cadence-1)/cadence)*cadence;
        }
        initial=duration;
    }
};
class Dialogue {
    std::deque<Page> queue;
public:
    bool empty()const{return queue.empty();}
    const Page& current()const{return queue.front();}
    bool blocksInput()const{return !empty()&&!current().interruptible;}
    void say(Voice voice,std::u32string text,int pose=0,int duration=0,int cue=0,int cadence=1,int glyphCount=-1){
        if(!empty()&&current().interruptible)queue.pop_front();
        queue.push_back({voice,std::move(text),duration,pose,cue,0,duration?0:std::max(1,cadence),glyphCount});
        if(queue.size()==1)queue.front().start();
    }
    // La frase sigue visible al seleccionar un verbo. Una nueva impresión la sustituye.
    void sayInterruptible(Voice voice,std::u32string text,int pose=0,int cue=0,int duration=0){
        say(voice,std::move(text),pose,duration,cue);
        queue.back().interruptible=true;
    }
    // El panel conserva el texto exacto. Solo se descuentan del reloj
    // los espacios que el trazador ha convertido en cambios de línea.
    void sayWrapped(Voice voice,std::u32string text,const Font& face,int span,int pose=0,
                    int duration=0,int cue=0,int cadence=1){
        int count=Screen::speechCharacters(face,text,span);
        say(voice,std::move(text),pose,duration,cue,cadence,count);
    }
    // Si el actor se mueve mientras otra página está en pantalla, el
    // ancho real solo se conoce al aparecer esta. Conservar los tiempos
    // explícitos, las líneas ya medidas y los contadores restaurados.
    void wrapCurrent(const Font& face,int span){
        if(empty())return;
        auto& page=queue.front();
        if(!page.cadence||page.glyphCount>=0||page.duration!=page.initial)return;
        page.glyphCount=Screen::speechCharacters(face,page.text,span);
        page.start();
    }
    int remainingPages()const{return int(queue.size());}
    bool resume(int pages,int ticks){
        if(pages<1||pages>remainingPages()||ticks<1)return false;
        const auto& saved=queue[queue.size()-pages];
        // Una partida puede proceder de otra velocidad o de la fórmula antigua.
        int limit=saved.duration;
        if(int period=saved.cadence){
            int slowest=ScriptClock::message(int(saved.text.size()),9);
            limit=((slowest+period-1)/period)*period;
        }
        if(ticks>limit)return false;
        while(remainingPages()>pages)queue.pop_front();
        auto& page=queue.front();
        page.start();
        page.initial=std::max(page.initial,ticks);
        page.duration=ticks;
        if(page.glyphCount<0)page.glyphCount=page.characters();
        return true;
    }
    void advance(){
        if(empty())return;
        queue.pop_front();
        if(!empty())queue.front().start();
    }
    void clear(){queue.clear();}
    void step(){if(!empty()&&--queue.front().duration<=0)advance();}
};
struct Choice {
    int index,y;
    std::vector<std::u32string> rows;
    int rowHeight=9;
    bool contains(int mouseY)const{return mouseY>=y&&mouseY<y+int(rows.size())*rowHeight;}
    bool overText(const Screen& screen,Point p)const{
        // B70A usa un solo rectángulo para todas las líneas del verbo.
        if(!contains(p.y)||p.x<0)return false;
        for(const auto& row:rows)if(p.x<screen.textWidth(row))return true;
        return false;
    }
};
inline std::vector<Choice> layoutChoices(const Screen& screen,const std::vector<std::u32string>& options,
                                         int top=-1,int rowHeight=9,int width=301){
    std::vector<Choice> choices;
    int height=0;
    for(const auto& option:options){
        Choice item{int(choices.size()),height,{},rowHeight};
        std::u32string_view rest(option);
        while(!rest.empty()){
            auto split=rest.find(U'\n');
            auto n=split==rest.npos?rest.size():split;
            while(n>1&&screen.textWidth(rest.substr(0,n))>width){
                auto prev=rest.rfind(U' ',n-1);
                n=prev==rest.npos?n-1:prev;
            }
            item.rows.emplace_back(rest.substr(0,n));
            height+=rowHeight;
            if(n==split){
                rest.remove_prefix(n+1);
            }else{
                rest.remove_prefix(n);
                while(!rest.empty()&&rest.front()==U' ')rest.remove_prefix(1);
            }
        }
        choices.push_back(std::move(item));
    }
    if(top<0||top+height>Screen::height)top=Screen::height-height-1;
    for(auto& c:choices)c.y+=top;
    return choices;
}
}
