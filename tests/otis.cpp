#include "game/partida.hpp"
#include <cstdlib>
#include <iostream>
using namespace lookout;
#define CHECK(x) do { if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";std::exit(1);} } while(0)

// LS 209 devuelve a Otis a la mirilla. El objeto 419 abre huecos en la
// máscara y deja tapado (61,101), también durante el cambio de pose.
static void checkHatchMask(){
    auto game=std::make_unique<Coast>();
    auto& screen=game->screen;
    screen.palette=jail::scene.colors;
    screen.mask=jail::scene.mask;
    auto& otis=game->prison;
    otis.conversation=true;
    otis.prisoner.pos={54,125};
    otis.visit=jail::Prison::Visit::Return;
    bool met=true;
    otis.advanceVisit(game->hero,met);
    for(int cycle=0;cycle<5;++cycle){
        screen.background(jail::scene.background,0);
        otis.draw(screen);
        CHECK(screen.pixels[101*320+61]==screen.inkColor(38));
        if(cycle){
            CHECK(screen.pixels[100*320+61]==screen.inkColor(214));
            CHECK(screen.pixels[101*320+58]==screen.inkColor(cycle==1?241:242));
        }
        for(int i=0;i<3;++i)otis.advanceVisit(game->hero,met);
    }
}

static void checkFrozenScripts(){
    auto game=std::make_unique<Coast>();
    auto& otis=game->prison;
    using Escape=jail::Prison::Escape;
    CHECK(!otis.freezesScripts());
    otis.interact(Verb::Talk,0,game->shop);
    while(!otis.pages.empty()){
        CHECK(otis.freezesScripts());
        otis.pages.advance();
    }
    game->shop.mintBought=true;
    otis.interact(Verb::Give,409,game->shop);
    while(!otis.pages.empty()){
        CHECK(otis.freezesScripts());
        otis.pages.advance();
    }
    CHECK(!otis.freezesScripts());
    otis.hasLetter=true;
    auto choices=otis.options(true);
    auto news=std::find(choices.begin(),choices.end(),"news");
    CHECK(news!=choices.end());
    otis.select(int(news-choices.begin()),true);
    CHECK(otis.pages.current().text==grog::lines.at("news").front()&&!otis.freezesScripts());
    otis.pages.advance();
    while(!otis.pages.empty()){
        CHECK(otis.freezesScripts());
        otis.pages.advance();
    }
    for(int pact:{0,2}){
        otis.pact=pact;
        otis.stage(Escape::Thanks);
        CHECK(otis.freezesScripts());
        otis.advanceEscape(game->hero,game->effects);
        CHECK(otis.escape==(pact?Escape::Taunt:Escape::Name));
        CHECK(otis.freezesScripts());
        otis.pages.clear();
    }
    otis.stage(Escape::Rat);
    CHECK(otis.freezesScripts());
    otis.stage(Escape::None);
    otis.line("lawyer");
    CHECK(otis.freezesScripts());
}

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
        ask("leave",{"grateful"});
        otis.begin();
        ask("crime",{"denyCrime"});
    }else ask("whyJail",{"framed"});
    CHECK((otis.options(false)==std::vector<std::string>{"whichFlowers","whoFramed","prisonFood"}));
    if(branch==0)ask("whichFlowers",{"flowerName"});
    if(branch==1)ask("whoFramed",{"conspiracy"});
    if(branch!=2){
        ask("leave",{"grateful"});
        auto partial=loadGame(saveGame(*game));
        CHECK(partial&&partial->prison.explainedCrime);
        CHECK(partial->prison.explainedFlowers==(branch==0));
        CHECK(partial->prison.explainedPlot==(branch==1));
        otis.begin();
    }
    ask(branch==2?"prisonFood":"food",{"menu","aunt","leftovers"});
    if(branch==2)ask("roast",{"tail"});
    else ask("gross",{"asked"});
    if(branch!=0)ask("recallFlowers",{"becauseFlowers","flowerName"});
    if(branch!=1)ask("suspect",{"conspiracy"});
    CHECK(otis.explainedCrime&&otis.explainedFlowers&&otis.explainedPlot);
    const auto remaining=otis.options(true);
    CHECK((remaining==std::vector<std::string>{"askSheriff","askFile","leave"}));
    ask("leave",{"grateful"});
    CHECK(!otis.active());
    auto copy=loadGame(saveGame(*game));
    CHECK(copy);
    copy->prison.begin();
    CHECK(copy->prison.options(true)==remaining);
    // Una vez agotados los demás temas y el del sheriff se cierra sin menú.
    otis.askedSheriff=true;
    otis.begin();read("noMore");
    CHECK(!otis.active()&&otis.toldEverything);
    const auto saved=saveGame(*game);
    CHECK(saved.find(" @OTIS 1 1:1 ")!=std::string::npos);
    auto done=loadGame(saved);
    CHECK(done&&done->prison.toldEverything);
    otis.begin();read("alreadyTold");CHECK(!otis.active());
    otis.hasLetter=true;
    otis.begin();
    CHECK(!otis.toldEverything&&(otis.options(false)==std::vector<std::string>{"news","leave"}));
    otis.skip();
    otis.pact=2;
    otis.begin();read("needLawyer");
    CHECK(otis.pages.current().cue==11);
    read("dissolveLock");read("enoughTalk");CHECK(!otis.active());
    otis.hasLetter=false;otis.pact=0;otis.explainedPlot=false;
    otis.begin();read("again");
    ask("suspect",{"conspiracy","noMore"});
    CHECK(!otis.active()&&otis.toldEverything);
    otis.named=false;
    auto invalid=saveGame(*game);
    CHECK(invalid.find(" @OTIS ")!=std::string::npos&&!loadGame(invalid));
}

// El guion usa las mismas marcas para decidir la primera respuesta y la
// disponibilidad de temas. La sonda también inyecta estados no alcanzables.
static void responses(){
    for(int bits=0;bits<2048;++bits){
        jail::Prison p;
        p.met=p.fresh=true;
        p.named=bits&1;p.ate=bits&2;
        p.explainedFlowers=bits&4;p.explainedPlot=bits&8;
        p.hasRemover=bits&16;p.exchanged=bits&32;
        p.asked=bits&64;p.askedSheriff=bits&128;
        p.hasLetter=bits&256;p.pact=bits&512?2:0;p.toldEverything=bits&1024;
        p.begin();
        int pc=0x14b;
        if(!p.pages.empty()){
            const auto& text=p.pages.current().text;
            if(text==jail::lines.at("again").front())pc=0x110;
            else if(text==jail::lines.at("needLawyer").front())pc=0x17f8;
            else if(text==jail::lines.at("noMore").front())pc=0x16c8;
            else if(text==jail::lines.at("alreadyTold").front())pc=0x17bf;
            else CHECK(false);
        }
        std::cout<<pc<<' '<<p.toldEverything<<' '<<p.conversation<<'\n';
    }
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--respuesta"){responses();return 0;}
    checkHatchMask();
    checkFrozenScripts();
    for(int branch=0;branch<3;++branch)checkInquiry(branch);
    std::cout<<"Otis LS 202 OK\n";
}
