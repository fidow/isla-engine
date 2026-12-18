#include "game/rooms/astillero.hpp"
#include <cstdlib>
#include <iostream>
#include <sstream>
using namespace lookout;
using namespace lookout::shipyard;
#define CHECK(x) do { if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";std::exit(1);} } while(0)

static void readLines(Yard& yard,std::initializer_list<const char*> keys){
    for(auto key:keys)for(auto& text:shipyard::lines.at(key)){
        CHECK(yard.speaking()&&yard.pages.current().voice==Voice::Other);
        CHECK(yard.pages.current().text==text);
        yard.pages.advance();
    }
}

static void choose(Yard& yard,const std::string& key,std::initializer_list<const char*> replies){
    Actor hero{seller,{61,122},Right,{}};
    store::Shop shop;
    auto it=std::find(yard.menu.begin(),yard.menu.end(),key);
    CHECK(it!=yard.menu.end());
    yard.choose(int(it-yard.menu.begin()),hero,shop);
    for(auto& text:shipyard::lines.at(key)){
        CHECK(yard.speaking()&&yard.pages.current().voice==Voice::Player);
        CHECK(yard.pages.current().text==Yard::amount(text,yard.coins));
        yard.pages.advance();
    }
    readLines(yard,replies);
    CHECK(!yard.speaking());
}

static void finance(){
    store::Shop shop;
    Yard first;
    first.met=true;first.seen=1;
    first.finance(shop);
    choose(first,"noCash",{"noMoney","finance"});
    CHECK(first.cashShown==1&&!first.declinedCash);
    std::stringstream old;
    first.write(old);
    CHECK(old.str().find(':')==std::string::npos);
    Yard second;
    CHECK(second.read(old));
    second.coins=37;second.boat=1;second.seen|=2;
    second.finance(shop);
    choose(second,"cash",{"relieved","notEnough","finance"});
    CHECK(second.cashShown==3&&second.declinedCash);
    std::stringstream saved;
    second.write(saved);
    Yard third;
    CHECK(third.read(saved)&&third.declinedCash);
    third.coins=37;third.boat=2;third.seen|=4;
    third.finance(shop);
    choose(third,"cash",{"lookHere","tooLittle"});
    CHECK(third.cashShown==7&&std::find(third.menu.begin(),third.menu.end(),"cash")==third.menu.end());
}

static void revisit(){
    Yard yard;
    yard.met=true;yard.stan.pos=approach678;
    yard.tour();choose(yard,"best",{"quality","perfect"});
    store::Shop shop;
    yard.present(shop);
    yard.pages.clear();
    for(auto reply:{"knew","sure","ofCourse","whyNot","whyNot"}){
        choose(yard,"reconsider",{"understandPrice","next"});
        choose(yard,"bestAgain",{reply});
        yard.present(shop);
        readLines(yard,{"rebuild","rebuildEnd"});
        CHECK(yard.pages.remainingPages()==1);
        yard.pages.advance();
        std::stringstream saved;
        yard.write(saved);
        Yard copy;
        CHECK(copy.read(saved)&&copy.revisits==yard.revisits&&copy.budgetDraw==yard.budgetDraw);
        auto expected=yard.budgetDraw;
        const char* questions[]={"budget","doubloons","spending","priceRange"};
        copy.present(shop);
        readLines(copy,{"rebuild","rebuildEnd",questions[expected(4)]});
        CHECK(!copy.speaking()&&copy.budgetDraw==expected);
    }
}

static void negotiation(){
    Yard yard;
    yard.pitch(false);
    choose(yard,"options",{"extras","lights"});
    choose(yard,"soundsGood",{"investment","included","more","anchor"});
    choose(yard,"remove",{"safety","more","rudder"});
    CHECK(yard.trade.quote()==9550);
    choose(yard,"doneOptions",{"whereWereWe"});
    auto offer=[&](const char* key,std::initializer_list<const char*> replies){
        choose(yard,"makeOffer",{"great","howMuchOffer"});
        choose(yard,key,replies);
    };
    offer("two",{"restart","wantIt"});
    offer("repeatTwo",{"insufficient","shipment"});
    offer("four",{"better","improve","closeSale"});
    CHECK(yard.trade.quote()==8550);
    offer("three",{"working","improve","noticed"});
    CHECK(yard.trade.quote()==9050);
    offer("repeatThree",{"insufficient","trust","face"});
    for(auto key:{"confused","testRide","withYou","realize","fund","shortTerm","shortTerm"})
        offer("repeatThree",{"insufficient",key});
}

int main(){
    finance();revisit();negotiation();
    std::cout<<"Stan SC 56 OK\n";
}
