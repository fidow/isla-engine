#include "game/partida.hpp"
#include <iostream>
#include <cstdlib>
using namespace lookout;
#define CHECK(x) do { if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";std::exit(1);} } while(0)
void run(Coast& game,int steps){
    for(int i=0;i<steps;++i)game.step();
    game.draw();
}
void finishReply(Conversation& talk){
    while(!talk.pages.empty()){talk.pages.advance();talk.step();}
}
void select(Conversation& talk, Topic topic){
    auto list=talk.options();
    auto index=std::find(list.begin(),list.end(),topic);
    CHECK(index!=list.end());
    talk.select(index-list.begin());
    CHECK(talk.pages.current().text==phrases.at(topic).front());
    finishReply(talk);
}
int main(){
    using enum Topic;
    Coast game;
    CHECK(saveGame(game).empty());
    CHECK(!loadGame("ISLA 1 38"));
    for(int i=0;i<2300&&game.location==Location::Lookout;++i)game.step();
    CHECK(game.location==Location::Chapter);
    game.draw();
    CHECK(game.music()==&chapterMusic);
    run(game,game.chapterTicks+200);
    CHECK(game.location==Location::Dock);
    CHECK((game.hero.pos==Point{346,133}));
    CHECK(game.screen.camera==186);
    game.click({268-186,100},true);
    run(game,60);
    CHECK(game.talk.pages.current().text==U"Re-eliga a la Gobernadora Marley.");
    finishReply(game.talk);
    for(int i=0;i<3;++i){
        game.click({305,138});
        run(game,90);
    }
    CHECK(game.screen.camera>450);
    game.click({715-game.screen.camera,105},true);
    run(game,100);
    CHECK(game.doorOpen);
    game.key('c');
    game.click({715-game.screen.camera,105});
    run(game,50);
    CHECK(!game.doorOpen);
    for(int i=0;i<5&&game.screen.camera>0;++i){
        game.click({10,137});
        run(game,90);
    }
    if(game.location==Location::Dock)game.click({15,75});
    run(game,260);
    CHECK(game.location==Location::Lookout);
    CHECK((game.hero.pos==Point{244,106}));
    game.click({110,164});
    CHECK(game.actions.selected==Verb::Look);
    game.click({103,88});
    run(game,60);
    CHECK(game.talk.pages.current().text.find(U"dormido")!=std::u32string::npos);
    finishReply(game.talk);
    game.click({103,83},true);
    run(game,5);
    auto& t=game.talk;
    CHECK(t.options().size()==4);
    game.key('1');
    CHECK(t.pages.current().text==phrases.at(party).front());
    finishReply(t);
    select(t,alias);
    select(t,correctName);
    select(t,complain);
    select(t,here);
    select(t,profession);
    select(t,visitorsQuestion);
    select(t,farewell);
    CHECK(t.memory.met&&!t.memory.busy&&!t.active());
    game.key('t');
    game.click({102,80});
    run(game,5);
    CHECK(t.options().size()==5);
    select(t,joke);
    select(t,spellName);
    select(t,blind);
    select(t,farewell);
    CHECK(t.memory.busy);
    t.begin();
    CHECK(t.pages.current().text==phrases.at(busy).front());
    finishReply(t);
    t.begin(true);
    CHECK(t.pages.current().text==phrases.at(askGovernor).front());
    finishReply(t);
    t.begin(true);
    CHECK(t.pages.current().text==phrases.at(alreadyAnswered).front());
    finishReply(t);
    game.click({245,128});
    run(game,200);
    CHECK(game.location==Location::Dock);
    CHECK(game.chapterShown);
    game.purse.change(2,0);
    CHECK(game.purse.look()==U"Tengo 2 doblones.");
    auto encoded=saveGame(game);
    auto loaded=loadGame(encoded);
    CHECK(loaded&&loaded->location==Location::Dock&&loaded->hero.pos==game.hero.pos);
    CHECK(loaded->talk.memory.busy&&loaded->talk.memory.governorAsked);
    CHECK(saveGame(*loaded)==encoded);
    CHECK(!loadGame(encoded+"x"));
    CHECK(!loadGame("ISLA 99 "+encoded.substr(7)));
    game.purse.change(0,1);
    CHECK(game.purse.look()==U"Tengo un doblón.");
    game.purse.change(0,1);
    CHECK(game.purse.name().empty());
    std::cout<<"OK: mirador, capitulo, muelle, regreso, vigia y doblones\n";
}
