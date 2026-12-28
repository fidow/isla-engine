#include "game/objects/ordenes.hpp"
#include <array>
#include <iostream>
#include <string_view>

#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(int argc,char** argv){
    using namespace lookout;
    OrderHistory orders;
    OrderReset timer;
    isla::ScriptRandom random;
    if(argc==2&&std::string_view(argv[1])=="--trace"){
        char op;
        while(std::cin>>op){
            bool rejected=false;
            if(op=='o'){
                int a,b;
                if(!(std::cin>>a>>b))return 2;
                rejected=orders.submit(a,b);
            }else if(op=='s')timer.start();
            else if(op=='t'){
                for(int i=0;i<isla::ScriptClock::cycles(1);++i)timer.step(orders,random);
            }else return 2;
            std::cout<<orders.reversals<<' '<<orders.first<<' '<<orders.second<<' '
                     <<rejected<<' '<<random.first<<' '<<random.second<<'\n';
        }
        return 0;
    }
    constexpr std::array items{333,410,497,630,683,889,890};
    for(int a:items)for(int b:items){
        OrderHistory h;
        CHECK(h.mutualUse(a,b)==(a!=b));
        if(a==b)continue;
        for(int tick=1;tick<=12;++tick){
            CHECK(h.forwarding()&&h.stepUse()==(tick==12));
            if(tick<12)CHECK(h.reversals==tick/3);
        }
        CHECK(!h.forwarding()&&!h.reversals&&h.first==b&&h.second==a);
        CHECK(h.mutualUse(a,b));
        for(int tick=1;tick<=9;++tick)CHECK(h.stepUse()==(tick==9));
        CHECK(h.mutualUse(a,b));
        h.cancel();
        for(int tick=1;tick<=12;++tick)CHECK(!h.stepUse());
    }
    CHECK(!orders.mutualUse(333,411)&&!orders.first);
    CHECK(!orders.submit(333,497));
    CHECK(!orders.submit(497,333));
    CHECK(!orders.submit(333,497));
    CHECK(!orders.submit(497,333));
    for(int i=0;i<100;++i)timer.step(orders,random);
    CHECK(orders.reversals==3&&random==isla::ScriptRandom{});
    timer.start();
    for(int i=0;i<32;++i)timer.step(orders,random);
    CHECK(orders.reversals==3&&random==isla::ScriptRandom{});
    timer.step(orders,random);
    CHECK(!orders.reversals&&orders.first==497&&orders.second==333);
    CHECK(!orders.submit(333,497)&&orders.reversals==1);
    auto next=random;
    timer.stop();
    for(int i=0;i<40;++i)timer.step(orders,random);
    CHECK(random==next&&orders.reversals==1);
    CHECK(!orders.submit(333,497)&&!orders.reversals);
    std::cout<<"OK SC 2, SC 13 y 42 pares de objetos\n";
}
