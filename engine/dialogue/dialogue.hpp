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
    int rowHeight=9;
    bool contains(int mouseY)const{return mouseY>=y&&mouseY<y+int(rows.size())*rowHeight;}
    bool overText(const Screen& screen,Point p)const{
        return contains(p.y)&&p.x>=0&&p.x<screen.textWidth(rows[(p.y-y)/rowHeight]);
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
            auto n=rest.size();
            while(n>1&&screen.textWidth(rest.substr(0,n))>width){
                auto prev=rest.rfind(U' ',n-1);
                n=prev==rest.npos?n-1:prev;
            }
            item.rows.emplace_back(rest.substr(0,n));
            height+=rowHeight;
            rest.remove_prefix(n);
            while(!rest.empty()&&rest.front()==U' ')rest.remove_prefix(1);
        }
        choices.push_back(std::move(item));
    }
    if(top<0||top+height>Screen::height)top=Screen::height-height-1;
    for(auto& c:choices)c.y+=top;
    return choices;
}
}
