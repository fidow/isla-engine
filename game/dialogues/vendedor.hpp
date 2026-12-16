#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "game/objects/doblones.hpp"
#include "game/rooms/isla.hpp"
namespace lookout::merchant {
// LS_0218 de la calle baja. La propiedad y la retirada del dinero cambian juntas.
struct Seller {
    enum class Menu { Closed, First, Return, Sale, Finish };
    Menu menu=Menu::Closed;
    bool met=false,offered=false,owns=false,read=false,askedFile=false;
    bool hasCake=false;
    bool viewing=false,opening=false;
    Dialogue pages;
    bool active()const{return menu!=Menu::Closed||viewing;}
    void say(Key key,int pose=3){
        for(const auto& text:lines.at(key))pages.say(pose?Voice::Other:Voice::Player,text,pose);
    }
    void begin(){
        using enum Key;
        if(!met){say(sven);met=true;menu=Menu::First;}
        else{
            say(returning);
            if(owns){say(unique);say(leave);menu=Menu::Finish;}
            else if(offered){say(backWithMoney);say(hope);menu=Menu::Sale;}
            else menu=Menu::Return;
        }
    }
    std::vector<Key> options(const Purse& purse)const{
        using enum Key;
        if(!pages.empty())return {};
        std::vector<Key> items;
        if(menu==Menu::First)items={what,no,code,barber};
        if(menu==Menu::Return)items={justMap,cousin,repeatCode,forget};
        if(!items.empty()&&hasCake&&!askedFile)items.push_back(file);
        if(menu==Menu::Sale){
            items.push_back(broke);
            if(purse.balance>=100&&!owns)items.push_back(accept);
            items.push_back(decline);
        }
        return items;
    }
    void select(int n,Purse& purse){
        using enum Key;
        auto items=options(purse);
        if(n<0||n>=int(items.size()))return;
        Key answer=items[n];
        say(answer,0);
        if(answer==file){
            askedFile=true;say(limes,7);say(tool,0);say(ah,8);return;
        }
        if(menu==Menu::Sale){
            if(answer==accept&&purse.balance>=100&&!owns){
                purse.change(0,100);owns=true;say(goodChoice,10);say(leave);
            }else say(answer==broke?goodbye:noMoney);
            menu=Menu::Finish;return;
        }
        if(menu==Menu::First&&answer!=barber){
            if(answer==code)say(idiot);
            say(enough);menu=Menu::Finish;return;
        }
        if(answer==forget){say(bet);say(leave);menu=Menu::Finish;return;}
        say(answer==barber?close:answer==cousin?see:hush);
        offered=true;menu=Menu::Sale;
        say(business);say(buy,7);say(only,8);say(rare,6);say(veryRare,6);say(hundred,11);
    }
    void inspect(Location loc){
        if(!owns)return;
        if(loc==Location::Bar||loc==Location::Shore){
            say(loc==Location::Bar?Key::bar:Key::coast,0);
            menu=Menu::Finish;return;
        }
        if(read){viewing=true;return;}
        read=true;opening=true;menu=Menu::Finish;
        say(Key::tricked,0);say(Key::lessons,0);
    }
    void step(){
        pages.step();
        if(pages.empty()&&menu==Menu::Finish){
            menu=Menu::Closed;
            viewing=opening;
            opening=false;
        }
    }
    void skip(){
        if(viewing)viewing=false;
        else if(pages.empty())menu=Menu::Closed;
        else{pages.clear();step();}
    }
    void drawMap(Screen& screen)const{
        auto camera=screen.camera;
        screen.camera=0;
        screen.palette=mapColors;
        screen.background(parchment,0);
        constexpr int y[]={35,51,59,67,83,91,99,115,123,131};
        for(int i=0;i<10;++i)screen.label(lines.at(Key(int(Key::dance0)+i)).front(),{53,y[i]},6);
        screen.camera=camera;
    }
};
}
