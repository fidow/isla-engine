#include "game/puzzles/grog.hpp"
#include <sstream>
#include <iostream>
using namespace lookout::grog;
#define CHECK(test) do { if(!(test)){std::cerr<<"Line "<<__LINE__<<" "<<#test<<"\n";return 1;} }while(false)

int main(){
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
    for(int i=1;i<150;++i)CHECK(mugs.step(34)==Change::None);
    CHECK(mugs.step(34)==Change::Melting);
    for(int room:{28,33,35,34})for(int i=0;i<40;++i)mugs.step(room);
    CHECK(mugs.left()==60);
    for(int i=0;i<11;++i)mugs.step(34);
    CHECK(mugs.step(34)==Change::NearlyGone);
    CHECK(mugs.transfer(374,373)==Result::Transferred);
    CHECK(mugs.active()==374&&mugs.left()==150&&mugs.state(373)==State::Bar);
    CHECK(mugs.transfer(374,375)==Result::Transferred);
    for(int i=0;i<317;++i)mugs.step(35);
    CHECK(mugs.state(375)==State::NearlyGone);
    for(int i=0;i<150;++i)mugs.step(31);
    CHECK(mugs.beginUnlock(375,414)==Result::Ruined);
    CHECK(mugs.transfer(375,376)==Result::CannotPour);
    for(int i=0;i<149;++i)mugs.step(31);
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
    CHECK(copy.read(save)&&copy.ratFree&&copy.left()==440&&copy.active()==377);
    for(auto invalid:{"2 2 0 0 0 3 1 0 0","3 0 0 0 0 501 1 0 0","0 0 0 0 0 1 0 0 0","1 0 0 0 2 0 0 0 0"}){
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
