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
    void start(){
        if(cadence>0){
            int ticks=TextSpeed::ticks(int(text.size()-std::count(text.begin(),text.end(),U'\n')));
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
    void say(Voice voice,std::u32string text,int pose=0,int duration=0,int cue=0,int cadence=1){
        queue.push_back({voice,std::move(text),duration,pose,cue,0,duration?0:std::max(1,cadence)});
        if(queue.size()==1)queue.front().start();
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
