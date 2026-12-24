#pragma once
#include "game/rooms/camino.hpp"
#include "engine/navigation/stride.hpp"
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
    static constexpr int beforeGreeting=ScriptClock::delay(30),afterGreeting=ScriptClock::delay(10);
    void drawGreeting(Screen& screen)const{
        Screen::FullScreen view(screen,closeColors);
        screen.background(portrait,0,portraitMode4);
        if(pages.empty()||pages.current().pose)screen.tile(eyes,{184,40},0);
        screen.palette=closeColors;
        if(elapsed>=beforeGreeting&&!pages.empty())
            screen.fixedSpeech(pages.current().text,240,8,10);
    }
    Dialogue pages;
    Encounter battle;
    bool active()const{return phase!=Phase::Outside;}
    static bool hasShirt(const tavern::Memory& memory){
        return memory.trials[0]>=tavern::Progress::Acquired;
    }
    // SC 112 solo libera los guiones del duelo. SC 113 conserva las dos
    // posiciones alcanzadas por SC 85 hasta entregar la camiseta.
    Point duellist(Voice who)const{
        if(phase==Phase::Reward)return battle.speaker(who);
        return {who==Voice::Player?134:184,123};
    }
    void say(const std::string& key,Voice who=Voice::Other,int pose=0,int wins=0){
        // SC 58, 0742 y SC 121, 032E comparten la clave «really», pero
        // la advertencia anterior al duelo es distinta de la despedida al tendero.
        const auto& table=!won&&road::lines.contains(key)?road::lines:lines;
        for(auto text:table.at(key)){
            auto at=text.find(U"{victorias}");
            if(at!=text.npos){
                auto number=std::to_string(wins);
                text.replace(at,11,std::u32string(number.begin(),number.end()));
            }
            int center=std::clamp(duellist(who).x,80,240);
            if(phase==Phase::Greeting||phase==Phase::Defeat)center=240;
            else if(note!=Note::None&&who!=Voice::Player)center=readerPos.x;
            pages.sayWrapped(who,text,prologue::smallFont,Screen::fixedSpeechWidth(center),pose);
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
    static constexpr int cycle=ScriptClock::cycles(1);
    isla::Stride stride;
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
    // EN 61 y LS 201 sitúan a Carla en el patio antes de la salida de SC 113.
    // SC 58 usa el mismo punto si el visitante llega sin espada.
    void returnToDoor(){
        phase=Phase::Depart;
        readerPos={384,75};
        changeNote(Note::Door);
    }
    void finishDeparture(){
        inside=true;
        // SC 136 activa el bit 89 al final. SC 61 ya lo activó al comunicar el secuestro.
        if(directNote)recruited=true;
        directNote=false;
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
        if(elapsed==1)stride.begin(readerPos,target);
        if(elapsed%cycle)return;
        // La sala 44 usa escala completa. La zona de la puerta ajusta
        // la escala con la altura anterior a cada zancada.
        int scale=255;
        if(note==Note::Door){
            auto area=nearest(master::scene.map,readerPos).area;
            scale=master::scene.actorScale(master::scene.map.areas.at(area),readerPos.y);
        }
        readerPos=stride.advance(readerPos,scale);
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
            if(elapsed==ScriptClock::delay(60)){changeNote(Note::Reaction);say(directNote?"shock":"ohNo");say(directNote?"terrible":"ugly");}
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
            if(elapsed==ScriptClock::delay(30)){
                readerPos={376,73};
                phase=Phase::Depart;
                changeNote(Note::Yard);
            }
            break;
        case Note::Yard:
            if(elapsed==ScriptClock::delay(30)){
                // SC 61 activa 89 antes de volver. EN 61 retira al actor 5 y
                // WaitForActor se satisface en el mismo ciclo de la orden.
                if(recruited){
                    effects.play(sounds::effect0002);
                    changeNote(Note::Close);
                }else changeNote(Note::Door);
            }
            break;
        case Note::Door:
            walkCarla(master::approach722);
            if(readerPos==master::approach722){
                effects.play(sounds::effect0002);
                changeNote(Note::Close);
            }
            break;
        case Note::Close:
            if(elapsed==ScriptClock::delay(30)){effects.play(sounds::effect0003);changeNote(Note::Finish);}
            break;
        case Note::Finish:
            if(elapsed==ScriptClock::delay(60))finishDeparture();
            break;
        default:break;
        }
    }
    Actor noteFrame()const{
        Actor hero{guybrush,{134,123},Right,{}};
        if(note>=Note::Show&&note<=Note::Fold){
            bool folding=note==Note::Fold&&elapsed>=cycle;
            hero.pose=folding?7:6;
            int age=folding?elapsed-cycle:note==Note::Show?elapsed:20*cycle;
            hero.tick=5*(age/cycle);
        }
        return hero;
    }
    void drawNote(Screen& screen)const{
        bool talking=!pages.empty();
        bool player=talking&&pages.current().voice==Voice::Player;
        auto hero=noteFrame();
        hero.render(screen,0,255,false,player,hero.pose?&pier::reader:nullptr);
        Actor carla{resident,readerPos,note==Note::Leave?Back:Left,{}};
        carla.tick=5*(elapsed/cycle);
        if(note==Note::Approach||note==Note::Leave)carla.path.push_back(readerPos);
        carla.render(screen,0,255,false,talking&&!player);
        if(talking)screen.actorSpeech(pages.current().text,player?hero.pos:carla.pos,player?15:10);
    }
    void begin(bool armed,bool learned,bool proof,bool news=false){
        elapsed=0;
        directNote=false;
        readerPos={184,123};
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
            returnToDoor();break;
        case Phase::Defeat:returnToDoor();break;
        case Phase::Return:
            if(won)leaveWithNote(); // SC 61, 0539. Misma salida aunque no se entregue la carta.
            else if(!sword)returnToDoor();
            else{phase=Phase::Outside;elapsed=0;}
            break;
        default:break;
        }
    }
    void step(Record& record,tavern::Memory& memory,audio::Effects& effects){
        if(note!=Note::None){noteStep(effects);return;}
        if(phase==Phase::Greeting){
            if(elapsed<beforeGreeting){++elapsed;return;}
            if(!pages.empty()){pages.step();return;}
            // SC 61, 007D–0084. La cámara ya volvió a la sala 44, pero
            // transcurre una cesión más antes de ofrecer las respuestas.
            if(++elapsed<beforeGreeting+afterGreeting+(won?cycle:0))return;
            advance(record,memory);
            return;
        }
        if(phase==Phase::Duel)battle.step(record,effects);
        else pages.step();
        advance(record,memory);
    }
    void skip(Record& record,tavern::Memory& memory){
        if(note!=Note::None){
            if(note>=Note::Leave)finishDeparture();
            else leaveWithNote();
            return;
        }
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
            if(recruited)return;
            Actor actor{resident,readerPos,Back,{}};
            actor.tick=elapsed;
            if(note==Note::Door)actor.path.push_back(master::approach722);
            auto area=nearest(master::scene.map,actor.pos).area;
            actor.render(screen,0,master::scene.actorScale(master::scene.map.areas.at(area),actor.pos.y),false);
            return;
        }
        Actor actor{resident,{384,75},Right,{}};
        actor.tick=tick;
        if(phase==Phase::Outside){
            constexpr Direction turns[]={Right,Front,Left,Back};
            actor.facing=turns[tick%4];
        }
        actor.render(screen,0,master::scene.actorScale(master::scene.map.areas.at(
            nearest(master::scene.map,actor.pos).area),actor.pos.y),false,phase==Phase::Defeat);
    }
    bool fullScreen()const{return active()&&phase!=Phase::Depart&&phase!=Phase::Defeat;}
    void draw(Screen& screen,Point cursor,const Record& record){
        if(phase==Phase::Duel){battle.draw(screen,cursor,record);return;}
        if(phase==Phase::Greeting&&elapsed<beforeGreeting+afterGreeting){drawGreeting(screen);return;}
        screen.camera=0;
        screen.palette=scene.colors;screen.mask=scene.mask;screen.background(background,0);
        if(note!=Note::None){drawNote(screen);return;}
        bool talking=!pages.empty(),player=talking&&pages.current().voice==Voice::Player;
        Actor pupil{gym::student,duellist(Voice::Player),Left,{}},rival{fighter,duellist(Voice::Other),Right,{}};
        pupil.tick=rival.tick=talking?pages.current().duration:0;
        pupil.render(screen,0,255,false,player,won?&guybrush:nullptr);
        rival.render(screen,0,255,false,talking&&!player,won?&resident:nullptr);
        if(talking)screen.actorSpeech(pages.current().text,player?pupil.pos:rival.pos,player?15:10);
        for(auto& row:layout(screen)){
            int ink=row.contains(cursor.y)?14:11,y=row.y;
            screen.label(std::u32string(1,U'1'+row.index),{1,y},ink);
            for(auto& text:row.rows){screen.label(text,{13,y},ink);y+=9;}
        }
    }
};
}
