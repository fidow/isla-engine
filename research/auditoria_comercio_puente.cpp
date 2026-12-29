// Contraste de LF 57. Emitir cada diferencia de índice VGA respecto al
// fondo y el contador de la página visible, incluido el último ciclo.
#include "game/partida.hpp"
#include <iostream>
#include <map>

int main(){
    using namespace lookout;
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen screen(indices.data(),bridge::scene.mask,font,prologue::smallFont,prologue::smallHeight);
    auto background=[&](){screen.background(bridge::scene.background,0);};
    background();
    const auto backdrop=screen.pixels;
    std::cout<<"base";
    for(int p=0;p<320*144;++p)std::cout<<' '<<backdrop[p];
    std::cout<<'\n';
    using enum bridge::Cue;
    for(std::string_view kind:{
        "shout0","shout1","shout2","shout3","first","again","tease",
        "trick","hungry","laugh","pirate","yes","fool","dog",
        "hesitation","good","offer","fine","want","silly","chances",
        "fish","small","attractive","wrong","distraction","salty","food",
        "squirrel"}){
        int choice=kind.starts_with("shout")?kind.back()-'0':-1;
        bridge::Toll toll;
        toll.enter(std::max(0,choice));
        Actor hero{guybrush,{91,125},Right,{}};
        Kitchen kitchen;
        kitchen.place[Kitchen::Fish]=Kitchen::Bag;
        if(kind=="first"||kind=="again"){
            toll.greeted=kind=="again";
            toll.begin();
        }else if(kind=="fish")toll.give(Kitchen::Fish,kitchen);
        else if(kind=="wrong")toll.give(Kitchen::Meat,kitchen);
        else if(kind=="small")toll.give(497,kitchen);
        else if(kind=="attractive")toll.give(586,kitchen);
        else if(kind=="squirrel")toll.useRepellent();
        else if(choice<0){
            toll.menu=bridge::Toll::Menu::Done;
            static const std::map<std::string_view,bridge::Cue> replies{
                {"tease",tease},{"trick",trick},{"hungry",hungry},{"laugh",laugh},
                {"pirate",pirate},{"yes",yes},{"fool",fool},{"dog",dog},
                {"hesitation",hesitation},{"good",good},{"offer",offer},{"fine",fine},
                {"want",want},{"silly",silly},{"chances",chances},{"distraction",distraction},
                {"salty",salty},{"food",food},
            };
            toll.say(replies.at(kind));
            if(kind=="hesitation")toll.say(chuckle);
            if(kind=="silly")toll.say(chances);
        }
        bool started=false;
        for(int t=0;t<400;++t){
            if(t%3==0){
                background();
                toll.drawGuard(screen);
                int timer=toll.shout;
                if(timer)toll.speech(screen,bridge::lines.at(bridge::Cue::none).front(),2);
                else if(toll.visiblePage()){
                    auto& page=toll.pages.current();
                    toll.speech(screen,page.text,2);
                    timer=page.duration;
                }
                std::cout<<kind<<' '<<t<<' '<<timer;
                for(int p=0;p<320*144;++p)if(screen.pixels[p]!=backdrop[p])
                    std::cout<<' '<<p<<' '<<screen.pixels[p];
                std::cout<<'\n';
                if(timer)started=true;
                if(started&&!timer&&toll.pages.empty())break;
            }
            if(choice>=0){
                toll.warningStep([&]{return 3-choice;});
                toll.guard.step();
            }else toll.step(hero);
        }
    }
}
