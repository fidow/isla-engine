#pragma once
#include "game/rooms/camino.hpp"
#include "game/dialogues/taberna.hpp"

namespace lookout::duel::carla {
struct Visit {
    enum class Phase { Outside, Greeting, Decide, Return, Start, Duel, Reward, Defeat, After, Depart };
    Phase phase=Phase::Outside;
    bool met=false,warned=false,inside=false,recruited=false,knowsNews=false;
    int attempts=0;
    bool sword=false,trained=false,rematch=false,friends=false,won=false;
    int elapsed=0;
    bool portraitMode4=false;
    // SC 58 y 61, delay(30) antes del texto y delay(10) después.
    static constexpr int beforeGreeting=15,afterGreeting=5;
    void drawGreeting(Screen& screen)const{
        Screen::FullScreen view(screen,closeColors);
        std::array<Color,256> colors;
        if(portraitMode4){
            std::copy_n(closeColors,colors.size(),colors.begin());
            colors[8]=closeColors[4];colors[6]=closeColors[5];
            colors[2]=closeColors[3];colors[10]=closeColors[15];
            screen.palette=colors.data();
        }
        screen.background(portrait,0);
        if(pages.empty()||pages.current().pose)screen.tile(eyes,{184,40},0);
        screen.palette=closeColors;
        if(elapsed>=beforeGreeting&&!pages.empty())
            screen.speech(pages.current().text,240,8,10,Screen::TextAnchor::Top);
    }
    Dialogue pages;
    Encounter battle;
    bool active()const{return phase!=Phase::Outside;}
    static bool hasShirt(const tavern::Memory& memory){
        return memory.trials[0]>=tavern::Progress::Acquired;
    }
    void say(const std::string& key,Voice who=Voice::Other,int pose=0,int wins=0){
        auto& table=lines.contains(key)?lines:road::lines;
        for(auto text:table.at(key)){
            auto at=text.find(U"{victorias}");
            if(at!=text.npos){
                auto number=std::to_string(wins);
                text.replace(at,11,std::u32string(number.begin(),number.end()));
            }
            pages.say(who,text,pose);
        }
    }
    void start(){
        if(attempts<4)++attempts;
        say("finish");phase=Phase::Start;
    }
    // SC 136 con el objeto 940 y SC 61 al comunicar el secuestro. Las esperas de la animación son independientes
    // de la longitud de los textos y del avance de página con el ratón.
    enum class Note { None, News, Enter, Show, Approach, Question, Pause, Reaction, Fold, Reply, Leave, Yard, Door, Close, Finish };
    Note note=Note::None;
    Point readerPos{184,123};
    static constexpr int cycle=3;
    void changeNote(Note next){note=next;elapsed=0;}
    bool directNote=false;
    void recruit(bool direct){
        directNote=direct;
        won=true;
        phase=Phase::Return;
        readerPos={184,123};
        if(direct)changeNote(Note::Enter);
        else{recruited=true;say("ridiculous");changeNote(Note::News);}
    }
    void leaveWithNote(){
        pages.clear();
        changeNote(Note::Leave);
    }
    void finishNote(){
        inside=recruited=true;
        phase=Phase::Outside;
        changeNote(Note::None);
    }
    void afterNoteLine(){
        if(!pages.empty())return;
        if(note==Note::News)changeNote(Note::Show);
        else if(note==Note::Question)changeNote(Note::Pause);
        else if(note==Note::Reaction)changeNote(Note::Fold);
        else if(note==Note::Reply)leaveWithNote();
    }
    void walkCarla(Point target){
        Actor actor{resident,readerPos,Left,{}};
        actor.path.push_back(target);
        actor.step();
        readerPos=actor.pos;
    }
    void noteStep(audio::Effects& effects){
        ++elapsed;
        switch(note){
        case Note::Enter:
            if(elapsed==cycle)changeNote(Note::Show);
            break;
        case Note::Show:
            if(elapsed==20*cycle)changeNote(Note::Approach);
            break;
        case Note::Approach:
            walkCarla({153,118});
            if(readerPos==Point{153,118}){
                if(directNote){changeNote(Note::Question);say("show");}
                else changeNote(Note::Pause);
            }
            break;
        case Note::News:case Note::Question:case Note::Reaction:case Note::Reply:
            pages.step();afterNoteLine();break;
        case Note::Pause:
            if(elapsed==30){changeNote(Note::Reaction);say(directNote?"shock":"ohNo");say(directNote?"terrible":"ugly");}
            break;
        case Note::Fold:
            if(elapsed==5*cycle){
                changeNote(Note::Reply);
                say(directNote?"sailing":"rescue",Voice::Player);
                say(directNote?"join":"crew");say(directNote?"meet":"dock");
            }
            break;
        case Note::Leave:
            walkCarla({170,90});
            if(elapsed==15){
                readerPos={376,73};
                phase=Phase::Depart;
                changeNote(Note::Yard);
            }
            break;
        case Note::Yard:
            if(elapsed==15)changeNote(Note::Door);
            break;
        case Note::Door:
            walkCarla(master::approach722);
            if(readerPos==master::approach722){
                effects.play(sounds::effect0002);
                changeNote(Note::Close);
            }
            break;
        case Note::Close:
            if(elapsed==15){effects.play(sounds::effect0003);changeNote(Note::Finish);}
            break;
        case Note::Finish:
            if(elapsed==30)finishNote();
            break;
        default:break;
        }
    }
    void drawNote(Screen& screen)const{
        bool reading=note>=Note::Show&&note<=Note::Fold;
        bool folding=note==Note::Fold&&elapsed>=cycle;
        bool talking=!pages.empty();
        bool player=talking&&pages.current().voice==Voice::Player;
        Actor hero{guybrush,{134,123},Right,{}};
        if(reading){
            hero.pose=folding?7:6;
            hero.tick=folding?elapsed-cycle:note==Note::Show?elapsed:20*cycle;
        }
        hero.render(screen,0,255,false,player,reading?&pier::reader:nullptr);
        Actor carla{resident,readerPos,note==Note::Leave?Back:Left,{}};
        carla.tick=elapsed;
        if(note==Note::Approach||note==Note::Leave)carla.path.push_back(readerPos);
        carla.render(screen,0,255,false,talking&&!player);
        if(talking)screen.speech(pages.current().text,player?hero.pos.x:carla.pos.x,60,player?15:10);
    }
    void begin(bool armed,bool learned,bool proof,bool news=false){
        elapsed=0;
        knowsNews=news;
        sword=armed;trained=learned;won=proof;
        rematch=friends=false;
        battle.pages.clear();
        battle.phase=Encounter::Phase::Map;
        battle.offset=battle.replyOffset=battle.animation=battle.shift=battle.drawing=battle.passCount=battle.menuTicks=0;
        battle.fight=Contest{true};
        if(proof){
            phase=Phase::Greeting;say("already");say("what",Voice::Other,1);
        }else if(!attempts){
            phase=Phase::Greeting;
            say(met?"return":"dare");
            say(met?"again":"denied",Voice::Other,1);
            met=true;
        }else{
            constexpr const char* tries[]={"retry","understood","fresh","remember"};
            say(tries[attempts-1],Voice::Player);
            start();
        }
    }
    std::vector<std::string> options()const{
        if(!pages.empty())return {};
        if(phase==Phase::Decide)return {"speak","name","jackets"};
        if(phase!=Phase::After)return {};
        std::vector<std::string> items;
        if(!rematch)items.push_back("rematch");
        if(!friends)items.push_back("friends");
        if(knowsNews)items.push_back("abducted");
        items.push_back("go");
        return items;
    }
    std::vector<Choice> layout(const Screen& screen)const{
        std::vector<std::u32string> labels;
        for(auto& id:options())labels.push_back((won?lines:road::lines).at(id).front());
        return layoutChoices(screen,labels);
    }
    void choose(int index,Record& record){
        if(phase==Phase::Duel){battle.choose(index,record);return;}
        auto list=options();
        if(index<0||index>=int(list.size()))return;
        auto key=list[index];
        say(key,Voice::Player);
        if(won){
            if(key=="abducted"){recruit(false);return;}
            if(key=="rematch"){rematch=true;say("laugh");}
            if(key=="friends"){friends=true;say("away");}
            if(key=="go"||(!knowsNews&&rematch&&friends)){
                if(key!="go")say("leave",Voice::Player);
                say("good");phase=Phase::Return;
            }
            return;
        }
        if(key=="name")say("truth");
        else{
            if(key=="speak")say("doubt");
            else{say("size");say("stock");}
            say("honest");say("yes",Voice::Player);
        }
        phase=Phase::Return;
        if(!sword){say("unarmed");return;}
        if(!trained){
            if(warned)say("refuse");
            else{
                warned=true;
                say("score");say("uh",Voice::Player);say("really");say("agree",Voice::Player);
                say("defend");say("well",Voice::Player);say("see");say("ethics");
            }
            return;
        }
        say("face");
        if(record.eligible())start();
        else if(!record.victories){say("newspaper");say("hopeless");}
        else if(record.victories==1){say("one");say("barely");}
        else{say("wins",Voice::Other,0,record.victories);say("enough");}
    }
    void advance(Record& record,tavern::Memory& memory){
        if(!pages.empty())return;
        switch(phase){
        case Phase::Greeting:phase=won?Phase::After:Phase::Decide;break;
        case Phase::Start:
            phase=Phase::Duel;battle.phase=Encounter::Phase::Exchange;
            battle.drawing=30;battle.advance(record);break;
        case Phase::Duel:
            if(battle.active())break;
            if(battle.fight.player>=5){
                phase=Phase::Reward;say("satisfied");say("proof");
            }else{phase=Phase::Defeat;say("lesson");}
            break;
        case Phase::Reward:
            memory.acquire(tavern::Trial::Sword);
            phase=Phase::Depart;elapsed=0;break;
        case Phase::Defeat:phase=Phase::Depart;elapsed=0;break;
        case Phase::Return:
            phase=won||!sword?Phase::Depart:Phase::Outside;elapsed=0;break;
        default:break;
        }
    }
    void step(Record& record,tavern::Memory& memory,audio::Effects& effects){
        if(note!=Note::None){noteStep(effects);return;}
        if(phase==Phase::Greeting){
            if(elapsed<beforeGreeting){++elapsed;return;}
            if(!pages.empty()){pages.step();return;}
            if(++elapsed<beforeGreeting+afterGreeting)return;
            advance(record,memory);
            return;
        }
        if(phase==Phase::Depart){
            if(++elapsed>=48){inside=true;phase=Phase::Outside;}
            return;
        }
        if(phase==Phase::Duel)battle.step(record,effects);
        else pages.step();
        advance(record,memory);
    }
    void skip(Record& record,tavern::Memory& memory){
        if(note!=Note::None){
            if(note>=Note::Leave)finishNote();
            else leaveWithNote();
            return;
        }
        if(phase==Phase::Depart){phase=Phase::Outside;inside=true;return;}
        if(phase==Phase::Duel)battle.skip(record);
        else pages.clear();
        advance(record,memory);
    }
    void click(Point p,Screen& screen,Record& record,tavern::Memory& memory){
        if(note!=Note::None){
            if(!pages.empty()){pages.advance();afterNoteLine();}
            return;
        }
        if(phase==Phase::Greeting){
            if(elapsed>=beforeGreeting&&!pages.empty())pages.advance();
            return;
        }
        if(phase==Phase::Duel)battle.click(p,screen,record);
        else if(!pages.empty())pages.advance();
        else for(auto& row:layout(screen))if(row.contains(p.y)){choose(row.index,record);break;}
        advance(record,memory);
    }
    void exterior(Screen& screen,int tick)const{
        if(inside||(recruited&&phase==Phase::Outside))return;
        if(note!=Note::None){
            if(note==Note::Finish)return;
            if(note==Note::Close)screen.tile(door,{360,48},0);
            Actor actor{resident,readerPos,Back,{}};
            actor.tick=elapsed;
            if(note==Note::Door)actor.path.push_back(master::approach722);
            auto area=nearest(master::scene.map,actor.pos).area;
            actor.render(screen,0,master::scene.actorScale(master::scene.map.areas.at(area),actor.pos.y),false);
            return;
        }
        int n=phase==Phase::Depart?std::min(16,elapsed):0;
        if(n==16)screen.tile(door,{360,48},0);
        if(elapsed>=36&&phase==Phase::Depart)return;
        Actor actor{resident,{384-n,75-n/2},Right,{}};
        actor.tick=tick;
        if(n){actor.path.push_back({368,67});actor.facing=Left;}
        else if(phase==Phase::Outside){
            constexpr Direction turns[]={Right,Front,Left,Back};
            actor.facing=turns[tick%4];
        }
        actor.render(screen,0,master::scene.actorScale(master::scene.map.areas.at(
            nearest(master::scene.map,actor.pos).area),actor.pos.y),false,phase==Phase::Defeat);
    }
    bool fullScreen()const{return active()&&phase!=Phase::Depart&&phase!=Phase::Defeat;}
    void draw(Screen& screen,Point cursor,const Record& record){
        if(phase==Phase::Duel){battle.draw(screen,cursor,record);return;}
        if(phase==Phase::Greeting){drawGreeting(screen);return;}
        screen.camera=0;
        screen.palette=scene.colors;screen.mask=scene.mask;screen.background(background,0);
        if(note!=Note::None){drawNote(screen);return;}
        bool talking=!pages.empty(),player=talking&&pages.current().voice==Voice::Player;
        Actor pupil{gym::student,{134,123},Left,{}},rival{fighter,{184,123},Right,{}};
        pupil.tick=rival.tick=talking?pages.current().duration:0;
        pupil.render(screen,0,255,false,player,won?&guybrush:nullptr);
        rival.render(screen,0,255,false,talking&&!player,won?&resident:nullptr);
        if(talking)screen.speech(pages.current().text,player?112:206,60,player?15:10);
        for(auto& row:layout(screen)){
            int ink=row.contains(cursor.y)?14:11,y=row.y;
            screen.label(std::u32string(1,U'1'+row.index),{1,y},ink);
            for(auto& text:row.rows){screen.label(text,{13,y},ink);y+=9;}
        }
    }
};
}
