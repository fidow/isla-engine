#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/inventory/actions.hpp"
#include "game/puzzles/credito.hpp"
#include "game/objects/puerta.hpp"
#include <istream>
#include <ostream>
#include <optional>
#include "game/rooms/isla.hpp"
#include "game/objects/doblones.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::store {
struct Article {
    bool held=false,paid=false,quoted=false;
    bool due()const{return held&&!paid;}
};
struct Shop {
    Article spade,blade;
    InteriorDoor door;
    bool open=false,mintUnlocked=false,mintBought=false;
    Actor owner{keeper,{289,135},Left,{}};
    isla::RoomWalk ownerWalk,customerWalk;
    Dialogue pages;
    // LS 212 habla mientras el jugador puede seguir caminando y eligiendo objetos.
    Dialogue remarks;
    static constexpr int firstRemark=isla::ScriptClock::delay(900);
    static constexpr int beforeBellEntry=isla::ScriptClock::delay(60);
    static constexpr int afterBellEntry=isla::ScriptClock::delay(30);
    int waitForRemark=firstRemark;
    bool caughtLeaving=false;
    // Compatibilidad de @BROWSE y @SHOP. Las partidas nuevas toman los
    // sorteos del estado compartido de los guiones.
    unsigned remarkSeed=30;
    static constexpr unsigned initialSeed=7919;
    unsigned visitSeed=initialSeed;
    bool errand=false;
    int greeting=0,bellDelay=0;
    bool greetingMessage=false;
    bool afterBell=false;
    void arrive(bool following,int draw){
        quiet();
        afterBell=false;
        away=following||draw==0;
        owner.path.clear();owner.pos={289,135};owner.facing=Left;owner.tick=0;
        greeting=away?0:isla::ScriptClock::delay(60);
    }
    // Identificadores persistentes de @BROWSE. Mantener el orden de los comentarios.
    static constexpr Cue comments[]={Cue::sale,Cue::hurry,Cue::steal,Cue::faster,Cue::buy,
        Cue::museum,Cue::time,Cue::comeOn,Cue::think,Cue::shelter,Cue::asleep,Cue::help,Cue::bargain};
    enum Greeting { Welcome=14, Watching, Reminder, RepeatedReminder };
    void queueRemark(int kind){
        greetingMessage=kind>=Welcome;
        auto tell=[&](Cue key){
            const int span=Screen::fixedSpeechWidth(std::clamp(owner.pos.x,80,240));
            for(auto& text:lines.at(key))
                remarks.sayWrapped(Voice::Other,text,prologue::smallFont,span,0,0,kind);
        };
        if(!greetingMessage)tell(comments[kind-1]);
        else if(kind==Welcome||kind==Watching)tell(kind==Watching?Cue::watching:Cue::welcome);
        else{
            tell(Cue::whereGone);tell(Cue::goneAgain);
            tell(kind==Reminder?Cue::warning:Cue::repeatWarning);
        }
    }
    void greet(){
        queueRemark(errand?(interceptions?Reminder:RepeatedReminder):(caughtLeaving?Watching:Welcome));
        errand=false;
    }
    void writeBrowse(std::ostream& out,bool inStore)const{
        bool present=inStore&&!away;
        bool speaking=present&&!remarks.empty();
        int delay=present?waitForRemark:firstRemark,arrival=present?greeting:0;
        if(remarkSeed==30&&delay==firstRemark&&!arrival&&!speaking)return;
        out<<" @BROWSE "<<remarkSeed<<' '<<delay<<' '<<arrival;
        if(speaking)out<<' '<<remarks.current().cue<<' '<<remarks.remainingPages()<<' '<<remarks.current().duration;
        else out<<" 0 0 0";
    }
    bool readBrowse(std::istream& in,bool inStore){
        std::string tag;
        long long seed;
        int kind,count,ticks;
        if(!(in>>tag>>seed>>waitForRemark>>greeting>>kind>>count>>ticks)||tag!="@BROWSE"
           ||seed<0||seed>4294967295LL||waitForRemark<0||waitForRemark>isla::ScriptClock::delay(1200)
           ||greeting<0||greeting>isla::ScriptClock::delay(60)||kind<0||kind>RepeatedReminder)return false;
        // Hasta 1.0.3 la espera inicial se guardaba como 450. No retocar
        // una cuenta atrás en curso que haya llegado a ese mismo valor.
        const bool initial=waitForRemark==firstRemark||waitForRemark==450;
        if((!inStore||away)&&(greeting||kind||!initial))return false;
        if((greeting||kind>=Welcome)&&!initial)return false;
        remarkSeed=unsigned(seed);
        if(!kind)return !count&&!ticks;
        if(greeting)return false;
        queueRemark(kind);
        return remarks.resume(count,ticks);
    }
    void quiet(){
        greeting=0;greetingMessage=false;
        remarks.clear();
        waitForRemark=firstRemark;
    }
    template<class Random> void browseStep(bool busy,Random&& random){
        if(away||(active()&&menu!=Menu::Greeting)){quiet();return;}
        if(greeting){
            if(--greeting==0){greet();waitForRemark=firstRemark;}
            return;
        }
        if(busy){remarks.clear();greetingMessage=false;}
        else if(!remarks.empty()){
            remarks.step();
            if(greetingMessage){greetingMessage=!remarks.empty();return;}
        }
        if(waitForRemark>0)--waitForRemark;
        if(waitForRemark||busy||!remarks.empty())return;
        int kind;
        Cue cue;
        do{kind=random(13)+1;cue=comments[kind-1];}
        while((cue==Cue::sale&&spade.paid)||(cue==Cue::bargain&&blade.paid)||
              (cue==Cue::steal&&!caughtLeaving));
        queueRemark(kind);
        waitForRemark=isla::ScriptClock::delay(60*(10+random(11)));
    }
    enum class Menu { Closed, Ask, Item, Offer, Done, Employment, Profession, Fetch, ReturnNote, Leave, ComeBack, OpenSafe, Collect, Greeting, Restock, PayItem, PayMint, Browse, Farewell, Files };
    Menu menu=Menu::Closed;
    bool redeemed=false;
    bool referred=false,askedJob=false,away=false,rang=false,masterKnown=false;
    bool hasRepellent=false,needsRepellent=false,askedFile=false,askedSpray=false;
    std::optional<CreditPuzzle> safe;
    std::string turns="-";
    int group=0,remaining=0,pause=0,display=404;
    enum class Motion { Waiting, Walking, Turning, Showing, Returning };
    Motion motion=Motion::Waiting;
    bool hasCredit()const{return !redeemed&&safe&&safe->claimed();}
    template<class Random> void enter(Random random){
        quiet();
        if(!safe)safe=CreditPuzzle::generate(random);
    }
    // EN 30:0094 llama a LS 205 solo en la primera visita. El sorteo
    // de presencia en 00A1 se ejecuta también durante el viaje a Carla.
    void visit(bool following,isla::ScriptRandom& random){
        enter([&](int n){return random(n);});
        arrive(following,random(4));
    }
    void write(std::ostream& out)const{
        out<<' '<<referred<<' '<<askedJob<<' '<<away<<' '<<rang<<' '<<(safe&&safe->claimed());
        for(int i=0;i<4;++i)out<<' '<<(safe?safe->demonstration(i).count:0);
        out<<' '<<turns;
    }
    bool read(std::istream& in){
        bool claimed;
        CreditPuzzle::Sequence code;
        if(!(in>>referred>>askedJob>>away>>rang>>claimed))return false;
        for(auto& n:code)if(!(in>>n)||n<0||n>4)return false;
        if(!(in>>turns)||turns.size()>17||turns.front()!='-'||(askedJob&&!referred))return false;
        if(code==CreditPuzzle::Sequence{})return !claimed&&!away&&!rang&&!askedJob&&turns=="-";
        for(int n:code)if(!n)return false;
        safe.emplace(code,claimed);
        for(char c:turns.substr(1)){
            if(c!='P'&&c!='T')return false;
            if(safe->move(c=='P'?CreditPuzzle::Turn::Push:CreditPuzzle::Turn::Pull)!=CreditPuzzle::Result::Turning)return false;
        }
        display=safe->handle();
        return true;
    }
    void handle(Verb action){
        using enum CreditPuzzle::Turn;
        if(!safe)return;
        auto direction=action==Verb::Use?safe->suggested():action==Verb::Push?Push:Pull;
        if(!away){
            say(direction==Push?Cue::stayAway:Cue::hands);
            menu=Menu::Done;return;
        }
        auto result=safe->move(direction);
        display=safe->handle();
        if(result==CreditPuzzle::Result::Turning){turns+=direction==Push?'P':'T';return;}
        turns="-";
        if(result==CreditPuzzle::Result::Reset)return;
        say(result==CreditPuzzle::Result::Note?Cue::surprise:Cue::anotherSurprise,true);
        menu=Menu::OpenSafe;
    }
    void bell(){
        if(!away){say(Cue::leaveBell,true);menu=Menu::Done;return;}
        quiet();bellDelay=beforeBellEntry+afterBellEntry;menu=Menu::ComeBack;
    }
    void answerBell(){
        pages.clear();
        owner.path.clear();owner.walkFrame=-1;owner.pos={289,135};owner.facing=Left;
        open=away=errand=false;
        motion=Motion::Waiting;
        begin();
    }
    void bellStep(){
        if(bellDelay){
            --bellDelay;
            if(bellDelay==afterBellEntry){
                open=true;away=false;owner.pos={80,126};owner.facing=Right;owner.tick=0;
            }
            if(!bellDelay){say(rang?Cue::youAgain:Cue::neverFails);rang=true;}
        }else if(motion==Motion::Waiting){
            open=false;
            walkBehindCounter();
            motion=Motion::Walking;
        }else if(owner.path.empty()&&owner.facing==Left){
            if(errand){
                errand=false;
                say(Cue::masterSays);
            }else answerBell();
        }
    }
    static const WalkMap& keeperMap(){
        // Las zonas detrás del mostrador están cerradas para el jugador.
        static const WalkMap map=[](){
            WalkMap result=scene.map;
            for(int index:{2,3,7})result.areas.at(index).flags&=~128;
            return result;
        }();
        return map;
    }
    // Los dos regresos de LS 204 y LS 207 comparten el destino. El
    // trayecto desde fuera de la tienda vuelve a usar las zonas en 031F.
    void walkBehindCounter(){
        ownerWalk.reset(owner,scene);
        ownerWalk.trail.current=ownerWalk.trail.destination=nearest(keeperMap(),owner.pos).area;
        // LS 204, 0342 y LS 207, 00D5 ordenan el giro 244 tras la llegada.
        ownerWalk.go(owner,keeperMap(),{289,135},Left);
    }
    void demonstrate(){
        if(motion==Motion::Waiting){
            CreditPuzzle::Sequence code;
            for(int i=0;i<4;++i)code[i]=safe->demonstration(i).count;
            safe.emplace(code,hasCredit());turns="-";display=404;
            owner.walk(keeperMap(),{173,78});motion=Motion::Walking;return;
        }
        if(!owner.path.empty())return;
        if(pause){--pause;return;}
        if(motion==Motion::Walking){
            owner.facing=Back;group=remaining=0;motion=Motion::Turning;
        }
        if(motion==Motion::Turning){
            auto run=safe->demonstration(group);
            if(!remaining)remaining=run.count;
            display=404+(display-404+(run.turn==CreditPuzzle::Turn::Push?1:3))%4;
            pause=2;
            if(!--remaining){
                pause+=8;
                if(++group==4){motion=Motion::Showing;pause=18;}
            }
        }else if(motion==Motion::Showing){
            display=404;owner.walk(keeperMap(),{289,135});motion=Motion::Returning;
        }else{
            owner.facing=Left;motion=Motion::Waiting;
            if(menu==Menu::Fetch){say(Cue::letsSee);menu=Menu::Profession;}
            else{say(Cue::whatElse);menu=Menu::Ask;}
        }
    }
    bool sellingSpade=false;
    bool active()const{return menu!=Menu::Closed;}
    bool freezesScripts()const{
        // LS 204 y LS 211. El pago de la espada no abre una secuencia.
        if(menu==Menu::Collect||menu==Menu::Farewell)return true;
        if(menu==Menu::PayItem||menu==Menu::Offer)
            return sellingSpade&&!pages.empty()&&pages.current().voice==Voice::Other;
        if(menu==Menu::PayMint)
            return !pages.empty()&&pages.remainingPages()<=int(lines.at(Cue::mintSale).size());
        return false;
    }
    bool owes()const{return spade.due()||blade.due();}
    const Hotspot* hit(Point p)const{
        for(auto& obj:scene.objects)if((obj.id==404||(away&&obj.id==932))&&obj.contains(p))return &obj;
        for(auto& obj:scene.objects){
            if((away&&obj.id==408)||(!away&&obj.id==412))continue;
            if((obj.id==410&&spade.held)||(obj.id==402&&blade.held)||obj.id==932||obj.id==411)continue;
            if(!obj.name.empty()&&obj.contains(p))return &obj;
        }
        return nullptr;
    }
    void say(Cue key,bool player=false){
        quiet();
        for(auto& text:lines.at(key))pages.say(player?Voice::Player:Voice::Other,text);
    }
    // LS 204. La vuelta desde fuera de la tienda no utiliza la campanilla.
    enum class Collection { Enter, Reprimand, ToCounter, BehindCounter, Demand };
    Collection collection=Collection::Enter;
    int interceptions=0;
    bool interruptedTrip=false;
    void collect(Actor& hero,bool travelling){
        quiet();
        afterBell=false;
        menu=Menu::Collect;
        interruptedTrip=travelling;
        ownerWalk.reset(owner,scene);
        customerWalk.reset(hero,scene);
        if(travelling)errand=false;
        if(!away){
            customerWalk.go(hero,scene,approach408,Right);
            collection=Collection::BehindCounter;
            return;
        }
        away=false;
        owner.pos={335,175};owner.facing=Left;owner.tick=0;
        owner.path={{215,156}};
        collection=Collection::Enter;
    }
    void collectionStep(Actor& hero){
        using enum Collection;
        if(!owner.path.empty()||!pages.empty())return;
        switch(collection){
        case Enter:
            owner.facing=Left;
            if(interruptedTrip){
                constexpr Cue warnings[]={Cue::search,Cue::caughtAgain,Cue::keelhaul,
                    Cue::cheap,Cue::heart,Cue::funny,Cue::comeHere};
                interceptions=std::min(7,interceptions+1);
                say(warnings[interceptions-1]);
            }else{
                hero.facing=Right;
                say(Cue::aha);say(caughtLeaving?Cue::repeatThief:Cue::thief);
            }
            caughtLeaving=true;
            collection=Reprimand;
            break;
        case Reprimand:
            owner.path={{300,143}};
            customerWalk.go(hero,scene,approach408,Right);
            collection=ToCounter;
            break;
        case ToCounter:
            walkBehindCounter();
            collection=BehindCounter;
            break;
        case BehindCounter:
            // LS 204, 0345. Reclamación mientras Guybrush acaba de acercarse.
            say(interceptions>1?Cue::payNow:spade.due()&&blade.due()?Cue::payBoth:Cue::paySingle);
            collection=Demand;
            break;
        case Demand:
            if(customerWalk.moving(hero)||ownerWalk.moving(owner))return;
            hero.facing=Right;owner.facing=Left;
            menu=Menu::Ask;
            break;
        }
    }
    void begin(){
        using enum Cue;
        // LS 207 aún ocupa la primera ranura cuando inicia LS 211.
        // Al terminar esa conversación LS 212 queda después de SC 156.
        afterBell=menu==Menu::ComeBack;
        // LS 211 espera a que acabe LS 200. Las páginas que ya se ven
        // conservan su duración al pasar a la conversación.
        if(greeting){menu=Menu::Greeting;return;}
        if(greetingMessage)pages=std::move(remarks);
        say(ask);
        menu=Menu::Ask;
    }
    // OC 408 y LS 210. Una oferta al tendero nunca transfiere el objeto.
    void offerItem(int item){
        if(away||active()||item<0)return;
        using enum Cue;
        switch(item){
        case 410:case 402:{
            const auto& article=item==410?spade:blade;
            if(!article.held)return;
            if(!article.paid){begin();return;}
            say(item==410?returnShovel:returnSword);break;
        }
        case 409:say(refuse);break;
        case 497:say(purpose);break;
        case 411:say(fool,true);say(retort);break;
        default:say(cash);break;
        }
        menu=Menu::Done;
    }
    int cost()const{return sellingSpade?75:100;}
    std::vector<Cue> options(const Purse& purse)const{
        using enum Cue;
        std::vector<Cue> result;
        if(!pages.empty())return result;
        if(menu==Menu::Ask){
            if(blade.due())result.push_back(sword);
            if(spade.due())result.push_back(shovel);
            if(masterKnown||blade.paid)result.push_back(masterKnown?master:practice);
            if(referred&&!redeemed&&!hasCredit()&&safe)result.push_back(credit);
            if(mintUnlocked&&!mintBought)result.push_back(mintOffer);
            // LS 211, 02C6–0391. El orden visible de 126 y 127 precede a 125.
            if(needsRepellent&&!askedSpray)result.push_back(spray);
            if(hasRepellent&&!askedFile)result.push_back(file);
            result.push_back(browse);
        }else if(menu==Menu::Employment)result={yesJob,noJob};
        else if(menu==Menu::Files)result={yes,limes,nails,metal};
        else if(menu==Menu::Profession)result={pirate,waiter,acrobat,cleaner,unemployed};
        else if(menu==Menu::Item)result={keep,price,decline};
        else if(menu==Menu::Offer){
            if(purse.balance>=cost())result.push_back(sellingSpade?shovelBuy:swordBuy);
            result.push_back(sellingSpade?shovelBroke:swordBroke);
            result.push_back(sellingSpade?shovelDecline:swordDecline);
        }
        return result;
    }
    void select(int n,Purse& purse){
        using enum Cue;
        auto items=options(purse);
        if(n<0||n>=int(items.size()))return;
        auto chosen=items[n];
        say(chosen,true);
        if(chosen==file){
            askedFile=true;say(nailFile);menu=Menu::Files;return;
        }
        if(chosen==spray||menu==Menu::Files){
            if(chosen==spray)askedSpray=true;
            say(chosen==spray?laugh:ah);say(whatElse);menu=Menu::Ask;return;
        }
        if(chosen==credit){
            say(askedJob?job:really);askedJob=true;menu=Menu::Employment;return;
        }
        if(chosen==yesJob){say(agreed);menu=Menu::Fetch;return;}
        if(chosen==noJob){say(noCredit);menu=Menu::Ask;return;}
        if(menu==Menu::Profession){
            if(chosen==pirate)say(smelly);
            if(chosen==waiter){say(queen);say(spitting);}
            if(chosen==acrobat){say(brothers);say(realJob);}
            if(chosen==cleaner)say(cleanBoat);
            if(chosen==unemployed){say(honest);say(noCredit);}
            menu=Menu::ReturnNote;return;
        }
        if(chosen==master||chosen==practice){
            if(chosen==practice)say(goodFight);
            else say(swordMaster);
            say(onlyMe);say(walkThere);say(beBack);say(dontTouch);
            menu=Menu::Leave;return;
        }
        if(chosen==mintOffer){
            say(mintYes);
            if(purse.balance>0){
                say(mintSale);
                menu=Menu::PayMint;
            }else{say(mintPoor);say(whatElse);menu=Menu::Ask;}
            return;
        }
        if(chosen==browse){menu=Menu::Browse;return;}
        if(chosen==sword||chosen==shovel){
            sellingSpade=chosen==shovel;
            say(whatAbout);menu=Menu::Item;return;
        }
        auto& article=sellingSpade?spade:blade;
        if(!article.due()){menu=Menu::Done;return;}
        if(chosen==price||(chosen==keep&&purse.balance<cost())){
            say(sellingSpade?(article.quoted?shovelAgain:shovelPrice):(article.quoted?swordAgain:swordPrice));
            article.quoted=true;menu=Menu::Offer;
        }else if(chosen==keep||chosen==swordBuy||chosen==shovelBuy){
            say(sellingSpade?shovelDeal:swordDeal);
            if(!sellingSpade)say(swordPraise);
            menu=Menu::PayItem;
        }else{
            say(sellingSpade?putBack:expected);
            restock=Restock::Prompt;
            menu=Menu::Restock;
        }
    }
    // LS 211, 0681 y 09F7. La pieza reaparece al alargar el brazo. El
    // cambio de propietario se hace al acabar el regreso hasta el tendero.
    enum class Restock { Prompt, Outward, Reach, Counter };
    Restock restock=Restock::Prompt;
    int reachSteps=0;
    bool onShelf(bool shovel)const{
        return menu==Menu::Restock&&sellingSpade==shovel&&
               (restock==Restock::Reach||restock==Restock::Counter);
    }
    void finishRestock(Actor& hero){
        hero.pos=approach408;
        hero.facing=Right;
        hero.tick=hero.pose=0;
        customerWalk.reset(hero,scene);
        (sellingSpade?spade:blade).held=false;
        pages.clear();
        say(sellingSpade?Cue::afford:Cue::waste);
        menu=Menu::Ask;
    }
    void restockStep(Actor& hero){
        if(!pages.empty())return;
        if(restock==Restock::Prompt){
            customerWalk.reset(hero,scene);
            customerWalk.go(hero,scene,sellingSpade?Point{155,77}:approach402);
            restock=Restock::Outward;
            return;
        }
        if(restock==Restock::Reach){
            ++reachSteps;
            hero.tick=5*(reachSteps/isla::ScriptClock::cycles(1));
            if(reachSteps==isla::ScriptClock::cycles(sellingSpade?2:3))
                hero.pose=hero.tick=0;
            if(reachSteps==isla::ScriptClock::cycles(3)){
                customerWalk.go(hero,scene,approach408,sellingSpade?-1:Right);
                restock=Restock::Counter;
            }
            return;
        }
        customerWalk.step(hero,scene);
        if(customerWalk.moving(hero))return;
        if(restock==Restock::Counter){finishRestock(hero);return;}
        hero.pose=10;hero.tick=reachSteps=0;
        restock=Restock::Reach;
    }
    // LS 211 descuenta el importe al acabar la respuesta del tendero.
    // 0656, 09B4 y 1BA9 regresan a 1D96 y vuelven a ofrecer el menú.
    void finishSale(Purse& purse,bool skip){
        if(menu==Menu::PayMint){
            mintBought=true;
            purse.change(0,1);
        }else{
            (sellingSpade?spade:blade).paid=true;
            purse.change(0,cost());
        }
        menu=Menu::Ask;
        if(!skip)say(Cue::whatElse);
    }
    // LS 211, 1DBA. El sorteo sigue a la frase de Guybrush.
    void farewell(int choice){
        using enum Cue;
        constexpr Cue replies[]={boutique,lick,whatever,okay,home};
        say(replies[choice]);
        menu=Menu::Farewell;
    }
    void step(Purse& purse){
        if(menu==Menu::Greeting){
            if(!greeting)begin();
            return;
        }
        if(menu==Menu::Collect&&(collection==Collection::Enter||collection==Collection::ToCounter))
            ownerWalk.approach.step(owner);
        else if(menu==Menu::Collect||menu==Menu::ComeBack)
            ownerWalk.step(owner,scene,keeperMap());
        else owner.step();
        pages.step();
        if(!pages.empty())return;
        if(menu==Menu::PayMint||menu==Menu::PayItem){finishSale(purse,false);return;}
        if(menu==Menu::Fetch||menu==Menu::ReturnNote){demonstrate();return;}
        if(menu==Menu::ComeBack){bellStep();return;}
        if(menu==Menu::Leave){
            if(motion==Motion::Waiting){
                owner.walk(keeperMap(),{80,126});
                motion=Motion::Walking;
            }else if(owner.path.empty()){
                away=errand=true;open=false;owner.facing=Left;
                motion=Motion::Waiting;menu=Menu::Closed;
            }
        }else if(menu==Menu::Done||menu==Menu::OpenSafe||menu==Menu::Farewell)menu=Menu::Closed;
    }
    void skip(Actor& hero,Purse& purse){
        if(menu==Menu::Restock){finishRestock(hero);return;}
        if(menu==Menu::Greeting){greeting=0;begin();return;}
        if(menu==Menu::ComeBack){if(!bellDelay)answerBell();return;}
        if(menu==Menu::Collect){pages.clear();return;}
        if(menu==Menu::Browse){pages.clear();menu=Menu::Closed;return;}
        if(menu==Menu::PayMint||menu==Menu::PayItem){pages.clear();finishSale(purse,true);return;}
        if(motion!=Motion::Waiting)return;
        if(pages.empty()&&(menu==Menu::Profession||menu==Menu::Files))return;
        if(pages.empty())menu=Menu::Closed;
        else{pages.clear();step(purse);}
    }
    void draw(Screen& screen)const{
        if(open)screen.tile(img401,{56,72},0);
        if(blade.held&&!onShelf(false))screen.tile(img402,{216,88},0);
        if(spade.held&&!onShelf(true))screen.tile(img410,{136,48},0);
        if(menu==Menu::OpenSafe||motion==Motion::Showing)screen.tile(img403,{160,40},0);
        else screen.tile(display==405?img405:display==406?img406:display==407?img407:img404,{176,56},0);
        if(away)return;
        screen.tile(img412,{248,104},0);
        screen.tile(img932,{264,112},0);
    }
    void drawKeeper(Screen& screen)const{
        const auto& area=keeperMap().areas.at(nearest(keeperMap(),owner.pos).area);
        owner.render(screen,0,scene.actorScale(area,owner.pos.y),area.depth,(!pages.empty()&&pages.current().voice==Voice::Other)||!remarks.empty());
    }
};
}
