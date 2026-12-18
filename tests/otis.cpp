#include "game/partida.hpp"
#include <cstdlib>
#include <iostream>
using namespace lookout;
#define CHECK(x) do { if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";std::exit(1);} } while(0)

static void checkInquiry(int branch){
    auto game=std::make_unique<Coast>();
    game->key('v');
    game->location=Location::Jail;
    game->hero.pos={90,128};game->hero.path.clear();
    game->shop.mintUnlocked=game->shop.mintBought=true;
    auto& otis=game->prison;
    otis.fresh=true;
    auto read=[&](const char* key,Voice voice=Voice::Other){
        for(const auto& text:jail::lines.at(key)){
            CHECK(!otis.pages.empty()&&otis.pages.current().voice==voice);
            CHECK(otis.pages.current().text==text&&otis.options(false).empty());
            otis.pages.advance();
        }
    };
    auto ask=[&](const char* key,std::initializer_list<const char*> answers){
        auto choices=otis.options(false);
        auto it=std::find(choices.begin(),choices.end(),key);
        CHECK(it!=choices.end());
        game->draw();
        game->key('1'+int(it-choices.begin()));
        read(key,Voice::Player);
        for(auto answer:answers)read(answer);
        CHECK(otis.pages.empty());
    };
    otis.begin();read("rescue");
    ask("who",{"introduction","innocent"});
    CHECK((otis.options(false)==std::vector<std::string>{"whyJail","doubt"}));
    if(branch==0){
        ask("doubt",{"tooLong"});
        ask("leave",{});
        otis.begin();read("again");
        ask("crime",{"denyCrime"});
    }else ask("whyJail",{"framed"});
    CHECK((otis.options(false)==std::vector<std::string>{"whichFlowers","whoFramed","prisonFood"}));
    if(branch==0)ask("whichFlowers",{"flowerName"});
    if(branch==1)ask("whoFramed",{"conspiracy"});
    if(branch!=2){
        ask("leave",{});
        auto partial=loadGame(saveGame(*game));
        CHECK(partial&&partial->prison.explainedCrime);
        CHECK(partial->prison.explainedFlowers==(branch==0));
        CHECK(partial->prison.explainedPlot==(branch==1));
        otis.begin();read("again");
    }
    ask(branch==2?"prisonFood":"food",{"menu","aunt","leftovers"});
    if(branch==2)ask("roast",{"tail"});
    else ask("gross",{"asked"});
    if(branch!=0)ask("recallFlowers",{"becauseFlowers","flowerName"});
    if(branch!=1)ask("suspect",{"conspiracy"});
    CHECK(otis.explainedCrime&&otis.explainedFlowers&&otis.explainedPlot);
    const auto remaining=otis.options(true);
    CHECK((remaining==std::vector<std::string>{"askFile","askSheriff","leave"}));
    ask("leave",{});
    CHECK(!otis.active());
    auto copy=loadGame(saveGame(*game));
    CHECK(copy);
    copy->prison.begin();copy->prison.skip();
    CHECK(copy->prison.options(true)==remaining);
    otis.named=false;
    auto invalid=saveGame(*game);
    CHECK(invalid.find(" @OTIS ")!=std::string::npos&&!loadGame(invalid));
}

int main(){
    for(int branch=0;branch<3;++branch)checkInquiry(branch);
    std::cout<<"Otis LS 202 OK\n";
}
