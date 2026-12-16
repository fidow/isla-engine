#pragma once
#include "game/rooms/tienda.hpp"
#include "game/puzzles/grog.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::jail {
struct Prison {
    bool fresh=false,met=false,named=false,asked=false,ate=false;
    bool exchanged=false,file=false,idol=false;
    grog::Mugs mugs;
    int pact=0; // 0 sin noticias, 1 nota leída, 2 promesa de embarcar
    bool hasLetter=false;
    enum class Escape { None, Drink, Rust, Open, Offer, Run, Rat };
    Escape escape=Escape::None;
    bool direct=false;
    void line(const std::string& key,bool player=false){
        for(auto& text:grog::lines.at(key))pages.say(player?Voice::Player:Voice::Other,text);
    }
    // LS 204–206. El repelente detiene el paseo solo durante la visita actual.
    bool repelled=false,turnPending=false;
    int waitRat=0;
    unsigned randomState=310204;
    std::array<int,3> lights{0,1,2};
    int randomBelow(int count){
        randomState=1664525u*randomState+1013904223u;
        return int((randomState>>8)%count);
    }
    void resetRat(bool sprayed=false){
        repelled=sprayed;waitRat=0;turnPending=false;
        neighbour.pos={126,112};neighbour.path.clear();neighbour.facing=Left;
        neighbour.pose=neighbour.tick=0;
    }
    void repel(){
        if(repelled||mugs.ratFree){say("enoughSpray",true);return;}
        repelled=true;
        neighbour.path={{126,112}};neighbour.tick=0;
    }
    void patrol(){
        if(mugs.ratFree)return;
        neighbour.step(repelled?10:4,2);
        if(repelled||!neighbour.path.empty())return;
        if(waitRat&&--waitRat)return;
        if(turnPending)neighbour.facing=randomBelow(2)?Left:Right;
        else{
            constexpr int columns[]={126,150,166};
            neighbour.path={{columns[randomBelow(3)],112}};
        }
        turnPending=!turnPending;
        waitRat=25+randomBelow(126);
    }
    enum class Flight { Approach, Face, Raise, Pour, Hiss, Melt, Out, Turn, Look, Run, Gone };
    Flight flight=Flight::Gone;
    int elapsed=0;
    bool pouring()const{return flight>=Flight::Raise&&flight<=Flight::Melt;}
    void drawPour(Screen& screen,const Actor& hero,int scale)const{
        // El traje 47 ya mira a la izquierda. Su segunda capa termina al corroer el cierre.
        int pose=flight==Flight::Raise?6:7;
        for(const auto& track:pourCostume.actions.at(4*pose+Left)){
            if(track.frames.empty())continue;
            int at=std::min(elapsed,int(track.frames.size())-1);
            while(at>0&&track.frames[at]<-2)--at;
            int frame=track.frames[at];
            if(frame>=0&&(track.layer!=2||flight!=Flight::Melt))
                screen.draw(pourCostume.atlas,pourCostume.cells.at(frame),hero.pos,false,scale,0,0);
        }
    }
    // SC 67, 0308–04C5. SC 26 vuelve a cerrar la celda tras cruzar el umbral.
    void advanceRat(Actor& hero,audio::Effects& effects){
        using enum Flight;
        ++elapsed;
        prisoner.step(2,1);
        neighbour.step(repelled?10:4,2);
        switch(flight){
        case Approach:
            if(hero.pos!=Point{194,120}){
                if(hero.path.empty())hero.path={{194,120}};
                hero.step();
                if(!hero.path.empty())break;
            }
            hero.facing=Left;elapsed=0;flight=Face;break;
        case Face:
            if(elapsed<18)break;
            flight=Raise;elapsed=0;
            neighbour.path={{126,112}};
            if(!mugs.otisFree)prisoner.path={{54,125}};
            break;
        case Raise:
            if(!prisoner.path.empty()||elapsed<4)break;
            prisoner.facing=Right;flight=Pour;elapsed=0;break;
        case Pour:
            if(elapsed==5){effects.play(sounds::effect0047);flight=Hiss;}
            break;
        case Hiss:
            if(elapsed==20){effects.stop(sounds::effect0047);flight=Melt;}
            break;
        case Melt:
            if(elapsed<80)break;
            effects.play(sounds::effect0002);flight=Out;
            neighbour.path={{173,125}};break;
        case Out:
            if(!neighbour.path.empty())break;
            hero.facing=Front;neighbour.facing=Right;
            effects.play(sounds::effect0003);flight=Turn;elapsed=0;break;
        case Turn:
            if(elapsed==60){neighbour.facing=Left;flight=Look;}
            break;
        case Look:
            if(elapsed==120){flight=Run;neighbour.path={approach413};neighbour.tick=0;}
            break;
        case Run:
            if(!neighbour.path.empty())break;
            flight=Gone;escape=Escape::None;
            if(!mugs.otisFree){line("sarcasm");line("lawyer");}
            break;
        case Gone:break;
        }
    }
    void pour(int mug,int target){
        using enum grog::Result;
        switch(mugs.unlock(mug,target)){
        case EmptyMug:line("empty",true);break;
        case Ruined:line("ruined",true);break;
        case FreedOtis:
            direct=target==418;
            escape=Escape::Drink;
            prisoner.path={{54,125}};
            line("drink");line("darn");break;
        case FreedRat:
            escape=Escape::Rat;
            flight=Flight::Approach;elapsed=0;neighbour.path.clear();break;
        default:break;
        }
    }
    void advanceEscape(){
        using enum Escape;
        if(!pages.empty()||!prisoner.path.empty())return;
        switch(escape){
        case Drink:
            escape=Rust;prisoner.path={{15,118},{54,125}};
            if(direct)line("oops",true);
            line("usedTo");break;
        case Rust:
            escape=Open;prisoner.path={{72,136},{150,136}};
            line("free");line("thanks");break;
        case Open:
            escape=Offer;
            if(pact==2){line("fool");line("laugh");}
            else{
                if(!named&&!introducedBySheriff){line("name");named=true;}
                line("offer");line("crew",true);line("captive",true);
                line("see");line("well");line("pirate");line("distraction");
            }
            break;
        case Offer:
            escape=Run;prisoner.path={approach413};break;
        case Run:
            escape=None;
            if(pact==2){line("but",true);line("deal",true);line("return",true);}
            else{line("trick",true);line("clever",true);}
            break;
        default:break;
        }
    }
    Dialogue pages;
    bool conversation=false,meal=false;
    Actor prisoner{otis,{21,122},Right,{}};
    Actor neighbour{cellmate,{126,112},Left,{}};
    bool active()const{return escape!=Escape::None||conversation||!pages.empty();}
    const Hotspot* hit(Point p)const{
        for(int id:{418,416,417,413,414,415,925})
            for(auto& obj:scene.objects)if(obj.id==id&&obj.contains(p)){
                if(mugs.otisFree&&(id==414||id==416||id==418))continue;
                if(id==418&&named){
                    static const Hotspot known=[](Hotspot h){h.name=lines.at("name").front();return h;}(obj);
                    return &known;
                }
                return &obj;
            }
        return nullptr;
    }
    void say(const std::string& key,bool player=false){
        for(auto& t:lines.at(key))pages.say(player?Voice::Player:Voice::Other,t);
    }
    // LS 202 y 209. La primera pregunta consume el tema aun si se pide un abogado.
    enum class Visit { None, Questions, Story, Enter, Interrupt, Approach, Answer, Retort,
                       Reply, Withdraw, Warning, Exit, Return, End };
    Visit visit=Visit::None;
    Actor sheriff{estate::foyer::sheriff,{289,116},Left,{}};
    bool introducedBySheriff=false,askedSheriff=false,knownSheriff=false,hasRemover=false;
    int pause=0;
    bool visible()const{return visit>=Visit::Enter&&visit<=Visit::Exit;}
    bool speaking()const{return !pages.empty()&&pages.current().cue==9;}
    void fester(const std::string& key){
        for(auto& text:lines.at(key))pages.say(Voice::Other,text,0,0,9);
    }
    void story(){
        say("wicked");say("oldSheriff");visit=Visit::Story;
    }
    void answer(const std::string& key){
        if(key=="smellsOtis"){
            prisoner.path={{45,125}};visit=Visit::Retort;return;
        }
        fester(key=="innocentOtis"?"judge":key=="privateOtis"?"privacy":"law");
        if(key!="lateOtis")say("pardon",true);
        fester("illegal");visit=Visit::Reply;
    }
    void advanceVisit(Actor& hero,bool& metSheriff){
        using enum Visit;
        if(pause){--pause;return;}
        sheriff.step();
        if(visit>=Approach&&visit<=Return)prisoner.step(2,1);
        if(!pages.empty()||!sheriff.path.empty())return;
        switch(visit){
        case Story:
            introducedBySheriff=metSheriff=true;
            say("suspicious");pause=3;sheriff.path={{262,120}};visit=Enter;break;
        case Enter:
            sheriff.facing=Left;hero.facing=Right;
            fester("enoughOtis");say("surprised");visit=Interrupt;break;
        case Interrupt:
            prisoner.path={{15,118}};sheriff.path={{hero.pos.x+50,hero.pos.y}};
            visit=Approach;break;
        case Approach:
            fester("vagrant");visit=Answer;break;
        case Retort:
            if(!prisoner.path.empty())break;
            say("sarcastic");fester("citizens");say("pardon",true);fester("illegal");visit=Reply;break;
        case Reply:
            sheriff.path={{262,120}};visit=Withdraw;break;
        case Withdraw:
            sheriff.facing=Left;pause=2;visit=Warning;break;
        case Warning:
            fester("watching");visit=Exit;break;
        case Exit:
            if(sheriff.pos!=approach413){sheriff.path={approach413};break;}
            prisoner.path={{54,125}};visit=Return;break;
        case Return:
            if(!prisoner.path.empty())break;
            prisoner.facing=Right;pause=4;visit=End;break;
        case End:
            say("foolOtis");say("troubleOtis");conversation=false;visit=None;break;
        default:break;
        }
    }
    void begin(){
        conversation=true;
        say(met?"again":"rescue");
        met=true;
    }
    std::vector<std::string> options(bool spray)const{
        if(!conversation||!pages.empty())return {};
        if(visit==Visit::Questions)return {"festerWhat","festerWhy","festerJail","festerBye"};
        if(visit==Visit::Answer)return {"innocentOtis","smellsOtis","privateOtis","lateOtis"};
        if(visit!=Visit::None)return {};
        if(meal)return {"gross","roast"};
        std::vector<std::string> out;
        if(!named)out.push_back("who");
        if(!ate)out.push_back("food");
        if(!asked&&!exchanged)out.push_back(spray?"askFile":"help");
        if(!hasRemover&&!askedSheriff)out.push_back(knownSheriff?"mockSheriff":"askSheriff");
        if(hasLetter&&pact<2)out.push_back(pact?"enlist":"news");
        out.push_back("leave");
        return out;
    }
    void select(int n,bool spray){
        auto list=options(spray);
        if(n<0||n>=int(list.size()))return;
        auto key=list[n];
        if(key=="news"){
            pact=1;line(key,true);line("what");line("note",true);line("kidnapped");line("anger");line("door");return;
        }
        if(key=="enlist"){pact=2;line(key,true);line("yes");line("until");conversation=false;return;}
        say(key,true);
        if(key=="askSheriff"||key=="mockSheriff"){
            askedSheriff=true;
            if(knownSheriff){say("dryReply");story();}
            else{say("warningFester");visit=Visit::Questions;}
            return;
        }
        if(visit==Visit::Questions){
            if(key=="festerBye"){say("cheapLawyer");visit=Visit::None;conversation=false;return;}
            if(key=="festerJail")say("denyFester");
            story();return;
        }
        if(visit==Visit::Answer){answer(key);return;}
        if(key=="who"){named=true;say("introduction");say("innocent");}
        if(key=="askFile"){asked=true;say("noFile");say("deal");}
        if(key=="help"){asked=true;say("free");say("vermin");say("trade");}
        if(key=="food"){ate=meal=true;say("menu");if(!exchanged)say("aunt");say("leftovers");}
        if(key=="gross"||key=="roast"){meal=false;say(key=="gross"?"asked":"tail");}
        if(key=="leave")conversation=false;
    }
    void skip(){
        if(!pages.empty())pages.clear();
        else if(visit==Visit::None)conversation=meal=false;
    }
    void interact(Verb verb,int item,store::Shop& shop){
        if(verb==Verb::Look){say("nervous",true);return;}
        if(verb==Verb::Give||verb==Verb::Use){
            if(item==409&&shop.mintBought&&!fresh){
                fresh=true;say("fresh");begin();
            }else if(item==889&&fresh&&!exchanged){
                exchanged=true;say("thanks");say(asked?"promised":"gift");
            }else if(item==893)say(file?"needFile":"hate",file);
            else {say("freedom");if(!fresh)say("mintHint");else if(asked&&!exchanged)say("ratHint");}
            if(!shop.mintUnlocked)say("smell",true);
        }else if(fresh)begin();
        else if(shop.mintUnlocked)say("refuse",true);
        else {say("victim");say("breath",true);say("disgust",true);say("rats");}
        shop.mintUnlocked=true;
    }
    void step(Actor& hero,bool& metSheriff,audio::Effects& effects){
        // LS 207 elige otra imagen en cada uno de los tres grupos de llamas.
        for(auto& light:lights)light=(light+1+randomBelow(2))%3;
        pages.step();
        if(escape==Escape::Rat){advanceRat(hero,effects);return;}
        patrol();
        if(escape!=Escape::None){
            prisoner.step(3,1);advanceEscape();return;
        }
        if(visit!=Visit::None)advanceVisit(hero,metSheriff);
        if(visit>=Visit::Approach&&visit<=Visit::Return)return;
        if(active()){
            if(prisoner.pos!=Point{54,125})prisoner.path={{54,125}};
            else {prisoner.path.clear();prisoner.facing=Right;}
        }else if(prisoner.path.empty())prisoner.path.push_back(prisoner.pos.x<50?Point{73,118}:Point{21,122});
        prisoner.step(2,1);
    }
    void draw(Screen& screen)const{
        const Bitmap flames[]={img424,img425,img426,img427,img428,img429,img430,img431,img432};
        for(int i=0;i<3;++i)screen.tile(flames[3*i+lights[i]],{96+96*i,72},0);
        if(visible())sheriff.render(screen,0,255,false,speaking());
        bool talking=!pages.empty()&&pages.current().voice==Voice::Other&&!speaking();
        if(flight==Flight::Out){
            screen.tile(img415,{136,80},0);screen.tile(img423,{160,96},0);
        }else if(mugs.ratFree&&flight>=Flight::Melt)screen.tile(img422,{168,88},0);
        if(!mugs.ratFree||escape==Escape::Rat){
            bool fast=flight==Flight::Run||(repelled&&!neighbour.path.empty());
            neighbour.render(screen,0,255,flight<Flight::Out||!mugs.ratFree,false,nullptr,fast?6:0);
        }
        if(mugs.otisFree&&escape!=Escape::Drink){
            if(escape==Escape::Rust){screen.tile(img420,{72,88},0);prisoner.render(screen,0,255,true);}
            else{
                screen.tile(img421,{56,96},0);
                if(escape==Escape::Open||escape==Escape::Offer||escape==Escape::Run)
                    prisoner.render(screen,0,255,false);
            }
            return;
        }
        if(!active()||prisoner.pos!=Point{54,125}||(visit>=Visit::Approach&&visit<=Visit::Return)){
            prisoner.render(screen,0,255,true,talking);
            return;
        }
        // LS 202 abre la mirilla antes de colocar los brazos y la cabeza.
        screen.tile(img419,{48,80},0);
        const auto& tracks=otis.actions.at(4*(talking?12:13)+Right);
        for(auto& layer:tracks){
            if(layer.frames.empty()||layer.layer<2)continue;
            int frame=layer.frames[(prisoner.tick/5)%layer.frames.size()];
            if(frame>=0)screen.draw(otis.atlas,otis.cells.at(frame),prisoner.pos,false,255,0,layer.layer==2);
        }
    }
    std::array<int,5> inventory(bool raided,const store::Shop& shop)const{
        return {raided?892:0,raided&&!idol?890:0,raided&&!idol?891:0,
                idol?884:exchanged?893:raided?889:0,shop.mintBought&&!fresh?409:0};
    }
    const std::u32string& title(int id)const{
        if(id==409)return lines.at("mint").front();
        if(id==893)return lines.at(file?"file":"cake").front();
        if(id==884)return lines.at("idol").front();
        return estate::foyer::script.at("items").at(id==892?0:id==890?1:id==891?2:3);
    }
};
}
