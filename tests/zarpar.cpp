#include "game/cinematics/zarpar.hpp"
#include <iostream>
using namespace lookout::departure;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(){
    using enum Boarding::Phase;
    for(int bits=0;bits<64;++bits){
        auto result=destination(bits&1,bits&2,bits&4,bits&8,bits&16,bits&32);
        if((bits&61)==61)CHECK(result==Destination::Boarding);
        else if((bits&3)==1)CHECK(result==Destination::Kidnapping);
        else CHECK(result==Destination::Town);
    }
    for(int i=0;i<4;++i)for(int j=0;j<4;++j){
        Boarding run;
        run.start();
        CHECK(run.lines.size()==22&&!run.choose(0));
        auto drain=[&](){while(!run.lines.empty())run.advance();};
        drain();CHECK(run.phase==OtisArrives);
        run.advance();CHECK(run.lines.front().key=="otis");
        drain();CHECK(run.options().size()==4&&!run.choose(-1)&&!run.choose(4));
        CHECK(run.choose(i)&&run.lines.front().key==Boarding::otis[i]);
        CHECK(run.lines.back().key==(i%2?"help":"opportunity"));
        drain();CHECK(run.phase==CarlaArrives);
        run.advance();CHECK(run.lines.back().key=="pay");
        drain();CHECK(run.options().size()==4&&run.choose(j));
        CHECK(run.lines[1].key==(j==3?"retort":"warning"));
        auto checkSkip=[&](){
            auto copy=run;
            copy.skip();
            return copy.phase==(j==3?run.phase:Title)&&
                   copy.lines.size()==(j==3?run.lines.size():0);
        };
        CHECK(checkSkip());
        CHECK(!run.choose(2));drain();CHECK(run.phase==MeathookArrives);
        CHECK(checkSkip());
        run.advance();CHECK(run.lines.size()==6&&run.lines.back().key=="hard");
        CHECK(checkSkip());
        drain();CHECK(run.phase==Title);
        run.advance();CHECK(run.phase==Crossing&&run.lines.back().key=="plan");
        drain();CHECK(run.phase==Deck);
        run.start();CHECK(run.phase==Deck);
    }
    Boarding fast;
    fast.start();fast.skip();CHECK(fast.choose(1));
    fast.skip();fast.advance();fast.advance();fast.advance();CHECK(fast.choose(2));
    fast.skip();CHECK(fast.phase==Title);
    fast.skip();CHECK(fast.phase==Deck);
    std::cout<<"OK 64 condiciones, 16 conversaciones y saltos\n";
}
