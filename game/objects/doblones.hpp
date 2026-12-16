#pragma once
#include <array>
#include <string>
namespace lookout {
// El objeto monetario sólo pertenece al jugador mientras haya saldo.
struct Purse {
    int balance=0;
    std::array<bool,7> spentFlags{};
    void change(int received,int spent){
        int next=balance+received-spent;
        if(next>balance)spentFlags.fill(false);
        balance=next;
    }
    std::u32string name()const{
        if(balance<=0)return {};
        if(balance==1)return U"1 doblón";
        auto digits=std::to_string(balance);
        return std::u32string(digits.begin(),digits.end())+U" doblones";
    }
    std::u32string look()const{return balance==1?U"Tengo un doblón.":U"Tengo "+name()+U".";}
};
}
