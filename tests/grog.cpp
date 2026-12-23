#include "game/puzzles/grog.hpp"
#include <sstream>
#include <iostream>
#include <string_view>
using namespace lookout::grog;
#define CHECK(test) do { if(!(test)){std::cerr<<"Line "<<__LINE__<<" "<<#test<<"\n";return 1;} }while(false)

static int script65(int room,bool trace){
    Mugs mugs;
    CHECK(mugs.take(373,true)==Result::Taken&&mugs.fill(373)==Result::Filled);
    int wear=Mugs::wear(room);
    int almost=153+3*((500+wear-1)/wear);
    for(int tick=1;tick<=almost+306;++tick){
        auto event=mugs.step(room);
        CHECK(event==(tick==153?Change::Melting:tick==almost?Change::NearlyGone:
            tick==almost+153?Change::Scrap:tick==almost+306?Change::Removed:Change::None));
        if(trace&&tick%3==0)
            std::cout<<room<<' '<<tick<<' '<<int(mugs.state(373))<<' '<<mugs.left()<<'\n';
        if(tick>=153&&tick<almost)CHECK(mugs.left()==500-((tick-153)/3+1)*wear);
        std::stringstream save;
        mugs.write(save);
        Mugs restored;
        CHECK(restored.read(save)&&restored.left()==mugs.left()&&restored.state(373)==mugs.state(373));
        mugs=restored;
    }
    CHECK(!mugs.active()&&mugs.available(373,true));
    return 0;
}

int main(int argc,char** argv){
    bool trace=argc==2&&std::string_view(argv[1])=="--clock";
    for(int room:{41,28,33,35,34,31})CHECK(!script65(room,trace));
    Mugs mugs;
    for(int id=373;id<=377;++id){
        CHECK(mugs.take(id,false)==Result::Ignore);
        CHECK(mugs.take(id,true)==Result::Taken);
        CHECK(mugs.take(id,true)==Result::Ignore);
    }
    CHECK(mugs.transfer(373,374)==Result::EmptyPair);
    CHECK(!mugs.warned&&mugs.fill(373)==Result::Filled&&mugs.warned);
    CHECK(mugs.fill(374)==Result::AlreadyFull);
    CHECK(mugs.beginUnlock(374,416)==Result::EmptyMug);
    for(int i=1;i<153;++i)CHECK(mugs.step(34)==Change::None);
    CHECK(mugs.step(34)==Change::Melting&&mugs.left()==495);
    // El primer desgaste de calle alta se conserva al salir dos pasos antes de la cesión.
    mugs.step(35);
    std::stringstream transfer;
    mugs.write(transfer);
    transfer<<" 2";
    Mugs loaded;
    int pact=0;
    CHECK(loaded.read(transfer)&&(transfer>>pact)&&pact==2&&loaded.left()==495);
    mugs=loaded;
    CHECK(mugs.step(33)==Change::None&&mugs.left()==495);
    CHECK(mugs.step(28)==Change::None&&mugs.left()==494);
    for(int i=0;i<299;++i)CHECK(mugs.step(34)==Change::None);
    CHECK(mugs.left()==-1&&mugs.step(34)==Change::NearlyGone);
    CHECK(mugs.transfer(374,373)==Result::Transferred);
    CHECK(mugs.active()==374&&mugs.left()==153&&mugs.state(373)==State::Bar);
    CHECK(mugs.transfer(374,375)==Result::Transferred);
    for(int i=0;i<654;++i)mugs.step(35);
    CHECK(mugs.state(375)==State::NearlyGone);
    for(int i=0;i<153;++i)mugs.step(31);
    CHECK(mugs.beginUnlock(375,414)==Result::Ruined);
    CHECK(mugs.transfer(375,376)==Result::CannotPour);
    for(int i=0;i<152;++i)mugs.step(31);
    CHECK(mugs.step(31)==Change::Removed&&!mugs.active());
    CHECK(mugs.take(375,true)==Result::Taken);
    CHECK(mugs.fill(376)==Result::Filled);
    CHECK(mugs.beginUnlock(376,417)==Result::FreedRat);
    CHECK(!mugs.otisFree&&mugs.ratFree&&mugs.active()==376);
    mugs.finishPour();
    CHECK(mugs.fill(377)==Result::Filled);
    for(int i=0;i<180;++i)mugs.step(33);
    std::stringstream save;
    mugs.write(save);
    Mugs copy;
    CHECK(copy.read(save)&&copy.ratFree&&copy.left()==480&&copy.active()==377);
    std::istringstream prior("3 0 0 0 0 40 1 0 0 2");
    Mugs old;
    CHECK(old.read(prior)&&(prior>>pact)&&pact==2);
    CHECK(old.step(33)==Change::None&&old.left()==38);
    for(auto invalid:{"3 0 0 0 0 42 1 0 0 @WEAR65 0 1","3 0 0 0 0 42 1 0 0 @WEAR65 3 4",
                      "3 0 0 0 0 42 1 0 0 @WEAR65 4 5","2 2 0 0 0 3 1 0 0","3 0 0 0 0 501 1 0 0","0 0 0 0 0 1 0 0 0","1 0 0 0 2 0 0 0 0"}){
        std::istringstream bad(invalid);
        CHECK(!copy.read(bad)&&copy.active()==377);
    }
    for(int target:{414,416,418}){
        auto branch=copy;
        CHECK(branch.beginUnlock(377,target)==Result::FreedOtis);
        CHECK(branch.active()==377);
        branch.finishPour();
        CHECK(branch.otisFree&&branch.ratFree&&!branch.active());
    }
    return 0;
}
