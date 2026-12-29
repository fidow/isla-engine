#pragma once
#include "game/rooms/mansion.hpp"
#include "game/rooms/carcel.hpp"
#include "game/dialogues/espera.hpp"
#include "game/dialogues/taberna.hpp"
#include "engine/graphics/camera.hpp"
#include "engine/graphics/actor_order.hpp"

namespace lookout::governor {
struct Explanation {
    const char *choice,*charge,*answer,*echo;
};
inline constexpr Explanation excuses[]={
    {"gift","giftCharge","giftAnswer","giftEcho"},
    {"loan","loanCharge","loanAnswer","loanEcho"},
    {"museum","museumCharge","museumAnswer","museumEcho"},
    {"leaders","leadersCharge","leadersAnswer","leadersEcho"},
    {"walk","walkCharge","walkAnswer","walkEcho"}
};
inline constexpr const char* replies[][4]={
    {"um","wow","well","this"},
    {"em","eh","wowAgain","nuts"},
    {"blfft","grlpyt","hmlggd","rldft"}
};

struct Meeting {
    enum class Phase { Idle, Pursuit, Question, Defence, Portrait, Departure, Regret };
    enum class Speaker { Hero, Sheriff, Elaine };
    struct Line {Speaker who;const char* key;};
    using enum Phase;
    using enum Speaker;
    Phase phase=Idle;
    int excuse=-1,round=0,blink=0;
    // En la conversación completa LS 200 ocupa la ranura 1 y SC 116 la 3.
    // Los siete parpadeos acaban antes de la consulta del padre en ese ciclo.
    using Clock=isla::ScriptClock;
    static constexpr int blinkDuration=Clock::cycles(4)+Clock::delay(30);
    enum class AfterLine { None, Blink, Smile, Relax };
    AfterLine after=AfterLine::None;
    int pause=0;
    bool pendingSmile=false;
    bool eyesOpenTile=false;
    int eyeObject()const{
        int elapsed=blinkDuration-blink;
        if(elapsed<3)return eyesOpenTile?954:0;
        if(elapsed<6)return 955;
        if(elapsed<9)return 956;
        if(elapsed<12)return 955;
        return eyesOpenTile||blink?954:0;
    }
    void resetPortrait(){
        smile=eyesOpenTile=pendingSmile=false;
        blink=pause=0;
        after=AfterLine::None;
    }
    Actor sheriff{estate::foyer::sheriff,{533,59},Left,{}};
    Actor lady{elaine,{540,28},Left,{}};
    std::deque<Line> script;
    Dialogue pages;
    Speaker speaker=Hero;
    bool visibleLady=false,visibleSheriff=false,smile=false;
    bool knowsIdol=false,doorOpen=false;
    int cameraGoal=320,cameraTick=0,cueTick=0;
    int turnHero=-1,turnSheriff=-1;
    ReplyWait menu;
    isla::RoomWalk heroWalk,guardWalk,ladyWalk;
    static const Room& hall(){return estate::foyer::broken;}
    static void place(Actor& actor,isla::RoomWalk& walk,Point dest,Direction face){
        actor.pos=walkTarget(hall().map,dest).point;
        actor.facing=face;actor.tick=actor.pose=0;
        walk.reset(actor,hall());
    }
    void pan(int goal){cameraGoal=goal;cameraTick=0;}
    void moveActors(Actor& hero,Screen& screen){
        if(cameraTick>=0&&FollowCamera::pan(screen.camera,cameraGoal,cameraTick++))cameraTick=-1;
        heroWalk.step(hero,hall());
        if(visibleSheriff)guardWalk.step(sheriff,hall());
        if(visibleLady)ladyWalk.step(lady,hall());
        if(turnHero>=0&&hero.path.empty()){hero.facing=Direction(turnHero);turnHero=-1;}
        if(turnSheriff>0&&!--turnSheriff)sheriff.facing=Right;
        if(sheriff.pos==Point{200,131})visibleSheriff=false;
    }
    int explanation(int index)const{return index==3&&!knowsIdol?4:index;}
    bool active()const{return phase!=Idle;}
    // LS 212 mantiene activa la ranura de SC 156 durante el menú, la
    // respuesta de Guybrush y la risa de Fester. En 0508 ya ha entrado
    // Elaine y continúa la suspensión hasta el cambio a LF 23.
    bool freezesScripts()const{return phase==Pursuit||(phase==Defence&&visibleLady);}
    bool waiting()const{return active()&&!blink&&!pause&&after==AfterLine::None&&script.empty()&&pages.empty()&&(phase==Question||phase==Portrait);}
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> labels;
        if(!waiting())return labels;
        if(phase==Question){
            // LS 212, 03C0. La cuarta frase depende de la explicación de los jefes.
            for(int i=0;i<4;++i)labels.push_back(lines.at(excuses[explanation(i)].choice).front());
        }else if(round<3){
            for(auto key:replies[round])labels.push_back(lines.at(key).front());
        }
        return labels;
    }
    void say(Speaker who,const char* key){script.push_back({who,key});}
    void start(const tavern::Memory& memory){
        knowsIdol=memory.trials[int(tavern::Trial::Idol)]!=tavern::Progress::Unknown;
        phase=Pursuit;
        visibleSheriff=false;
        for(auto& text:jail::lines.at("escape"))pages.say(Voice::Player,text);
        script={{Sheriff,"caught"},{Hero,"uh"},{Sheriff,"idol"},{Hero,"explain"},
                {Sheriff,"meToo"},{Sheriff,"poison"},{Hero,"sleeping"},{Sheriff,"house"},
                {Hero,"ajar"},{Sheriff,"art"},{Hero,"wrong"},{Sheriff,"really"},{Sheriff,"listen"}};
    }
    void question(Actor& hero,Screen& screen){
        visibleSheriff=true;doorOpen=false;
        cueTick=0;turnHero=turnSheriff=-1;
        place(hero,heroWalk,{325,131},Right);
        place(sheriff,guardWalk,{375,131},Left);
        screen.camera=cameraGoal=200;cameraTick=-1;
        phase=Question;
    }
    void portrait(Actor& hero,Screen& screen){
        resetPortrait();
        cueTick=0;turnHero=turnSheriff=-1;
        doorOpen=true;
        phase=Portrait;
        visibleSheriff=false;visibleLady=true;
        lady.path.clear();lady.pos={300,131};lady.facing=Right;
        hero.pos={325,131};hero.path.clear();hero.facing=Left;
        screen.camera=0;
        pause=Clock::cycles(2); // SC 116, 0038 y 0039.
        round=0;
        say(Elaine,"governor");
        say(Elaine,excuses[excuse].echo);
    }
    void choose(int index){
        if(!waiting()||index<0||index>=4)return;
        menu={};
        if(phase==Question){
            excuse=explanation(index);
            auto branch=excuses[excuse];
            phase=Defence;
            script={{Hero,branch.choice},{Sheriff,"laugh"},{Elaine,"arrival"},{Sheriff,"charge"},
                    {Sheriff,branch.charge},{Elaine,branch.answer},{Sheriff,"what"},{Elaine,"heard"},
                    {Sheriff,"stammer"},{Elaine,"leave"},{Sheriff,"huff"},{Sheriff,"later"},{Elaine,"excuse"}};
        }else if(round<3&&index<4){
            say(Hero,replies[round][index]);
            if(round==0){say(Elaine,"relax");say(Elaine,"first");}
            if(round==1){say(Elaine,"lookout");say(Elaine,"pirate");say(Elaine,"face");say(Elaine,"sweet");}
            if(round==2){say(Elaine,"see");say(Elaine,"farewell");}
            ++round;
        }
    }
    void regret(Actor& hero,Screen& screen,bool skipped){
        phase=Regret;
        visibleLady=visibleSheriff=doorOpen=false;
        cueTick=0;
        place(hero,heroWalk,{365,131},Front);
        if(skipped)screen.camera=cameraGoal=FollowCamera::initial(hero.pos.x,hall().background.width);
        say(Hero,"regret");
    }
    void skip(Actor& hero,Screen& screen){
        script.clear();pages.clear();resetPortrait();cueTick=0;menu={};
        switch(phase){
        case Pursuit:question(hero,screen);break;
        case Defence:portrait(hero,screen);break;
        case Portrait:case Departure:regret(hero,screen,true);break;
        case Regret:phase=Idle;break;
        default:break;
        }
    }
    // LS 212. El contador avanza entre mensajes. Los movimientos ya iniciados
    // continúan cada ciclo aunque el texto siga visible.
    bool readyForLine(Actor& hero,std::string_view key,audio::Effects& effects){
        if((key=="explain"||key=="sleeping"||key=="ajar"||key=="wrong")&&heroWalk.moving(hero))return false;
        if(key=="meToo"&&guardWalk.moving(sheriff))return false;
        int t=cueTick++;
        if(key=="caught"){
            if(!t){
                place(hero,heroWalk,{460,120},Front);
                doorOpen=true;effects.play(sounds::effect0002);
            }
            if(t==Clock::cycles(2)){
                hero.facing=Back;
                visibleSheriff=true;
                place(sheriff,guardWalk,{533,59},Front);
            }
            if(t<Clock::cycles(4))return false;
            doorOpen=false;effects.play(sounds::effect0003);
        }else if(key=="uh"){
            hero.facing=Front;
            if(t<Clock::cycles(2))return false;
            guardWalk.go(sheriff,hall(),{510,82});
        }else if(key=="idol"){
            if(!t){heroWalk.go(hero,hall(),{400,125});turnHero=Right;}
            if(cameraTick>=0)return false;
        }else if(key=="explain"){
            guardWalk.go(sheriff,hall(),{487,106});
        }else if(key=="meToo"){
            sheriff.facing=Left;
            if(t<Clock::cycles(1))return false;
        }else if(key=="poison"){
            if(!t){heroWalk.go(hero,hall(),{375,131});turnHero=Right;}
            if(t==Clock::cycles(2)){
                guardWalk.go(sheriff,hall(),{425,125});
                pan(200);
            }
            if(t<Clock::cycles(2)||guardWalk.moving(sheriff)||cameraTick>=0)return false;
        }else if(key=="house"||key=="art"){
            if(!t)guardWalk.go(sheriff,hall(),{key=="house"?400:375,131});
            if(t==Clock::cycles(2)){heroWalk.go(hero,hall(),{key=="house"?350:325,131});turnHero=Right;}
            if(t<Clock::cycles(2)||guardWalk.moving(sheriff))return false;
        }else if(key=="arrival"){
            if(!t){
                visibleLady=doorOpen=true;
                place(lady,ladyWalk,{540,28},Front);
                pan(248);
            }
            if(cameraTick>=0)return false;
            turnSheriff=Clock::cycles(1);
        }else if(key=="charge"){
            ladyWalk.go(lady,hall(),{400,131});
        }else if(key=="later"){
            if(!t)guardWalk.go(sheriff,hall(),{hero.pos.x+19,131});
            if(guardWalk.moving(sheriff))return false;
        }else if(key=="excuse"){
            if(!t){
                guardWalk.go(sheriff,hall(),{200,131});
                ladyWalk.go(lady,hall(),{hero.pos.x-25,131});
            }
            constexpr int turn=Clock::delay(24),sound=Clock::delay(30);
            if(t==turn)hero.facing=Front;
            if(t<2*turn)return false;
            hero.facing=Left;
            if(ladyWalk.moving(lady)){--cueTick;return false;}
            if(t==2*turn)effects.play(sounds::effect0002);
            if(t==2*turn+sound)effects.play(sounds::effect0003);
            if(t<2*turn+2*sound)return false;
            lady.facing=Right;
        }else if(phase==Departure){
            // SC 116, 07F0–08A8. Elaine vuelve al piso superior y Guybrush
            // avanza entre sus tres intentos de hablar.
            constexpr int pause30=Clock::delay(30);
            if(key=="bgglw"){
                if(t==Clock::cycles(2))ladyWalk.go(lady,hall(),{300,136});
                if(t==Clock::cycles(4))ladyWalk.go(lady,hall(),{540,28});
                if(t==Clock::cycles(4)+pause30)hero.facing=Front;
                if(t==Clock::cycles(5)+pause30)hero.facing=Right;
                if(t<Clock::cycles(5)+2*pause30)return false;
                if(t==Clock::cycles(5)+2*pause30)heroWalk.go(hero,hall(),{335,131});
            }else if(key=="gosh"){
                if(t==pause30&&!doorOpen){doorOpen=true;effects.play(sounds::effect0002);}
                if(t==pause30+Clock::cycles(2)){
                    visibleLady=doorOpen=false;effects.play(sounds::effect0003);
                }
                if(t<pause30+Clock::cycles(2)+Clock::delay(60))return false;
                hero.pose=5;hero.tick=0;
            }else{
                if(t<pause30)return false;
                if(t==pause30)heroWalk.go(hero,hall(),{key=="mfrnkf"?350:365,131});
            }
            if(heroWalk.moving(hero))return false;
        }
        cueTick=0;
        return true;
    }
    void beginLine(Actor& hero,Screen& screen,Line line){
        speaker=line.who;
        std::string_view key=line.key;
        if(phase==Portrait){
            if(key=="governor"||key=="relax"||key=="lookout"||key=="pirate"||key=="see"
               ||key=="sweet"||key==excuses[excuse].echo)after=AfterLine::Blink;
            else if(key=="face")after=AfterLine::Smile;
            else if(speaker==Hero&&round==3)after=AfterLine::Relax;
        }
        for(const auto& text:lines.at(line.key)){
            auto voice=speaker==Hero?Voice::Player:Voice::Other;
            Point feet=phase==Portrait?Point{speaker==Hero?240:80,88}:
                speaker==Hero?hero.pos:speaker==Elaine?lady.pos:sheriff.pos;
            pages.sayWrapped(voice,text,screen.voiceFont,screen.actorSpeechWidth(feet));
        }
    }
    void step(Actor& hero,Screen& screen,audio::Effects& effects){
        if(phase!=Portrait)moveActors(hero,screen);
        pages.step();
        if(!pages.empty())return;
        if(phase==Portrait){
            // SC 116 espera al final de todas las páginas antes de animar.
            if(blink){
                if(--blink==blinkDuration-12)eyesOpenTile=true;
                if(blink)return;
            }
            if(pause){
                --pause;
                if(pause==3&&pendingSmile){smile=true;pendingSmile=false;}
                if(pause)return;
            }
            auto cue=after;
            after=AfterLine::None;
            if(cue==AfterLine::Blink){blink=blinkDuration;return;}
            if(cue==AfterLine::Smile){pendingSmile=true;pause=Clock::delay(60)+Clock::cycles(1);return;}
            if(cue==AfterLine::Relax){smile=false;pause=6;return;}
        }
        if(!script.empty()){
            if(phase!=Portrait&&!readyForLine(hero,script.front().key,effects))return;
            auto line=script.front();script.pop_front();
            beginLine(hero,screen,line);
            return;
        }
        if(phase==Pursuit)question(hero,screen);
        else if(phase==Defence){
            if(guardWalk.moving(sheriff)||cueTick++<Clock::cycles(2))return;
            portrait(hero,screen);
        }
        else if(phase==Portrait&&round==3){
            phase=Departure;
            screen.camera=cameraGoal=FollowCamera::initial(325,hall().background.width);
            cameraTick=-1;cueTick=0;
            place(hero,heroWalk,{325,131},Left);
            place(lady,ladyWalk,{300,131},Right);
            for(auto key:{"bgglw","mfrnkf","dmnkly","gosh"})say(Hero,key);
        }else if(phase==Departure){
            if(cueTick++>=Clock::delay(30))regret(hero,screen,false);
        }else if(phase==Regret)phase=Idle;
    }
    void draw(Screen& screen,const Actor& hero)const{
        bool speaking=!pages.empty();
        if(phase==Portrait){
            screen.camera=0;
            screen.palette=palette;
            screen.mask=foreground;
            screen.background(background,0);
            if(smile)screen.tile(img943,{56,40},0);
            if(int eye=eyeObject())screen.tile(eye==955?img955:eye==956?img956:img954,{72,56},0);
            if(speaking)screen.actorSpeech(pages.current().text,{speaker==Hero?240:80,88},speaker==Hero?15:13);
            return;
        }
        if(doorOpen)screen.tile(upperDoor,{536,8},0);
        auto drawActor=[&](const Actor& actor,const RoomWalk& walk,Speaker who){
            const auto& area=hall().map.areas.at(walk.area(actor,hall()));
            actor.render(screen,0,hall().actorScale(area,actor.pos.y),area.depth,speaking&&speaker==who);
        };
        isla::ActorOrder order;
        order.add(1,hero.pos.y);
        if(visibleSheriff)order.add(9,sheriff.pos.y);
        if(visibleLady)order.add(10,lady.pos.y);
        order.each([&](int actor){
            if(actor==9)drawActor(sheriff,guardWalk,Sheriff);
            else if(actor==10)drawActor(lady,ladyWalk,Elaine);
            else drawActor(hero,heroWalk,Hero);
        });
        if(speaking){
            auto pos=speaker==Hero?hero.pos:speaker==Elaine?lady.pos:sheriff.pos;
            screen.actorSpeech(pages.current().text,pos,speaker==Hero?15:speaker==Elaine?13:12);
        }
    }
};
}
