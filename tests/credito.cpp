#include "game/puzzles/credito.hpp"
#include <iostream>
using Puzzle=lookout::store::CreditPuzzle;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
int main(){
    using enum Puzzle::Turn;
    using enum Puzzle::Result;
    for(int seed=0;seed<256;++seed){
        auto puzzle=Puzzle::generate([value=seed](int bound)mutable{
            int n=value%bound;value/=bound;return n;
        });
        CHECK(puzzle.suggested()==Pull);
        auto wrong=puzzle;
        CHECK(wrong.move(Push)==Turning&&wrong.handle()==405);
        CHECK(wrong.move(Pull)==Turning&&wrong.move(Push)==Turning);
        CHECK(wrong.move(Pull)==Reset&&!wrong.claimed());
        CHECK(wrong.handle()==404);
        for(int i=1;i<=4;++i)CHECK(wrong.move(Pull)==Turning&&wrong.handle()==404+(4-i)%4);
        CHECK(wrong.move(Pull)==Reset);
        for(int attempt=0;attempt<2;++attempt){
            for(int i=0;i<4;++i){
                auto run=puzzle.demonstration(i);
                CHECK(run.turn==(i%2?Push:Pull)&&run.count==1+((seed>>(2*i))&3));
                for(int j=1;j<=run.count;++j){
                    auto expected=(i==3&&j==run.count)?(attempt?Empty:Note):Turning;
                    CHECK(puzzle.move(run.turn)==expected);
                }
            }
            CHECK(puzzle.handle()==404&&puzzle.claimed());
        }
    }
    std::cout<<"OK 256 combinaciones\n";
}
