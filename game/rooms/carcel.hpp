#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/tienda.hpp"
#include "game/puzzles/grog.hpp"
#include "engine/core/random.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::jail {
struct Prison {
    bool fresh=false,met=false,named=false,asked=false,ate=false;
    bool explainedCrime=false,explainedFlowers=false,explainedPlot=false;
    bool exchanged=false,file=false,idol=false;
    grog::Mugs mugs;
    int pact=0; // 0 sin noticias, 1 nota leída, 2 promesa de embarcar
    bool hasLetter=false;
    enum class Escape {
        None, Rat, Approach, Hatch, Raise, Drink, Tip, Rust, Melt, Recover, Return, Recall,
        Open, Cross, Free, WalkOut, Thanks, Taunt, Laugh, Leave, Chase, Deal, WaitReturn,
        Name, Offer, Recruit, Think, StepBack, Hesitate, Turn, Distract, Trick, Run, Realize, Clever
    };
    Escape escape=Escape::None;
    bool offeredMug=false;
    void line(const std::string& key,bool player=false){
        for(auto& text:grog::lines.at(key))pages.say(player?Voice::Player:Voice::Other,text);
    }
    // LS 204–206. El repelente detiene el paseo solo durante la visita actual.
    bool repelled=false,turnPending=false;
    int waitRat=0;
    unsigned randomState=310204;
    // SC 1 fija seis unidades a 60 Hz por ciclo de guion.
    static constexpr int cycle=3,hissStart=5*cycle,hissEnd=hissStart+15*cycle;
    int lightTick=0;
    ScriptRandom lightRandom;
    std::array<int,3> lights{};
    Prison(){startLights();}
    void startLights(){
        lightRandom={};lightTick=0;
        for(auto& light:lights)light=lightRandom(3);
    }
    void advanceLights(){
        if(++lightTick<cycle)return;
        lightTick=0;
        for(auto& light:lights){
            int next;
            do next=lightRandom(3);while(next==light);
            light=next;
        }
    }
    void writeLights(std::ostream& out)const{
        out<<" @TORCHES "<<lightTick;
        for(int frame:lights)out<<' '<<frame;
        out<<' '<<lightRandom.first<<' '<<lightRandom.second;
    }
    bool readLights(std::istream& in){
        if(!(in>>lightTick)||lightTick<0||lightTick>=cycle)return false;
        for(int& frame:lights)if(!(in>>frame)||frame<0||frame>2)return false;
        std::int64_t first,second;
        auto valid=[](std::int64_t word){return word>0&&word<=UINT32_MAX&&(word&0x7fffffff);};
        if(!(in>>first>>second)||!valid(first)||!valid(second))return false;
        lightRandom={std::uint32_t(first),std::uint32_t(second)};
        return true;
    }
    int randomBelow(int count){
        return isla::drawSeeded(randomState,count);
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
    bool pouring()const{
        if(escape==Escape::Rat)return flight>=Flight::Raise&&flight<=Flight::Melt;
        return escape>=Escape::Hatch&&escape<=(offeredMug?Escape::Melt:Escape::Cross);
    }
    void drawPour(Screen& screen,const Actor& hero,int scale)const{
        // El traje 47 ya mira a la izquierda. Su segunda capa termina al corroer el cierre.
        bool rat=escape==Escape::Rat;
        int pose=rat?(flight==Flight::Raise?6:7):escape==Escape::Hatch?3:escape<Escape::Rust?6:7;
        bool splashing=rat?flight!=Flight::Melt:escape==Escape::Rust;
        int tick=!rat&&escape>Escape::Rust?22:!rat&&escape>=Escape::Drink&&escape<=Escape::Tip?3:elapsed/cycle;
        for(const auto& track:pourCostume.actions.at(4*pose+Left)){
            if(track.frames.empty())continue;
            int at=std::min(tick,int(track.frames.size())-1);
            while(at>0&&track.frames[at]<-2)--at;
            int frame=track.frames[at];
            if(frame>=0&&(track.layer!=2||splashing))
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
            if(elapsed<9)break;
            flight=Raise;elapsed=0;
            neighbour.path={{126,112}};
            if(!mugs.otisFree)prisoner.path={{54,125}};
            break;
        case Raise:
            if(!prisoner.path.empty()){elapsed=0;break;}
            if(elapsed<4*cycle)break;
            mugs.finishPour();prisoner.facing=Right;flight=Pour;elapsed=0;break;
        case Pour:
            if(elapsed==hissStart){effects.play(sounds::effect0047);flight=Hiss;}
            break;
        case Hiss:
            if(elapsed==hissEnd){effects.stop(sounds::effect0047);flight=Melt;}
            break;
        case Melt:
            if(elapsed<hissEnd+30)break;
            effects.play(sounds::effect0002);flight=Out;
            neighbour.path={{173,125}};break;
        case Out:
            if(!neighbour.path.empty())break;
            hero.facing=Front;neighbour.facing=Right;
            effects.play(sounds::effect0003);flight=Turn;elapsed=0;break;
        case Turn:
            if(elapsed==30){neighbour.facing=Left;flight=Look;}
            break;
        case Look:
            if(elapsed==60){flight=Run;neighbour.path={approach413};neighbour.tick=0;}
            break;
        case Run:
            if(!neighbour.path.empty())break;
            flight=Gone;escape=Escape::None;
            if(!mugs.otisFree){line("sarcasm");line("lawyer");}
            break;
        case Gone:break;
        }
    }
    void pour(int mug,int target,Verb verb){
        if(target==418&&verb==Verb::Give)offeredMug=true;
        using enum grog::Result;
        switch(mugs.beginUnlock(mug,target)){
        case EmptyMug:line("empty",true);break;
        case Ruined:line("ruined",true);break;
        case FreedOtis:
            stage(Escape::Approach);
            prisoner.path={{54,125}};break;
        case FreedRat:
            escape=Escape::Rat;
            flight=Flight::Approach;elapsed=0;neighbour.path.clear();break;
        default:break;
        }
    }
    // SC 67 y LS 208. Los delay del juego usan 60 unidades/segundo.
    // El vertido y el sonido cuentan las cesiones en ciclos completos.
    void stage(Escape next){escape=next;elapsed=0;}
    void advanceEscape(Actor& hero,audio::Effects& effects){
        using enum Escape;
        ++elapsed;
        hero.step();prisoner.step(3,1);
        bool waiting=!pages.empty();
        switch(escape){
        case Approach:
            if(hero.pos!=Point{98,127}){
                if(hero.path.empty())hero.path={{98,127}};
                break;
            }
            hero.facing=Left;
            if(prisoner.path.empty()){prisoner.facing=Right;stage(Hatch);}
            break;
        case Hatch:
            if(elapsed==18)stage(Raise);
            break;
        case Raise:
            if(elapsed==3*cycle){line("drink");stage(Drink);}
            break;
        case Drink:
            if(!waiting)stage(Tip);
            break;
        case Tip:
            if(elapsed<6)break;
            mugs.finishPour();
            line("darn");prisoner.path={{15,118}};stage(Rust);break;
        case Rust:
            if(elapsed==hissStart)effects.play(sounds::effect0047);
            if(elapsed==hissEnd){effects.stop(sounds::effect0047);stage(Melt);}
            break;
        case Melt:
            if(elapsed<(offeredMug?15:60))break;
            if(offeredMug)line("oops",true);
            stage(Recover);break;
        case Recover:
            if(!waiting){prisoner.path={{54,125}};stage(Return);}
            break;
        case Return:
            if(prisoner.path.empty()){prisoner.facing=Right;line("usedTo");stage(Recall);}
            break;
        case Recall:
            if(!waiting){effects.play(sounds::effect0002);stage(Open);}
            break;
        case Open:
            prisoner.path={{72,136}};stage(Cross);break;
        case Cross:
            if(!prisoner.path.empty())break;
            hero.facing=Front;line("free");effects.play(sounds::effect0003);stage(Free);break;
        case Free:
            if(!waiting){prisoner.path={{150,136}};stage(WalkOut);}
            break;
        case WalkOut:
            if(elapsed==6)hero.facing=Right;
            if(prisoner.path.empty()){prisoner.facing=Left;line("thanks");stage(Thanks);}
            break;
        case Thanks:
            if(waiting)break;
            if(pact==2){prisoner.path={{200,136}};stage(Taunt);}
            else{
                if(!named&&!introducedBySheriff)line("name");
                stage(Name);
            }
            break;
        case Taunt:
            if(prisoner.path.empty()){prisoner.facing=Left;line("fool");stage(Laugh);}
            break;
        case Laugh:
            if(!waiting){prisoner.facing=Front;line("laugh");stage(Leave);}
            break;
        case Leave:
            if(waiting)break;
            prisoner.path={approach413};hero.path={{hero.pos.x+30,127}};stage(Chase);break;
        case Chase:
            if(elapsed==1)line("but",true);
            if(!prisoner.path.empty()||!hero.path.empty()||!pages.empty())break;
            line("deal",true);stage(Deal);break;
        case Deal:
            if(!waiting)stage(WaitReturn);
            break;
        case WaitReturn:
            if(elapsed==30){hero.facing=Front;line("return",true);stage(None);}
            break;
        case Name:
            if(!waiting){line("offer");stage(Offer);}
            break;
        case Offer:
            if(elapsed==5)hero.path={{prisoner.pos.x-25,127}};
            if(elapsed<=5||!hero.path.empty()||waiting)break;
            line("crew",true);line("captive",true);stage(Recruit);break;
        case Recruit:
            if(!waiting)stage(Think);
            break;
        case Think:
            if(elapsed==30){line("see");stage(StepBack);}
            break;
        case StepBack:
            if(!waiting){prisoner.path={{hero.pos.x+45,136}};stage(Hesitate);}
            break;
        case Hesitate:
            if(prisoner.path.empty()){line("well");stage(Turn);}
            break;
        case Turn:
            if(!waiting){prisoner.facing=Left;stage(Distract);}
            break;
        case Distract:
            if(elapsed==2){line("pirate");line("distraction");stage(Trick);}
            break;
        case Trick:
            if(!waiting){hero.facing=Left;prisoner.path={approach413};stage(Run);}
            break;
        case Run:
            if(prisoner.path.empty()){hero.facing=Right;stage(Realize);}
            break;
        case Realize:
            if(elapsed==30){hero.facing=Front;line("trick",true);stage(Clever);}
            break;
        case Clever:
            if(!waiting){hero.facing=Right;line("clever",true);stage(None);}
            break;
        default:break;
        }
    }
    Dialogue pages;
    bool conversation=false,meal=false;
    enum class Inquiry { None, Innocence, Accusation };
    Inquiry inquiry=Inquiry::None;
    Actor prisoner{otis,{21,122},Right,{}};
    Actor neighbour{cellmate,{126,112},Left,{}};
    bool active()const{return escape!=Escape::None||conversation||!pages.empty();}
    const Hotspot* hit(Point p)const{
        for(int id:{418,416,417,413,414,415,925})
            for(auto& obj:scene.objects)if(obj.id==id&&obj.contains(p)){
                if(mugs.otisFree&&id==418)continue;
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
        if(inquiry==Inquiry::Innocence)return {"whyJail","doubt"};
        if(inquiry==Inquiry::Accusation){
            std::vector<std::string> topics{explainedFlowers?"repeatFlowers":"whichFlowers"};
            if(!explainedPlot)topics.push_back("whoFramed");
            topics.push_back(ate?"repeatFood":"prisonFood");
            return topics;
        }
        std::vector<std::string> out;
        if(!named)out.push_back("who");
        // LS 202, 01A0–030D. Tras la presentación se ofrece un tema pendiente cada vez.
        if(named&&!explainedCrime)out.push_back("crime");
        else if(!ate)out.push_back("food");
        else if(named&&!explainedFlowers)out.push_back("recallFlowers");
        else if(named&&!explainedPlot)out.push_back("suspect");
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
        inquiry=Inquiry::None;
        if(key=="who"){named=true;say("introduction");say("innocent");inquiry=Inquiry::Innocence;}
        if(key=="doubt")say("tooLong");
        if(key=="whyJail"||key=="crime"){
            explainedCrime=true;say(key=="whyJail"?"framed":"denyCrime");inquiry=Inquiry::Accusation;
        }
        if(key=="whichFlowers"||key=="repeatFlowers"||key=="recallFlowers"){
            explainedFlowers=true;
            if(key=="recallFlowers")say("becauseFlowers");
            say("flowerName");
        }
        if(key=="whoFramed"||key=="suspect"){explainedPlot=true;say("conspiracy");}
        if(key=="askFile"){asked=true;say("noFile");say("deal");}
        if(key=="help"){asked=true;say("free");say("vermin");say("trade");}
        if(key=="food"||key=="prisonFood"||key=="repeatFood"){
            ate=meal=true;say("menu");if(!exchanged)say("aunt");say("leftovers");
        }
        if(key=="gross"||key=="roast"){meal=false;say(key=="gross"?"asked":"tail");}
        if(key=="leave")conversation=false;
    }
    void skip(){
        // El override de LS 208 empieza tras la presentación. SC 67 no lo instala.
        if(escape>=Escape::Offer&&escape<=Escape::Clever){
            prisoner.path.clear();pages.clear();stage(Escape::None);return;
        }
        if(!pages.empty())pages.clear();
        else if(visit==Visit::None){conversation=meal=false;inquiry=Inquiry::None;}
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
        advanceLights();
        pages.step();
        if(escape==Escape::Rat){advanceRat(hero,effects);return;}
        patrol();
        if(escape!=Escape::None){
            advanceEscape(hero,effects);return;
        }
        if(visit!=Visit::None)advanceVisit(hero,metSheriff);
        if(visit>=Visit::Approach&&visit<=Visit::Return)return;
        if(active()){
            if(prisoner.pos!=Point{54,125})prisoner.path={{54,125}};
            else {prisoner.path.clear();prisoner.facing=Right;}
        }else if(prisoner.path.empty())prisoner.path.push_back(prisoner.pos.x<50?Point{73,118}:Point{21,122});
        prisoner.step(2,1);
    }
    bool outsideCell()const{
        return mugs.otisFree&&escape>=Escape::Open&&escape<Escape::Realize&&
            !(escape>=Escape::Chase&&escape<=Escape::WaitReturn&&prisoner.path.empty());
    }
    void drawFreed(Screen& screen)const{
        bool talking=!pages.empty()&&pages.current().voice==Voice::Other&&!speaking();
        prisoner.render(screen,0,255,0,talking);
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
        if(mugs.otisFree){
            bool open=escape==Escape::Open||escape==Escape::Cross;
            if(open){
                screen.tile(img414,{32,72},0);
                if(escape==Escape::Cross)screen.tile(img421,{56,96},0);
            }else if(escape<=Escape::Rat||escape>=Escape::Melt)screen.tile(img420,{72,88},0);
            if(escape<=Escape::Rat||escape>=Escape::Open)return;
            if(escape<Escape::Hatch||escape>=Escape::Rust){
                prisoner.render(screen,0,255,escape<Escape::Open,talking);
                return;
            }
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
