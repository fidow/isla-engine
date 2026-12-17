#pragma once
#include "engine/graphics/screen.hpp"
#include <deque>
namespace isla {
enum class Voice {Player, Other};
struct Page {
    Voice voice;
    std::u32string text;
    int duration;
    int pose=0;
    int cue=0;
};
class Dialogue {
    std::deque<Page> queue;
public:
    bool empty()const{return queue.empty();}
    const Page& current()const{return queue.front();}
    void say(Voice voice,std::u32string text,int pose=0,int duration=0,int cue=0){
        int ticks=30+2*int(text.size());
        queue.push_back({voice,std::move(text),duration?duration:ticks,pose,cue});
    }
    int remainingPages()const{return int(queue.size());}
    bool resume(int pages,int ticks){
        if(pages<1||pages>remainingPages()||ticks<1||ticks>queue[queue.size()-pages].duration)return false;
        while(remainingPages()>pages)queue.pop_front();
        queue.front().duration=ticks;
        return true;
    }
    void advance(){if(!empty())queue.pop_front();}
    void clear(){queue.clear();}
    void step(){if(!empty()&&--queue.front().duration<=0)advance();}
};
struct Choice {
    int index,y;
    std::vector<std::u32string> rows;
    bool contains(int mouseY)const{return mouseY>=y&&mouseY<y+int(rows.size())*9;}
};
inline std::vector<Choice> layoutChoices(const Screen& screen,const std::vector<std::u32string>& options){
    std::vector<Choice> choices;
    int height=0;
    for(const auto& option:options){
        Choice item{int(choices.size()),height,{}};
        std::u32string_view rest(option);
        while(!rest.empty()){
            auto n=rest.size();
            while(n>1&&screen.textWidth(rest.substr(0,n))>301){
                auto prev=rest.rfind(U' ',n-1);
                n=prev==rest.npos?n-1:prev;
            }
            item.rows.emplace_back(rest.substr(0,n));
            height+=9;
            rest.remove_prefix(n);
            while(!rest.empty()&&rest.front()==U' ')rest.remove_prefix(1);
        }
        choices.push_back(std::move(item));
    }
    for(auto& c:choices)c.y+=Screen::height-height-1;
    return choices;
}
}
