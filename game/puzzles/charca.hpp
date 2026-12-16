#pragma once
#include "game/puzzles/grieta.hpp"

namespace lookout::departure {
struct RiverState {
    bool flowing=false,identified=false;
    bool noticedSun=false;
    int talks=0;
    void examine(Dialogue& text){
        CrackPuzzle::say(text,identified?"rockAgain":"rockFirst");
        identified=true;
    }
    void body(Verb order,Dialogue& text,int choice){
        if(order==Verb::Talk){
            CrackPuzzle::say(text,"pondHello");
            if(talks>=8)CrackPuzzle::say(text,"pondHurry");
            else{
                CrackPuzzle::say(text,("pondTalk"+std::to_string(choice)).c_str());
                ++talks;
            }
        }else if(order==Verb::Look)CrackPuzzle::say(text,"pondBody");
        else if(order!=Verb::Walk)CrackPuzzle::say(text,flowing?"pondDisgust":"crackReach");
    }
    void draw(Screen& screen,Location room,int tick,bool taken,bool paper)const{
        auto paint=[&](auto& layers,int id){
            auto& [pixels,at]=layers.at(id);
            screen.tile(pixels,at,0);
        };
        int frame=tick%3;
        if(room==Location::River){
            if(paper){paint(river::layers,163);paint(river::layers,295);}
            if(flowing){paint(river::layers,187);paint(river::layers,188);}
            // LS 201 y 202 actualizan simultáneamente tres grupos y una franja variable.
            for(int start:{195,198,201})paint(river::layers,start+frame);
            for(int i=flowing?2:0;i<=(flowing?13:5);++i)paint(river::layers,204+14*frame+i);
        }else if(flowing){
            if(room==Location::Pond){
                for(int i=567;i<=574;++i)paint(pond::layers,i);
                paint(pond::layers,576+frame);
                paint(pond::layers,579+frame);
                paint(pond::layers,584);
                if(taken)paint(pond::layers,582);
            }else if(room==Location::Center)paint(center::layers,59);
            else if(room==Location::East){paint(east::layers,68);paint(east::layers,69);}
        }
    }
};
}
