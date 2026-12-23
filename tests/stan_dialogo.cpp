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

static void choose(Yard& yard,Purse& purse,const std::string& key,std::initializer_list<const char*> replies){
    Actor hero{seller,{61,122},Right,{}};
    store::Shop shop;
    auto it=std::find(yard.menu.begin(),yard.menu.end(),key);
    CHECK(it!=yard.menu.end());
    yard.choose(int(it-yard.menu.begin()),hero,shop,purse);
    for(auto& text:shipyard::lines.at(key)){
        CHECK(yard.speaking()&&yard.pages.current().voice==Voice::Player);
        CHECK(yard.pages.current().text==Yard::amount(text,yard.coins));
        yard.pages.advance();
    }
    readLines(yard,replies);
    CHECK(!yard.speaking());
}

static void finance(){
    Purse purse;
    store::Shop shop;
    Yard first;
    first.met=true;first.seen=1;
    first.finance(shop,purse);
    choose(first,purse,"noCash",{"noMoney","finance"});
    CHECK(first.cashMask(purse)==1&&!first.declinedCash);
    std::stringstream old;
    first.write(old,purse);
    CHECK(old.str().find(':')==std::string::npos);
    CHECK(purse.spentFlags[6]);
    purse={}; // Al cargar un guardado antiguo solo existía la máscara de Stan.
    Yard second;
    CHECK(second.read(old,purse));
    CHECK(purse.spentFlags[6]);
    purse.balance=37;second.coins=37;second.boat=1;second.seen|=2;
    second.finance(shop,purse);
    choose(second,purse,"cash",{"relieved","notEnough","finance"});
    CHECK(second.cashMask(purse)==3&&second.declinedCash);
    std::stringstream saved;
    second.write(saved,purse);
    Yard third;
    CHECK(third.read(saved,purse)&&third.declinedCash);
    third.coins=37;third.boat=2;third.seen|=4;
    third.finance(shop,purse);
    choose(third,purse,"cash",{"lookHere","tooLittle"});
    CHECK(purse.spentFlags[2]&&purse.spentFlags[3]&&purse.spentFlags[6]);
    CHECK(third.cashMask(purse)==7&&std::find(third.menu.begin(),third.menu.end(),"cash")==third.menu.end());
    purse.change(0,1);
    CHECK(third.cashMask(purse)==7);
    purse.change(10,10);
    CHECK(third.cashMask(purse)==7);
    purse.change(2,1);
    CHECK(third.cashMask(purse)==0);
    std::stringstream earned;
    third.write(earned,purse);
    Yard again;
    CHECK(again.read(earned,purse)&&again.declinedCash&&again.cashMask(purse)==0);
    for(int i=0;i<3;++i){
        again.boat=i;again.coins=purse.balance;again.menu.clear();
        again.finance(shop,purse);
        CHECK(std::count(again.menu.begin(),again.menu.end(),"cash")==1);
    }
    choose(again,purse,"cash",{"lookHere","tooLittle"});
    CHECK(again.cashMask(purse)==4);
}

static void revisit(){
    Purse purse;
    Yard yard;
    yard.met=true;yard.stan.pos=approach678;
    yard.tour();choose(yard,purse,"best",{"quality","perfect"});
    store::Shop shop;
    yard.present(shop,purse);
    yard.pages.clear();
    for(auto reply:{"knew","sure","ofCourse","whyNot","whyNot"}){
        choose(yard,purse,"reconsider",{"understandPrice","next"});
        choose(yard,purse,"bestAgain",{reply});
        yard.present(shop,purse);
        readLines(yard,{"rebuild","rebuildEnd"});
        CHECK(yard.pages.remainingPages()==1);
        yard.pages.advance();
        std::stringstream saved;
        yard.write(saved,purse);
        Yard copy;
        CHECK(copy.read(saved,purse)&&copy.revisits==yard.revisits&&copy.budgetDraw==yard.budgetDraw);
        auto expected=yard.budgetDraw;
        const char* questions[]={"budget","doubloons","spending","priceRange"};
        copy.present(shop,purse);
        readLines(copy,{"rebuild","rebuildEnd",questions[expected(4)]});
        CHECK(!copy.speaking()&&copy.budgetDraw==expected);
    }
}

static void negotiation(){
    Purse purse;
    Yard yard;
    yard.pitch(false);
    choose(yard,purse,"options",{"extras","lights"});
    choose(yard,purse,"soundsGood",{"investment","included","more","anchor"});
    choose(yard,purse,"remove",{"safety","more","rudder"});
    CHECK(yard.trade.quote()==9550);
    choose(yard,purse,"doneOptions",{"whereWereWe"});
    auto offer=[&](const char* key,std::initializer_list<const char*> replies){
        choose(yard,purse,"makeOffer",{"great","howMuchOffer"});
        choose(yard,purse,key,replies);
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
