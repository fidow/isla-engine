#include "engine/graphics/actor_order.hpp"
#include <iostream>
#include <string_view>
#include <vector>

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--trace"){
        int count;
        std::cin.tie(nullptr);
        while(std::cin>>count){
            isla::ActorOrder order;
            for(int i=0;i<count;++i){
                int id,y;
                if(!(std::cin>>id>>y))return 1;
                order.add(id,y);
            }
            order.each([](int id){std::cout<<id<<' ';});
            std::cout<<'\n';
        }
        return 0;
    }
    isla::ActorOrder order;
    std::vector<int> drawn;
    auto draw=[&](int id){drawn.push_back(id);};
    order.each(draw);
    if(!drawn.empty())return 1;
    order.add(11,134);
    order.add(1,132);
    order.each(draw);
    if(drawn!=std::vector<int>{1,11})return 2;
    drawn.clear();
    order.add(1,135);
    order.each(draw);
    if(drawn!=std::vector<int>{11,1})return 3;
    drawn.clear();
    order.add(1,132);
    order.add(4,132);
    order.each(draw);
    if(drawn!=std::vector<int>{4,1,11})return 4;
    return 0;
}
