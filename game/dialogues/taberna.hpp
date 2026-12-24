#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "engine/core/random.hpp"
#include "game/rooms/pueblo.hpp"
#include <sstream>

namespace lookout::tavern {
enum class Guest { None, Leaders, Dog, Mancomb, Estevan, Vendor };
enum class Menu { End, Ambition, Trials, Bark, Translate, Introduce, Authority, Name, Governor,
                  Rumors, Reason, Interview, Death, Ghost, Sales };
enum class Trial { Sword, Idol, Treasure };
enum class Progress { Unknown, Explained, Acquired, Accepted };
struct Memory {
    std::array<Progress,3> trials{};
    bool applicant=false,insulted=false,heardRecipe=false,heardChuck=false,dogStory=false;
    bool metMancomb=false,knowsLeaders=false,knowsGovernor=false,exchangedNames=false;
    bool defendedName=false,offended=false,knowsRejection=false,finishedMancomb=false;
    bool metEstevan=false,hasStory=false,introduced=false,askedTarget=false,askedDrink=false;
    bool heardDeath=false,askedFace=false,finishedEstevan=false;
    bool answered=false,complimented=false,heardPitch=false,calledAd=false;
    auto flags(){
        return std::array{&applicant,&insulted,&heardRecipe,&heardChuck,&dogStory,
            &metMancomb,&knowsLeaders,&knowsGovernor,&exchangedNames,&defendedName,&offended,&knowsRejection,&finishedMancomb,
            &metEstevan,&hasStory,&introduced,&askedTarget,&askedDrink,&heardDeath,&askedFace,&finishedEstevan,
            &answered,&complimented,&heardPitch,&calledAd};
    }
    void write(std::ostream& out)const{
        auto copy=*this;
        for(auto flag:copy.flags())out<<' '<<*flag;
        for(auto stage:trials)out<<' '<<int(stage);
    }
    bool read(std::istream& in){
        for(auto flag:flags())if(!(in>>*flag))return false;
        for(auto& stage:trials){
            int n;
            if(!(in>>n)||n<0||n>3)return false;
            stage=Progress(n);
        }
        return true;
    }
    bool allTrials()const{
        return std::all_of(trials.begin(),trials.end(),[](auto stage){return stage>=Progress::Acquired;});
    }
    void acquire(Trial trial){
        auto& current=trials.at(int(trial));
        if(current!=Progress::Accepted)current=Progress::Acquired;
    }
};
class Session {
    int heldFace=0,menuTick=0;
    bool directAnswer=false;
    bool mancombBlinked=false;
    static constexpr int silentFrame=-1,clearEstevanLayer=-2;
    static constexpr int cycle=3; // SC 1, seis unidades a 60 Hz por cesión.
    void holdFace(int image,int cycles=1,int cue=silentFrame){
        pages.say(Voice::Other,U"",image,cycles*cycle,cue);
    }
    void blink(int firstCue=silentFrame){
        if(guest==Guest::Mancomb){
            for(int image:{838,839,841})holdFace(image);
        }else if(guest==Guest::Estevan){
            holdFace(850,1,firstCue);
            for(int image:{851,850,852})holdFace(image);
        }
    }
    Point origin(bool player)const{
        switch(guest){
            case Guest::Mancomb:return {player?240:80,8};
            case Guest::Estevan:return {player?80:240,8};
            case Guest::Vendor:return player?Point{80,8}:Point{184,34};
            case Guest::Dog:return {dogPan?210:280,60};
            default:return {140,40};
        }
    }
    void speak(Voice voice,const std::u32string& line,int pose,int cue=0){
        const auto at=origin(voice==Voice::Player);
        pages.sayWrapped(voice,line,prologue::smallFont,Screen::fixedSpeechWidth(at.x),pose,0,cue);
    }
    void say(Line key,int pose=0){
        for(auto& text:script.at(key))speak(Voice::Other,text,pose);
    }
    void player(Line key){
        for(auto& text:script.at(key))speak(Voice::Player,text,heldFace);
    }
    void chant(Line key,int repeats=3){
        // 065E–0674 incluye una pausa de 60 unidades después del coro.
        int ticks=key==Line::three?10*cycle+ScriptClock::delay(60):4*cycle;
        for(int i=0;i<repeats;++i)pages.say(Voice::Other,script.at(key).front(),9,ticks);
    }
    void leaders(){
        using enum Line;
        auto& stages=memory.trials;
        if(!memory.applicant){
            if(std::find(stages.begin(),stages.end(),Progress::Acquired)==stages.end()){
                say(boy,7);menu=Menu::Ambition;return;
            }
            say(rumor,7);
        }else{
            int count=int(std::count(stages.begin(),stages.end(),Progress::Accepted));
            if(count==0)say(welcome,7);
            if(count==1)say(stages[0]==Progress::Accepted?swordsman:stages[1]==Progress::Accepted?thief:hunter,7);
            if(count==2){
                say(young,7);
                say(stages[0]!=Progress::Accepted?beatMaster:stages[1]!=Progress::Accepted?stealIdol:findTreasure,7);
            }
        }
        menu=Menu::Trials;
    }
    void council(Line choice){
        using enum Line;
        using enum Progress;
        menu=Menu::Trials;
        auto& stages=memory.trials;
        switch(choice){
        case fireman:case threat:say(dismissed,10);menu=Menu::End;break;
        case pirate:
            memory.heardChuck=true;memory.applicant=true;
            say(soWhat,6);say(bother,7);say(shortStaff,8);say(soAgain,6);say(noGrog,8);
            say(hmm,6);say(special,6);player(holdBreath);say(fine,6);say(pass,8);
            chant(three,1);player(which);say(tests,7);say(sword,6);say(theft,7);say(seeking,8);
            say(what,7);say(treasure,8);say(demonstrate,7);say(returnProof,7);say(drink,6);chant(chorus);
            break;
        case askSword:case repeatSword:
            if(!ownsSword)say(firstSword,6);
            say(findMaster,10);say(directions,6);
            if(stages[0]==Unknown){say(trainer,6);say(mocking,11);chant(laugh);}
            else say(practice,8);
            stages[0]=Explained;break;
        case askIdol:case repeatIdol:
            if(stages[1]==Unknown){say(favor,7);say(manyArms,6);say(mansion,11);}
            say(governorKeeps,7);say(avoid,6);say(hardest,8);say(breed,6);
            stages[1]=Explained;break;
        case askGold:case repeatGold:
            if(stages[2]==Unknown)say(legend,11);
            say(locate,6);
            if(stages[2]==Unknown){player(needMap);say(mapAnswer,6);}
            say(cross,7);chant(laugh);stages[2]=Explained;break;
        case showSword:case showIdol:case showGold:{
            int i=choice==showSword?0:choice==showIdol?1:2;
            if(stages[i]!=Acquired)break;
            say(i==0?acceptSword:i==1?acceptIdol:acceptGold,6);
            stages[i]=Accepted;memory.applicant=true;break;
        }
        case insult:memory.insulted=true;quiet=true;say(rude,6);break;
        case recipe:
            memory.heardRecipe=true;
            say(mixture,7);say(fuel,6);say(glycol,7);say(sweetener,8);say(acid,6);say(rum,7);
            say(acetone,8);say(dye,6);say(scumm,7);say(grease,8);say(battery,6);
            say(pepperoni,7);say(melts,6);chant(laugh);break;
        case leave:say(alone,10);say(comeBack,7);menu=Menu::End;break;
        default:break;
        }
    }
    void dog(Line choice){
        using enum Line;
        if(menu==Menu::Bark){
            if(choice==snarl){say(furious);menu=Menu::End;return;}
            say(choice==guau?replyGuau:choice==woof?replyWoof:replyRuff);
            say(dogIsland);memory.heardChuck=true;menu=Menu::Translate;
        }else{
            if(choice==wuf){
                say(dogMarley);say(dogSong);say(dogGhost);memory.dogStory=true;
            }else say(choice==worf?replyWorf:choice==aroof?replyRoof:replyYip);
            menu=Menu::End;
        }
    }
    bool allAsked()const{return memory.exchangedNames&&memory.knowsGovernor&&memory.knowsLeaders;}
    void regularMenu(){
        blink();
        if(allAsked()){
            memory.finishedMancomb=true;say(Line::thirsty);farewell();
        }else menu=Menu::Introduce;
    }
    void farewell(){
        say(Line::nice);blink();say(Line::enjoy);blink();menu=Menu::End;
        if(allAsked()&&!memory.finishedMancomb){memory.finishedMancomb=true;say(Line::cold);}
    }
    void regular(Line selected){
        using enum Line;
        if(menu==Menu::Name)holdFace(0);
        switch(selected){
        case myName:say(guybrush);holdFace(837);say(ha,837);menu=Menu::Name;break;
        case likeName:memory.defendedName=true;say(notYet);break;
        case offended:memory.offended=true;say(sorry);blink();say(strangerBye);blink();menu=Menu::End;break;
        case whoAreYou:case yourName:case stupid:
            memory.exchangedNames=true;say(selected==stupid?veryWell:mancomb);
            if(!memory.knowsLeaders){say(purpose);blink();menu=Menu::Reason;}else regularMenu();
            break;
        case none:say(excuse);blink();menu=Menu::End;break;
        case arePirate:case become:case adventure:case unsure:case speakLeaders:case talkLeaders:
            if(selected==arePirate)say(realPirate);
            if(selected==become)say(really);
            if(selected==adventure)say(adventureReply);
            if(selected==unsure)say(money);
            memory.knowsLeaders=true;blink();say(shouldTalk);blink();say(pointOut);regularMenu();break;
        case inCharge:say(twoLeaders);blink();menu=Menu::Authority;break;
        case whereGovernor:case locateGovernor:
            memory.knowsGovernor=true;say(marley);blink();say(notBefore);menu=Menu::Governor;break;
        case welcomeEverywhere:say(Line::retort);say(careful);regularMenu();break;
        case visit:say(beware);farewell();break;
        case whyNot:memory.knowsRejection=true;say(lastTime);blink();menu=Menu::Rumors;break;
        case why:case pirateName:
            if(selected==pirateName){memory.heardChuck=true;say(wasChuck);blink();}
            say(history);blink();say(askEstevan);holdFace(837);say(serious,837);holdFace(0);regularMenu();break;
        default:farewell();break;
        }
    }
    void interview(){
        blink();
        if(memory.hasStory&&memory.introduced&&memory.askedTarget&&memory.askedDrink){
            memory.finishedEstevan=true;say(Line::upset);menu=Menu::End;
        }else menu=Menu::Interview;
    }
    void sailor(Line choice){
        using enum Line;
        switch(choice){
        case introduce:memory.introduced=true;say(so);interview();break;
        case target:memory.askedTarget=true;say(bullseye);blink();say(accident);interview();break;
        case drinkWhere:memory.askedDrink=true;say(aDrink);blink();say(mug);say(everyone);interview();break;
        case face:memory.askedFace=true;say(putting);interview();break;
        case tellStory:case whoPirate:case unwelcome:case meansChuck:
            holdFace(849);
            say(memory.knowsRejection?chuck:memory.knowsGovernor?becauseChuck:chuckAgain,849);
            memory.heardChuck=memory.knowsGovernor=memory.knowsRejection=memory.heardDeath=true;
            say(once,849);blink(clearEstevanLayer);say(love);blink();say(did);blink();menu=Menu::Death;break;
        case afraid:case worse:case howDied:case whatChuck:
            if(choice==afraid||choice==worse){say(usedTo);blink();}
            say(impress);blink();say(rid);say(wrong,849);memory.hasStory=true;menu=Menu::Ghost;break;
        case next:case secret:case tale:
            if(choice==secret){
                say(onlyOne,heldFace);
                if(heldFace)holdFace(0);
                blink();
            }
            if(choice==tale)say(notHere,heldFace);
            say(sails,choice==secret?0:heldFace);holdFace(0,1,clearEstevanLayer);say(stuck);interview();break;
        default:say(well);menu=Menu::End;break;
        }
    }
    enum PitchCue { Opening=1, Magic, Features, Extra, Closing };
    struct Advertisement {
        int start=-1,blink=-1;
        static constexpr int interval=isla::ScriptClock::delay(30);
        bool dismissed=false;
        bool visible(int now)const{return start>=0&&now>=start&&((now-start)/interval)%2==0;}
        int eyes(int now)const{
            constexpr int frames[]={855,856,855,858};
            return blink>=0&&now>=blink&&now-blink<4*cycle?frames[(now-blink)/cycle]:0;
        }
    } ad;
    void pitch(Line key,PitchCue cue){
        for(const auto& text:script.at(key))speak(Voice::Other,text,853,cue);
    }
    void sales(Line choice){
        using enum Line;
        // SC 90, 0134–013E. La opción 123 se ofrece solo en el primer
        // menú después del anuncio, aunque se responda 120 o 121.
        memory.calledAd=choice==game;
        switch(choice){
        case yourself:memory.answered=true;say(yes);break;
        case hat:memory.complimented=true;say(yes);break;
        case game:
            memory.heardPitch=true;
            pitch(latest,Opening);pitch(adventureGame,Magic);
            pitch(screens,Features);pitch(more,Features);pitch(getIt,Closing);
            break;
        case advert:say(sorryAd);break;
        default:say(yesAgain);menu=Menu::End;break;
        }
    }
    void afterPage(){
        if((guest==Guest::Estevan||guest==Guest::Mancomb)&&!pages.empty()){
            // SC 89, 0879 y 0E33. LS 202 se ejecuta tras el mensaje, antes
            // del nuevo dibujo. LS 201 termina en su primera instrucción.
            if(pages.current().cue==clearEstevanLayer)estevanLayer=false;
            int image=pages.current().pose;
            if(guest==Guest::Mancomb&&image==841)mancombBlinked=true;
            heldFace=image==837||image==849?image:0;
        }
        if(guest==Guest::Vendor){
            if(pages.empty()){
                ad.start=-1;
                ad.blink=tick;
            }else if(pages.current().cue==Magic&&ad.start<0){
                // SC 90, 02C4. LS 202 empieza después del retardo y cede dos veces.
                ad.start=tick+Advertisement::interval+2*cycle;
            }
        }
        if(pages.empty()){quiet=false;if(menu==Menu::End)close();}
    }
public:
    Memory memory;
    // F8 permite ensayar LS 201 sin activarlo durante SC 90.
    bool vendorMode4=false;
    // 897 parte apagado. Solo el inspector de F8 permite encenderlo.
    bool estevanLayer=false;
    int vendorLoopStart=-1;
    int vendorFrame()const{
        if(guest!=Guest::Vendor||vendorLoopStart<0)return 0;
        return ((tick-vendorLoopStart)/(2*cycle))%2?854:857;
    }
    void toggleVendorLoop(){vendorLoopStart=vendorLoopStart<0?tick:-1;}
    Guest guest=Guest::None;
    Menu menu=Menu::End;
    Dialogue pages;
    bool quiet=false,ownsSword=false;
    // OC 350 y las visitas posteriores de LS 222 no desplazan la cámara.
    bool dogPan=false;
    int tick=0;
    bool active()const{return guest!=Guest::None;}
    bool portrait()const{return guest==Guest::Mancomb||guest==Guest::Estevan||guest==Guest::Vendor;}
    void begin(Guest who,Town& town){
        using enum Line;
        directAnswer=false;
        dogPan=who==Guest::Dog&&!memory.dogStory;
        mancombBlinked=false;
        ad={};vendorLoopStart=-1;estevanLayer=false;heldFace=menuTick=0;guest=who;menu=Menu::End;tick=0;quiet=false;pages.clear();
        switch(who){
        case Guest::Leaders:leaders();break;
        case Guest::Dog:
            if(memory.dogStory){constexpr Line barkList[]={roof,bark,sniff,arf,howl,growl};say(barkList[town.random(6)]);}
            else{holdFace(0,10);say(dogHello);menu=Menu::Bark;}
            break;
        case Guest::Mancomb:
            holdFace(0,3);say(memory.metMancomb?glad:stranger);memory.metMancomb=true;regularMenu();break;
        case Guest::Estevan:
            holdFace(0,3);say(memory.metEstevan?wantNow:staring);memory.metEstevan=true;interview();break;
        case Guest::Vendor:holdFace(0,3);say(yes);menu=Menu::Sales;break;
        default:break;
        }
    }
    void offer(Guest who,int item){
        using enum Line;
        // OC 332, 0048–00A6 y OC 350, 0030–0069. El perro conserva el
        // hueso. Los jefes solo llaman a LS 220 con pruebas reconocidas.
        close();
        guest=who;tick=0;dogPan=false;
        if(who==Guest::Dog){
            say(snarl);
            // OC 350, 0045. Guybrush permanece en la mitad izquierda,
            // junto al perro. No se ha ejecutado el encuadre de LS 222.
            directAnswer=true;
            for(const auto& text:script.at(dogBone))
                pages.sayWrapped(Voice::Player,text,prologue::smallFont,Screen::fixedSpeechWidth(240));
            return;
        }
        int trial=item==721?0:item==586?1:item==729?2:-1;
        if(trial<0||memory.trials[trial]<Progress::Acquired){
            // OC 332, 0084. Responde el actor 3 con pose 7, sin el cambio de LS 220.
            directAnswer=true;
            for(const auto& text:script.at(wrongProof))
                pages.sayWrapped(Voice::Other,text,prologue::smallFont,Screen::fixedSpeechWidth(120),7);
            return;
        }
        if(!memory.applicant){memory.applicant=true;say(alreadyKnows,7);}
        menu=Menu::Trials;
        if(memory.trials[trial]==Progress::Accepted)say(shown,6);
        else council(trial==0?showSword:trial==1?showIdol:showGold);
    }
    std::vector<Line> options()const;
    void select(int index){
        auto items=options();
        if(index<0||index>=int(items.size()))return;
        menuTick=0;
        auto key=items[index];player(key);
        switch(guest){
        case Guest::Leaders:council(key);break;
        case Guest::Dog:dog(key);break;
        case Guest::Mancomb:regular(key);break;
        case Guest::Estevan:sailor(key);break;
        case Guest::Vendor:sales(key);break;
        default:break;
        }
    }
    bool holding()const{return !pages.empty()&&(ad.dismissed||pages.current().cue==silentFrame||pages.current().cue==clearEstevanLayer);}
    void close(){directAnswer=false;vendorLoopStart=-1;estevanLayer=false;heldFace=0;guest=Guest::None;quiet=false;pages.clear();menu=Menu::End;ad={};}
    void advance(){
        if(holding())return;
        if(!portrait()){pages.advance();step();return;}
        // Un clic retira el mensaje. El guion sigue dormido hasta 02C8.
        if(guest==Guest::Vendor&&!pages.empty()&&pages.current().cue==Magic&&ad.start>tick+2*cycle){
            ad.dismissed=true;
            return;
        }
        pages.advance();afterPage();
    }
    void skip(){
        if(pages.empty()){close();return;}
        if(guest==Guest::Vendor){
            if(holding()&&!ad.dismissed)return;
            const int cue=pages.current().cue;
            if(cue==Opening||cue==Magic||cue==Features){
                // El override de SC 90 lleva a una segunda oferta en lugar de cerrar la charla.
                ad.dismissed=false;
                if(ad.start<0||ad.start>tick+2*cycle)ad.start=tick+2*cycle;
                pages.clear();
                pitch(Line::wait,Extra);pitch(Line::never,Extra);pitch(Line::getIt,Closing);
                return;
            }
            if(cue==Extra||cue==Closing){advance();return;}
            if(pages.current().voice==Voice::Player){advance();return;}
        }
        if(guest==Guest::Mancomb||guest==Guest::Estevan){
            // Esc omite la narración. Las entradas a los menús aún esperan a LS 200.
            const bool clearSmile=menu==Menu::Name&&memory.defendedName;
            if((menu!=Menu::Name&&menu!=Menu::Ghost)||clearSmile)heldFace=0;
            pages.clear();
            if(menu==Menu::Introduce||menu==Menu::Rumors||menu==Menu::Death
               ||menu==Menu::Interview||menu==Menu::Authority||menu==Menu::Reason)blink();
        }else pages.clear();
        afterPage();
    }
    void step(isla::ScriptRandom* random=nullptr){
        ++tick;
        // SC 88, 07E3. Al preguntar por el nombre solo cede. Los otros
        // nueve bucles de SC 88, 89 y 90 sortean una vez por ciclo.
        if(portrait()&&pages.empty()&&menu!=Menu::Name){
            if(!menuTick&&random)(*random)(2);
            menuTick=(menuTick+1)%cycle;
        }
        const int before=pages.remainingPages();
        if(ad.dismissed){
            if(tick+2*cycle<ad.start)return;
            ad.dismissed=false;
            pages.advance();
        }else pages.step();
        if(before!=pages.remainingPages()||(!before&&guest!=Guest::Vendor))afterPage();
    }
    void drawPortrait(Screen& screen)const;
    void drawSpeech(Screen& screen,Point hero)const;
};
}
