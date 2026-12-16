#include "game/puzzles/stan.hpp"
#include <iostream>
using lookout::shipyard::Bargain;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(){
    using enum Bargain::Reply;
    Bargain stan;
    CHECK(stan.quote()==10000&&stan.offer(2500)==Invalid);
    CHECK(stan.offer(2000)==First&&stan.offer(2000)==Repeated);
    CHECK(stan.offer(5000)==Raised&&stan.quote()==8500);
    CHECK(stan.offer(3000)==Lowered&&stan.quote()==9500);
    CHECK(stan.walkAway()&&stan.quote()==8500);
    CHECK(stan.walkAway()&&stan.quote()==8000);
    CHECK(stan.walkAway()&&stan.quote()==7900&&!stan.walkAway());
    for(int bits=0;bits<128;++bits){
        Bargain trade;
        int price=10000;
        for(int pass=0;pass<2;++pass){
            for(int i=0;i<7;++i){
                CHECK(trade.current()==Bargain::Extra(i));
                bool keep=bits&(1<<i);
                trade.chooseExtra(keep);
                if(!pass&&!keep&&i)price-=450;
                CHECK(trade.quote()==price&&trade.has(Bargain::Extra(i))==keep);
            }
        }
        for(int i=0;i<7;++i)trade.chooseExtra(true);
        CHECK(trade.quote()==10000);
    }
    Bargain deal;
    for(int i=0;i<7;++i)deal.chooseExtra(false);
    CHECK(deal.quote()==7300);
    CHECK(deal.offer(4000)==First&&deal.offer(5000)==Raised&&!deal.purchased());
    CHECK(deal.offer(5000)==Sold&&deal.purchased());
    CHECK(!deal.walkAway()&&deal.offer(5000)==Invalid);
    std::cout<<"OK Stan\n";
}
