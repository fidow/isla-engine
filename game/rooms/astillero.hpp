#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/graphics/camera.hpp"
#include "game/rooms/vudu.hpp"
#include "game/rooms/tienda.hpp"
#include "game/puzzles/stan.hpp"
#include "game/objects/doblones.hpp"

namespace lookout::shipyard {
// LS 202 no se inicia en EN. Solo la prueba opcional de F8 lo activa.
struct DoorLights {
    int image=0,remaining=0;
    isla::ScriptRandom draw;
    bool active()const{return image!=0;}
    void start(bool open){
        image=(open?687:684)+draw(3);
        remaining=isla::ScriptClock::delay(isla::ScriptClock::normal*(1+draw(3)));
    }
    void step(bool open){
        // El guion vuelve a leer 682 cuando vence la espera de la imagen anterior.
        if(active()&&--remaining==0)start(open);
    }
    void stop(){image=remaining=0;}
};

// Sala 59, EN, LS 201 y SC 56. Los objetos que admite Stan se comprueban en cada oferta.
struct Yard:BranchDialogue {
    Yard():BranchDialogue(lines){}
    Actor stan{seller,{325,118},Left,{}};
    Bargain trade;
    bool met=false,card=false,compass=false,unlimited=false;
    // Var[277] se reinicia al quemarlas. El directorio de 80 puestos
    // solo elimina la primera referencia a 683. Las demás conservan
    // su posición y vuelven a verse cuando el dueño vuelve a ser 1.
    static constexpr int maxRemnants=80-5;
    int copies=0,cardFire=0,remnants=0;
    int cards()const{return card?std::max(1,copies):0;}
    int cardSlots()const{return remnants+cards();}
    void fireStep(Actor& hero){
        if(cardFire<0){
            hero.pose=10;hero.tick=0;
            cardFire=isla::ScriptClock::cycles(2);
        }else if(!--cardFire){
            remnants=std::clamp(cardSlots()-1,0,maxRemnants);
            card=false;copies=0;hero.pose=0;hero.tick=0;
        }else ++hero.tick;
    }
    int seen=0,chickenShown=0,noteShown=0,pitches=0;
    // SC 56, 15A9. Los índices de Local[2] siguen el número de objeto,
    // no el orden del menú. OC 497 borra esas mismas marcas al cobrar.
    static constexpr int cashFlag[]={678-672,674-672,675-672};
    int cashMask(const Purse& purse)const{
        int mask=0;
        for(int i=0;i<3;++i)if(purse.spentFlags[cashFlag[i]])mask|=1<<i;
        return mask&seen;
    }
    int revisits=0; // Var 244. A partir de la cuarta visita se repite la misma réplica.
    bool declinedCash=false; // Bit 36. No se activa al reconocer que no hay dinero.
    isla::ScriptRandom budgetDraw;
    int boat=0,coins=0;
    bool chicken=false;
    enum class Phase { Idle, Greeting, Invitation, Preview, Tour, Follow, Inspect, Budget,
                       Negotiate, Extras, Offers, Discount, LastChance, BackToBoat, Departure,
                       Sale, Returning, Resume };
    enum class SaleBeat { Deal, Ask, HandOver, Receipt, Goodbye, AtDoor, Exit, End };
    SaleBeat sale=SaleBeat::Deal;
    Phase phase=Phase::Idle;
    bool busy()const{return phase!=Phase::Idle;}
    bool bought()const{return trade.purchased();}
    void write(std::ostream& out,const Purse& purse)const{
        out<<' '<<met<<' '<<card<<' '<<compass<<' '<<unlimited<<' '<<seen
           <<' '<<cashMask(purse)<<' '<<chickenShown<<' '<<noteShown<<' '<<pitches;
        if(revisits||declinedCash||budgetDraw!=isla::ScriptRandom{}||cards()>1)
            out<<':'<<revisits<<':'<<declinedCash<<':'<<budgetDraw.first<<':'<<budgetDraw.second;
        if(cards()>1)out<<':'<<cards();
        if(remnants)out<<'/'<<remnants;
        trade.write(out);
    }
    bool read(std::istream& in,Purse& purse){
        int cashShown;
        if(!(in>>met>>card>>compass>>unlimited>>seen>>cashShown>>chickenShown>>noteShown>>pitches)
           ||seen<0||seen>15||pitches<0||pitches>11)return false;
        revisits=0;declinedCash=false;budgetDraw={};copies=int(card);cardFire=0;
        if(in.peek()==':'){
            in.get();
            std::int64_t first,second;
            if(!(in>>revisits)||in.get()!=':'||!(in>>declinedCash)||revisits<0||revisits>4
               ||in.get()!=':'||!(in>>first)||in.get()!=':'||!(in>>second)
               ||first<1||first>UINT32_MAX||second<1||second>UINT32_MAX)return false;
            budgetDraw={std::uint32_t(first),std::uint32_t(second)};
            if(in.peek()==':'){
                in.get();
                if(!card||!(in>>copies)||copies<2||copies>5)return false;
            }
            if(!(seen&7)&&(copies<=1||revisits||declinedCash||budgetDraw!=isla::ScriptRandom{}))return false;
        }
        remnants=0;
        if(in.peek()=='/'){
            in.get();
            if(!compass||!(in>>remnants)||remnants<1||remnants>maxRemnants)return false;
        }
        if(!trade.read(in))return false;
        if((cashShown|chickenShown|noteShown)&~(seen&7))return false;
        if(!met&&(seen||card||compass||unlimited||pitches))return false;
        if((card&&!compass)||(bought()&&!compass)|| (pitches&&!(seen&4)) || (bought()&&!pitches))return false;
        // Las partidas anteriores guardaban las tres respuestas solo en el astillero.
        // El rechazo general (bit 36) permanece aunque aumente el saldo.
        for(int i=0;i<3;++i)if(cashShown&(1<<i))purse.spentFlags[cashFlag[i]]=true;
        return true;
    }
    static std::u32string amount(std::u32string text,int number){
        auto digits=std::to_string(number);
        for(auto tag:{std::u32string(U"{numero_194}"),std::u32string(U"{numero_202}")}){
            auto at=text.find(tag);
            if(at!=text.npos)text.replace(at,tag.size(),std::u32string(digits.begin(),digits.end()));
        }
        return text;
    }
    std::vector<std::u32string> options()const{
        auto result=BranchDialogue::options();
        for(auto& text:result)text=amount(text,coins);
        return result;
    }
    // SC 56. El movimiento de ambos actores usa la escala del área actual.
    // walkActorToObject ajusta el acceso al suelo antes de ordenar la marcha.
    static Point objectFeet(Point access){return isla::walkTarget(scene.map,access).point;}
    static constexpr Point boats[]={{550,105},{370,65},{430,45}};
    static constexpr Point moorings[]={approach678,approach674,approach675};
    static constexpr int tourCamera=456-160;
    isla::RoomWalk heroRoute,stanRoute;
    isla::FollowCamera following;
    int lead=0;
    void enter(Actor& hero,bool eligible,Purse& purse,bool hasChicken){
        if(!eligible||bought())return;
        if(!met)purse.spentFlags.fill(false); // SC 56, 0192–01FC
        coins=purse.balance;chicken=hasChicken;
        following={};lead=0;
        stan.pos={325,118};stan.facing=Front;
        stanRoute.reset(stan,scene);stanRoute.go(stan,scene,{98,122},Left);
        heroRoute.reset(hero,scene);heroRoute.go(hero,scene,{61,122},Right);
        phase=Phase::Greeting;
        say("hey");
    }
    void tour(){
        phase=Phase::Tour;
        menu={seen&1?"bestAgain":"best",seen&2?"vikingAgain":"affordable",
              seen&4?"cheapAgain":"cheap",seen&8?"blueAgain":"blue","leave"};
    }
    void finance(const store::Shop& shop,const Purse& purse){
        phase=Phase::Budget;
        int flag=1<<boat;
        if(!unlimited)menu.push_back("noLimit");
        if(!shop.referred)menu.push_back("credit");
        if(!purse.spentFlags[cashFlag[boat]])menu.push_back(coins?"cash":"noCash");
        if(chicken&&!(chickenShown&flag))menu.push_back("chicken");
        if(shop.hasCredit()&&!(noteShown&flag))menu.push_back("creditNote");
        menu.push_back("reconsider");
    }
    void inspect(int index,bool resume=false){
        boat=index;
        phase=resume?Phase::Returning:Phase::Follow;
        Point target=objectFeet(moorings[index]);
        if(!resume&&stan.pos!=moorings[index]&&
           std::max(std::abs(stan.pos.x-target.x),std::abs(stan.pos.y-target.y))>1)
            say("follow");
    }
    // El primer paseo termina en el centro 456. Los tres barcos mantienen
    // ese plano. Al volver con una oferta pendiente, Guybrush va directamente
    // al Sea Monkey y la cámara lo sigue en franjas de ocho píxeles.
    void walkPair(Actor& hero){
        const bool preview=phase==Phase::Invitation;
        const bool resume=phase==Phase::Returning;
        phase=preview?Phase::Preview:resume?Phase::Resume:Phase::Inspect;
        const int pauses[]={8,10,10};
        lead=preview?isla::ScriptClock::cycles(6):
             resume?isla::ScriptClock::delay(30):isla::ScriptClock::cycles(pauses[boat]);
        stanRoute.reset(stan,scene);
        stanRoute.go(stan,scene,preview?Point{425,104}:objectFeet(moorings[boat]),
                     preview||!boat?Left:Front);
        heroRoute.reset(hero,scene);
    }
    void finishTour(Actor& hero){
        if(phase==Phase::Preview){
            hero.facing=Right;stan.facing=Left;
            say(seen&2?"next":"tell");tour();
        }else{
            hero.facing=Back;stan.facing=Front;
            say("business");pitch();
        }
    }
    void skip(Actor& hero,Screen& screen){
        pages.clear();
        if(phase==Phase::Sale){
            // SC 56, 3E6C. No se recoloca al comprador al usar Escape.
            heroRoute.reset(hero,scene);stanRoute.reset(stan,scene);
            hero.pose=0;sale=SaleBeat::End;
            return;
        }
        // Los dos bloques con beginOverride colocan a los actores en el
        // destino y fijan la cámara, incluso al reanudar la negociación.
        if(phase!=Phase::Invitation&&phase!=Phase::Returning)return;
        bool preview=phase==Phase::Invitation;
        phase=preview?Phase::Preview:Phase::Resume;
        hero.pos=preview?Point{370,104}:isla::walkTarget(scene.map,boats[2]).point;
        stan.pos=preview?Point{425,104}:objectFeet(objectFeet(moorings[2]));
        heroRoute.reset(hero,scene);stanRoute.reset(stan,scene);
        screen.camera=tourCamera;
        lead=0;
        finishTour(hero);
    }
    void present(const store::Shop& shop,const Purse& purse){
        if(seen&(1<<boat)){
            if(boat==0)tell({"rebuild","rebuildEnd"});
            else say(boat==1?"stuck":"story");
        }
        else if(boat==0)tell({"this","ballroomShip","ballroom","priceLead"});
        else if(boat==1)tell({"dominant","northern","fromThere","viking"});
        else{
            tell({"seaMonkey","survivor","vanished","chimps"});
            say("monkeys",true);tell({"silence","favourite","untilBuyer"});
        }
        seen|=1<<boat;
        static constexpr const char* questions[]={"budget","doubloons","spending","priceRange"};
        say(questions[budgetDraw(4)]);finance(shop,purse);
    }
    void pitch(bool advance=true){
        static constexpr const char* sales[]={"wantIt","shipment","closeSale","noticed",
            "trust","confused","testRide","withYou","realize","fund","shortTerm"};
        if(advance){
            pitches=std::min(11,pitches+1);say(sales[pitches-1]);
            if(pitches==5)say("face");
        }
        phase=Phase::Negotiate;
        menu={"options","makeOffer","asking","forget"};
    }
    void extra(){
        static constexpr const char* equipment[]={"lights","anchor","rudder","covers","tachometer","elevator","hull"};
        say(equipment[int(trade.current())]);
        phase=Phase::Extras;menu={"soundsGood","remove","doneOptions"};
    }
    void leave(Actor& hero){
        phase=Phase::Departure;
        tell({"think","goodbye"});
        if(card){
            say("card");
            if(cards()<5)say("thanks",true);
            else{say("tooMany",true);say("suitYourself");say("remember",true);}
        }else{
            say("forgot");
            if(!compass){
                say("souvenir");say("compass",true);say("magnetic");
                say("portrait",true);say("correct");
            }
            say("here");say("okay",true);tell({"selling","agree","returnPrediction"});
        }
        hero.walk(scene.map,{94,121});stan.walk(scene.map,{57,122});
    }
    void choose(int n,Actor& hero,store::Shop& shop,Purse& purse){
        if(speaking()||n<0||n>=int(menu.size()))return;
        auto key=menu[n];menu.clear();
        for(auto& text:lines.at(key))pages.say(Voice::Player,amount(text,coins));
        if(phase==Phase::Tour){
            if(n==4){leave(hero);return;}
            if(n==3){say(seen&8?"notForSale":"understand");seen|=8;say("whatElse");tour();return;}
            if(seen&(1<<n)){
                static constexpr const char* again[]={"knew","sure","ofCourse","whyNot"};
                revisits=std::min(4,revisits+1);say(again[revisits-1]);
            }else{
                say(n==0?"quality":n==1?"affordableReply":"fear");say("perfect");
            }
            inspect(n);return;
        }
        if(phase==Phase::Budget){
            int flag=1<<boat;
            if(key=="reconsider"){say("understandPrice");say("next");tour();return;}
            if(key=="creditNote"){
                if(boat!=2){noteShown|=flag;tell({"loveIt","otherShip"});tour();return;}
                tell({"goodCredit","divorce","bankruptcy","gambling","honest","business"});
                pitch();return;
            }
            if(key=="credit"){shop.referred=true;tell({"sorry","noLoans","philosophy","storeCredit","thenTalk","otherMeans"});}
            else if(key=="noLimit"){unlimited=true;say("howMuch");}
            else if(key=="chicken"){chickenShown|=flag;say("pulley");say("finance");}
            else{
                purse.spentFlags[cashFlag[boat]]=true;
                if(!coins)tell({"noMoney","finance"});
                else{
                    say(boat==0?"misunderstanding":boat==1?"relieved":"lookHere");
                    if(declinedCash)say("tooLittle");
                    else{declinedCash=true;tell({"notEnough","finance"});}
                }
            }
            finance(shop,purse);return;
        }
        if(phase==Phase::Negotiate){
            if(key=="options"){say("extras");extra();}
            else if(key=="asking"){
                for(auto& text:lines.at("price"))pages.say(Voice::Other,amount(text,trade.quote()));
                pitch(false);
            }else if(key=="makeOffer"){
                phase=Phase::Offers;tell({"great","howMuchOffer"});
                int last=trade.lastOffer();
                menu={last==2000?"repeatTwo":"two",last==3000?"repeatThree":"three",
                      last==4000?"repeatFour":"four",last==5000?"repeatFive":"five","thinkAgain"};
            }else if(trade.walkAway()){
                // 3884. Al desistir, Guybrush ya baja hasta el barco vikingo.
                heroRoute.reset(hero,scene);heroRoute.go(hero,scene,objectFeet(approach674),Back);
                tell({"wait","bitter","agreement"});phase=Phase::Discount;
            }else{say("fine");leave(hero);}
            return;
        }
        if(phase==Phase::LastChance){
            if(n){leave(hero);return;}
            heroRoute.reset(hero,scene);heroRoute.go(hero,scene,boats[2],Back);
            say("agreed");phase=Phase::BackToBoat;return;
        }
        if(phase==Phase::Extras){
            if(n==2){say("whereWereWe");pitch(false);return;}
            static constexpr const char* objections[]={"blame","safety","floats","cargo","wife","excessive","warning"};
            if(n==1)say(objections[int(trade.current())]);
            else{say("investment");say(trade.has(trade.current())?"included":"changedMind");}
            trade.chooseExtra(n==0);say("more");extra();return;
        }
        if(phase!=Phase::Offers)return;
        if(n==4){say("sureOffer");pitch();return;}
        using enum Bargain::Reply;
        auto result=trade.offer(2000+1000*n);
        if(result!=Sold){
            say(result==First?"restart":result==Repeated?"insufficient":result==Raised?"better":"working");
            if(result==Raised||result==Lowered)say("improve");
            pitch();return;
        }
        static constexpr const char* reactions[]={"rejectTwo","rejectThree","rejectFour","rejectFive"};
        say(reactions[n]);tell({"sold","presents","takeIt"});
        phase=Phase::Sale;sale=SaleBeat::Deal;
    }
    // SC 56, 3ADA–3ED2. Stan baja a cobrar, Guybrush sale a su encuentro
    // y Stan vuelve a despedirse desde el extremo de la pasarela.
    void finishSale(Actor& hero,store::Shop& shop){
        switch(sale){
        case SaleBeat::Deal:
            stanRoute.reset(stan,scene);stanRoute.go(stan,scene,objectFeet(approach674),Right);
            say("gladGone");sale=SaleBeat::Ask;break;
        case SaleBeat::Ask:
            say("handNote");sale=SaleBeat::HandOver;break;
        case SaleBeat::HandOver:
            heroRoute.reset(hero,scene);
            heroRoute.go(hero,scene,objectFeet({stan.pos.x+8,stan.pos.y}),Front);
            sale=SaleBeat::Receipt;break;
        case SaleBeat::Receipt:
            say("thanksNote");
            if(!compass){
                say("rememberMe");say("saleCompass",true);say("saleMagnetic");say("salePortrait",true);say("saleCorrect");
            }
            tell({"inform","meet","goodDeal","pleasure"});
            sale=SaleBeat::Goodbye;break;
        case SaleBeat::Goodbye:
            stanRoute.reset(stan,scene);stanRoute.go(stan,scene,{362,87},Back);
            sale=SaleBeat::AtDoor;break;
        case SaleBeat::AtDoor:
            tell({"sucker","seeYou"});sale=SaleBeat::Exit;break;
        case SaleBeat::Exit:
            // 3EBD vuelve a 2540. Stan cruza hasta la puerta antes de desaparecer.
            stanRoute.reset(stan,scene);stanRoute.go(stan,scene,{218,85});
            sale=SaleBeat::End;break;
        case SaleBeat::End:
            shop.redeemed=compass=true;phase=Phase::Idle;break;
        }
    }
    bool step(Actor& hero,Screen& screen,store::Shop& shop,const Purse& purse){
        wrapCurrent(screen,hero,stan);
        pages.step();
        if(phase==Phase::Departure){
            stan.step();hero.step();
            int goal=std::clamp(hero.pos.x-160,0,320);
            screen.camera+=std::clamp(goal-screen.camera,-8,8);
            if(!hero.path.empty()||!stan.path.empty()||screen.camera!=goal)return false;
        }else{
            if(stanRoute.moving(stan))stanRoute.step(stan,scene);
            if(lead>0){
                if(!--lead){
                    const bool preview=phase==Phase::Preview;
                    heroRoute.go(hero,scene,preview?Point{370,104}:boats[boat],
                                 preview||!boat?Right:Back);
                }
                return false;
            }
            if(heroRoute.moving(hero))heroRoute.step(hero,scene);
            if(phase==Phase::Preview)
                following.stepWithin(screen.camera,hero.pos.x,tourCamera,tourCamera);
            else if(phase==Phase::Resume)
                following.step(screen.camera,hero.pos.x,scene.background.width);
            if(heroRoute.moving(hero)||stanRoute.moving(stan)||
               (phase==Phase::Preview&&screen.camera!=tourCamera))return false;
        }
        if(speaking())return false;
        if(phase==Phase::Greeting){
            hero.facing=Right;stan.facing=Left;
            if(pitches){say("returned");inspect(2,true);}
            else{
                if(met)say("glad");
                else tell({"introduce","type","big","small","fast","slow","anything","getIt","offer","satisfied","happy"});
                tell({"look","range","tour"});phase=Phase::Invitation;
            }
            met=true;
        }else if(phase==Phase::Invitation||phase==Phase::Returning||phase==Phase::Follow)
            walkPair(hero);
        else if(phase==Phase::Preview||phase==Phase::Resume)finishTour(hero);
        else if(phase==Phase::Inspect){
            hero.facing=boat?Back:Right;stan.facing=boat?Front:Left;
            present(shop,purse);
        }
        else if(phase==Phase::Departure){
            copies=std::min(5,cards()+1);
            card=compass=true;phase=Phase::Idle;return true;
        }
        else if(phase==Phase::Discount){phase=Phase::LastChance;menu={"maybe","leaving"};}
        else if(phase==Phase::BackToBoat)pitch();
        else if(phase==Phase::Sale)finishSale(hero,shop);
        return false;
    }
    // OC 680 y 681. Ambos accesos se extienden más allá de la zona transitable.
    static bool passage(int id){return id==680||id==681;}
    static const Hotspot* hit(Point world,bool hasCompass=false){
        // El cargador de la sala 59 ordena los OC antes de asociar sus imágenes.
        // En 4980 gana el primer OC seleccionable. Los barcos 678 y 675
        // quedan a lados opuestos del acceso superior en ese orden.
        for(int id:{678,681,712})
            for(const auto& obj:scene.objects)if(obj.id==id&&obj.contains(world))return &obj;
        for(const auto& obj:scene.objects)
            if(((obj.id<=682&&(!obj.name.empty()||passage(obj.id)))||
                (obj.id==800&&!hasCompass))&&obj.contains(world))return &obj;
        return nullptr;
    }
    int crossing=0,delay=0;
    bool waitCoins=false;
    static constexpr int turnCue=671;
    bool locked()const{return shaking()||waitCoins||crossing!=0||cardFire>0;}
    void enterPassage(int id){
        crossing=id;
        delay=isla::ScriptClock::cycles(6);
    }
    void cross(Actor& hero){
        if(!crossing||--delay)return;
        // LS 203 y 204 terminan al dar la orden de caminar.
        bool up=crossing==680;
        hero.pos=up?approach681:approach680;
        hero.path={up?Point{496,54}:Point{600,115}};
        hero.tick=hero.pose=0;
        hero.facing=Left;
        crossing=0;
    }
    DoorLights lights;
    // LS 205 escoge tres imágenes por pasada, según el centro de la cámara.
    std::array<int,6> flags{};
    isla::ScriptRandom flagDraw;
    static std::pair<int,int> range(int center){
        return {center<192?693:center<240?696:699,
                center<344?701:center<429?704:center<456?707:710};
    }
    int flagWait=0;
    void flutterStep(int camera){
        if(flagWait){--flagWait;return;}
        flutter(camera);
        flagWait=isla::ScriptClock::cycles(1)-1;
    }
    void flutter(int camera){
        auto [first,last]=range(camera+160);
        for(int i=0;i<3;++i){
            int id;
            do {
                id=first+flagDraw(last-first+1);
            }while(flags[(id-693)/3]==id);
            flags[(id-693)/3]=id;
        }
    }
    // LS 200. Esperar al encuadre antes de escribir los tres ruidos.
    int rattle=-1;
    bool shaking()const{return rattle>=0;}
    static bool machineReady(int camera,int x){
        // WaitForCamera (7374) compara las franjas de ocho píxeles.
        return camera/8==std::clamp(x-160,0,320)/8;
    }
    bool machineStep(int camera,int x){
        if(!shaking()||!machineReady(camera,x))return false;
        if(++rattle<=isla::ScriptClock::cycles(13))return false;
        rattle=-1;
        return true;
    }
    void noise(Screen& screen)const{
        if(rattle<1)return;
        constexpr Point at[]={{261,52},{239,65},{279,70}};
        int n=rattle<=isla::ScriptClock::cycles(3)?0:rattle<=isla::ScriptClock::cycles(6)?1:2;
        auto p=at[n];
        // LS 200 usa print(255) con Left(), sin el centrado de los actores.
        screen.paragraph(screen.voiceFont,lines.at("machineNoise")[n],{p.x-screen.camera,p.y},
                         320,screen.voiceHeight,n==1?12:4,false);
    }
    void draw(Screen& screen)const{
        auto tile=[&](int id){Town::tile(screen,scene,tiles,id);};
        if(!busy())tile(712);
        else tile(682);
        if(lights.active())tile(lights.image);
        for(int id:flags)if(id)tile(id);
    }
    void drawStan(Screen& screen)const{
        auto index=nearest(scene.map,stan.pos).area;
        auto& area=scene.map.areas[index];
        stan.renderMode4(screen,{{1,0},{11,0},{7,0}},0,scene.actorScale(area,stan.pos.y),area.depth,
                         speaking()&&pages.current().voice==Voice::Other);
    }
};
}
