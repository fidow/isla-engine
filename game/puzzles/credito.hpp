#pragma once
#include <array>
#include <stdexcept>

namespace lookout::store {
// LS 201–205 de la tienda. El tendero y el jugador usan la misma secuencia.
class CreditPuzzle {
public:
    using Sequence=std::array<int,4>;
    enum class Turn { Pull, Push };
    enum class Result { Turning, Reset, Note, Empty };
    struct Run { Turn turn; int count; };
private:
    Sequence code;
    int group=0,count=0,frame=0;
    bool correct=true,taken=false;
    Turn last=Turn::Pull;
    void reset(){
        group=count=frame=0;
        correct=true;last=Turn::Pull;
    }
public:
    explicit CreditPuzzle(Sequence sequence,bool claimed=false):code(sequence),taken(claimed){
        for(int n:code)if(n<1||n>4)throw std::invalid_argument("Giro fuera del intervalo 1 a 4");
    }
    template<class Random> static CreditPuzzle generate(Random random,bool claimed=false){
        Sequence combination;
        for(auto& n:combination)n=1+random(4);
        return CreditPuzzle(combination,claimed);
    }
    Run demonstration(int index)const{
        return {index%2?Turn::Push:Turn::Pull,code.at(index)};
    }
    int handle()const{return 404+frame;}
    Turn suggested()const{return last;}
    bool claimed()const{return taken;}
    Result move(Turn turn){
        frame=(frame+(turn==Turn::Pull?3:1))%4;
        if(turn==last)++count;
        else{
            if(count!=code[group])correct=false;
            ++group;count=1;
        }
        if(group>3||count>4){reset();return Result::Reset;}
        if(group==3&&count==code[group]&&correct){
            reset();
            if(taken)return Result::Empty;
            taken=true;
            return Result::Note;
        }
        last=turn;
        return Result::Turning;
    }
};
}
