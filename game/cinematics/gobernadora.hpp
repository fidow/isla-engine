#pragma once
#include "game/rooms/mansion.hpp"
#include "game/rooms/carcel.hpp"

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
    // LS 200 al terminar el parpadeo deja a SC 116 la consulta del ciclo siguiente.
    using Clock=isla::ScriptClock;
    static constexpr int blinkDuration=Clock::cycles(4)+Clock::delay(30)+Clock::cycles(1);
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
    int cameraGoal=320;
    bool active()const{return phase!=Idle;}
    bool waiting()const{return active()&&!blink&&!pause&&after==AfterLine::None&&script.empty()&&pages.empty()&&(phase==Question||phase==Portrait);}
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> labels;
        if(!waiting())return labels;
        if(phase==Question){
            for(auto& branch:excuses)labels.push_back(lines.at(branch.choice).front());
        }else if(round<3){
            for(auto key:replies[round])labels.push_back(lines.at(key).front());
        }
        return labels;
    }
    void say(Speaker who,const char* key){script.push_back({who,key});}
    void start(){
        phase=Pursuit;
        visibleSheriff=false;
        for(auto& text:jail::lines.at("escape"))pages.say(Voice::Player,text);
        script={{Sheriff,"caught"},{Hero,"uh"},{Sheriff,"idol"},{Hero,"explain"},
                {Sheriff,"meToo"},{Sheriff,"poison"},{Hero,"sleeping"},{Sheriff,"house"},
                {Hero,"ajar"},{Sheriff,"art"},{Hero,"wrong"},{Sheriff,"really"},{Sheriff,"listen"}};
    }
    void question(Actor& hero,Screen& screen){
        visibleSheriff=true;
        hero.path.clear();hero.pos={325,131};hero.facing=Right;
        sheriff.path.clear();sheriff.pos={375,131};sheriff.facing=Left;
        screen.camera=cameraGoal=200;
        phase=Question;
    }
    void portrait(Actor& hero,Screen& screen){
        resetPortrait();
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
        if(!waiting()||index<0)return;
        if(phase==Question){
            if(index>=5)return;
            excuse=index;
            auto branch=excuses[index];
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
        visibleLady=visibleSheriff=false;
        hero.path.clear();hero.facing=Front;
        hero.pos=nearest(estate::foyer::damaged,{skipped?365:335,131}).point;
        screen.camera=cameraGoal=hero.pos.x-160;
        say(Hero,"regret");
    }
    void skip(Actor& hero,Screen& screen){
        script.clear();pages.clear();resetPortrait();
        switch(phase){
        case Pursuit:question(hero,screen);break;
        case Defence:portrait(hero,screen);break;
        case Portrait:case Departure:regret(hero,screen,true);break;
        case Regret:phase=Idle;break;
        default:break;
        }
    }
    void beginLine(Actor& hero,Screen& screen,Line line){
        speaker=line.who;
        std::string_view key=line.key;
        if(phase==Pursuit){
            if(key=="caught")visibleSheriff=true;
            hero.facing=Right;
            if(key=="idol"){sheriff.path={{510,82}};hero.path={{400,125}};}
            if(key=="meToo")sheriff.path={{487,106}};
            if(key=="poison"){hero.path={{375,131}};sheriff.path={{425,125}};cameraGoal=200;}
            if(key=="house"){hero.path={{350,131}};sheriff.path={{400,131}};}
            if(key=="art"){hero.path={{325,131}};sheriff.path={{375,131}};}
        }
        if(key=="arrival"){visibleLady=true;cameraGoal=248;}
        if(key=="charge"){lady.path={{510,82},{487,106},{400,131}};sheriff.facing=Right;}
        if(key=="later"){sheriff.path={{344,131}};}
        if(key=="excuse"){sheriff.path={{200,131}};lady.path={{300,131}};hero.facing=Left;}
        if(phase==Portrait){
            if(key=="governor"||key=="relax"||key=="lookout"||key=="pirate"||key=="see"
               ||key=="sweet"||key==excuses[excuse].echo)after=AfterLine::Blink;
            else if(key=="face")after=AfterLine::Smile;
            else if(speaker==Hero&&round==3)after=AfterLine::Relax;
        }
        for(const auto& text:lines.at(line.key)){
            auto voice=speaker==Hero?Voice::Player:Voice::Other;
            if(phase!=Portrait){pages.say(voice,text);continue;}
            // Los espacios sustituidos por cambios de línea no incrementan el contador.
            std::u32string formatted;
            for(const auto& row:screen.speechLines(text,screen.actorSpeechWidth({speaker==Hero?240:80,88}))){
                if(!formatted.empty())formatted+=U'\n';
                formatted+=row;
            }
            pages.say(voice,std::move(formatted));
        }
    }
    void step(Actor& hero,Screen& screen){
        if(phase!=Portrait){
            screen.camera+=std::clamp(cameraGoal-screen.camera,-4,4);
            hero.step();sheriff.step(3,2);lady.step(3,2);
            if(sheriff.pos.x==200)visibleSheriff=false;
            if(phase==Departure&&lady.path.empty())visibleLady=false;
        }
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
            auto line=script.front();script.pop_front();
            beginLine(hero,screen,line);
            return;
        }
        if(phase==Pursuit)question(hero,screen);
        else if(phase==Defence)portrait(hero,screen);
        else if(phase==Portrait&&round==3){
            phase=Departure;
            screen.camera=cameraGoal=165;
            hero.path={{335,131}};
            lady.path={{400,131},{487,106},{510,82},{540,28}};
            for(auto key:{"bgglw","mfrnkf","dmnkly","gosh"})say(Hero,key);
        }else if(phase==Departure&&lady.path.empty())regret(hero,screen,false);
        else if(phase==Regret)phase=Idle;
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
        if(visibleLady&&lady.pos.y<35)screen.tile(upperDoor,{536,8},0);
        if(visibleLady)lady.render(screen,0,255,false,speaking&&speaker==Elaine);
        if(visibleSheriff)sheriff.render(screen,0,255,false,speaking&&speaker==Sheriff);
        hero.render(screen,0,255,false,speaking&&speaker==Hero);
        if(speaking){
            auto pos=speaker==Hero?hero.pos:speaker==Elaine?lady.pos:sheriff.pos;
            screen.speech(pages.current().text,pos.x-screen.camera,pos.y-48,speaker==Hero?15:speaker==Elaine?13:12);
        }
    }
};
}
