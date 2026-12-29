#pragma once
#include "game/rooms/isla.hpp"
#include "game/rooms/esgrima.hpp"
#include "game/dialogues/duelos.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/core/script_clock.hpp"

namespace lookout::duel {
struct Encounter {
    struct Traveller {
        Actor actor{island::traveller,{},Right,{}};
        int wait=0,name=0,color=3;
        // LS 202 conserva el tramo y los restos de la marcha entre ciclos.
        RoomWalk movement;
        Point origin;
        Direction initial=Right;
        int target=-1,elapsed=0;
        void start(Point p,Direction face,int destination){
            constexpr int objects[]={868,866,867,865};
            origin=p;initial=face;target=destination;elapsed=0;
            actor.pos=p;actor.facing=face;actor.tick=actor.pose=0;
            movement.speed={1,1};
            movement.reset(actor,island::scene);
            for(const auto& object:island::scene.objects)if(object.id==objects[target]){
                movement.go(actor,island::scene,object.approach,object.facing);
                return;
            }
        }
        void cycle(){
            for(int i=0;i<isla::ScriptClock::cycles(1);++i)movement.step(actor,island::scene);
            ++elapsed;
        }
        bool moving()const{return movement.moving(actor);}
    };
    std::array<Traveller,3> walkers;
    unsigned seed=19687;
    int visits=0,count=0,meetings=0,opponent=-1,following=-1;
    // EN 85 oculta el rótulo al vencer delay(120). LS 202 cede una vez más.
    static constexpr int captionDuration=isla::ScriptClock::delay(120);
    static constexpr int travellerWait(int draw){
        return isla::ScriptClock::delay(30*draw)+isla::ScriptClock::cycles(1);
    }
    // EN 85 arranca SC 24 tras una cesión y muestra el nombre tras otra.
    static constexpr int cycle=isla::ScriptClock::cycles(1),titleStart=2*cycle;
    int nameTicks=0,mapTicks=0;
    int visibleTitle()const{return mapTicks<titleStart?0:nameTicks;}
    void stepCaption(Record& record){
        if(!visits)return;
        if(mapTicks>=titleStart&&nameTicks)--nameTicks;
        if(++mapTicks==titleStart+cycle)mapTicks=titleStart;
        // La lectura de los rótulos sortea aunque el ratón no señale nada.
        if(mapTicks%cycle==0)record.scriptRandom(2);
    }
    // EX 85. La conversación de SC 111 se desarrolla fuera del mapa.
    void leaveMap(){
        nameTicks=0;
        following=-1;
        for(int i=0;i<count;++i)walkers[i].actor.path.clear();
        count=0;
    }
    bool askedSpeech=false,night=false,trained=false,poor=false;
    enum class Phase { Map, Talk, Exchange, Leave };
    Phase phase=Phase::Map;
    Dialogue pages;
    Contest fight{false};
    int offset=0,replyOffset=0,animation=0;
    int shift=0,direction=0;
    std::array<std::array<int,6>,5> strikes{};
    std::array<Swordplay::Exchange,5> passes{};
    int passCount=0;
    // SC 97 mantiene VAR_TIMER_NEXT en 10 hasta después de delay(30).
    // SC 98 cede seis veces. En el séptimo ciclo termina después de que
    // SC 97 haya consultado su estado. Se mantiene la última pose sin sonido.
    static constexpr int interval=10;
    static constexpr int frameTicks=isla::ScriptClock::cycles(1,interval);
    static constexpr int strikeTicks=6*frameTicks,passTicks=strikeTicks+frameTicks;
    static constexpr int restTicks=isla::ScriptClock::delay(30,interval);
    int elapsed()const{return passCount*passTicks+restTicks-animation;}
    int position()const{
        if(!animation)return shift;
        int t=elapsed();
        return shift-direction*(t<frameTicks?16:t<4*frameTicks?8:0);
    }
    void addPass(isla::ScriptRandom& draw,int attack,bool reverse){
        auto move=Swordplay::exchange(attack,draw);
        // SC 98 consume los seis sorteos antes de devolver el control a SC 97.
        // Adelantar la animación no debe alterar el siguiente insulto.
        for(int& sound:strikes.at(passCount))sound=draw(4);
        if(reverse)move={move.opponent,move.parry,move.feet,move.blade};
        passes.at(passCount++)=move;
    }
    // SC 97 y 85. Solo se desplazan durante el primer intercambio de un punto normal.
    void fence(Record& record){
        passCount=0;
        auto& draw=record.scriptRandom;
        direction=fight.finished()?0:playerPoint?1:-1;
        if(direction){
            addPass(draw,1+draw(6),false);
            passes[0].feet=passes[0].opponent=2;
            if(record.practice>1){
                for(int i=0;i<record.practice;++i){
                    bool reverse=draw(2)!=0;
                    addPass(draw,1+draw(6),reverse);
                }
                --record.practice;
            }
            addPass(draw,7,!playerPoint);
        }else addPass(draw,8,!playerPoint);
        shift+=direction*16;
        animation=passCount*passTicks+restTicks;
    }
    int drawing=0;
    bool playerPoint=false;
    bool active()const{return phase!=Phase::Map;}
    // LS 202. La primera posición se sortea antes del color y el nombre.
    static constexpr std::array<Point,5> stops={island::approach868,island::approach866,
        island::approach867,island::approach865,island::approach871};
    static Point spawn(Point p,bool first){
        auto pos=walkTarget(island::walkmap,p).point;
        // putActorAtObject proyecta de nuevo. En la bifurcación queda (71,86).
        return first?pos:walkTarget(island::walkmap,pos).point;
    }
    void route(Traveller& t,Point hero,bool first,isla::ScriptRandom& draw){
        constexpr int inks[]={3,9,12,14};
        auto& a=t.actor;
        t.target=-1;
        int source=-1;
        for(int i=0;;++i){
            if(!first)source=draw(5);
            auto p=first?Point{draw(65),draw(201)}:stops[source];
            a.pos=spawn(p,first);
            if(std::max(std::abs(a.pos.x-hero.x),std::abs(a.pos.y-hero.y))>20)break;
            // Una sala editada puede dejar sin espacio todos los puntos de aparición.
            // Al reaparecer demasiado cerca cede un ciclo en el propio mapa.
            // La espera negativa distingue esa pausa visible de la sala 0.
            if(!first||i==63){t.wait=first?cycle:-cycle;return;}
        }
        if(first){t.color=inks[draw(4)];t.name=draw(4);}
        int end;
        do end=draw(4);while(end==source);
        t.start(a.pos,a.facing,end);
        // El primer avance ocurre al final del propio ciclo de entrada.
        t.cycle();
    }
    void enter(Point hero,bool learned,Record& record,bool blocked=false){
        trained=learned;following=-1;nameTicks=captionDuration;mapTicks=0;
        // EN 85 comprueba Var[289] antes de incrementarla.
        if(visits<4)++visits;
        count=blocked||visits<4?0:trained?3:1;
        for(int i=0;i<count;++i){
            auto& t=walkers[i];
            t.wait=0;t.actor.path.clear();t.actor.tick=0;
            route(t,hero,true,record.scriptRandom);
        }
    }
    int hit(Point p)const{
        for(int i=0;i<count;++i){
            auto& t=walkers[i];
            if(!t.wait&&distance2({p.x,p.y+3},t.actor.pos)<=36)return i;
        }
        return -1;
    }
    void drawMap(Screen& screen)const{
        for(int i=0;i<count;++i){
            const auto& t=walkers[i];
            if(t.wait>0)continue;
            Costume clothes=island::traveller;
            std::array<Byte,16> colors;
            std::copy_n(clothes.atlas.colors,16,colors.begin());
            colors[4]=Byte(t.color);
            clothes.atlas.colors=colors.data();
            t.actor.render(screen,0,255,false,false,&clothes);
        }
    }
    MapCaption label(Point cursor)const{
        int hovered=hit(cursor);
        if(hovered<0)return {};
        constexpr const char* names[]={"dirty","smelly","bloody","ugly"};
        return {road::lines.at(names[walkers[hovered].name]).front(),cursor};
    }
    // SC 110 pide y=123 en ambas salas. La zona de la 49 acaba en 121.
    Point speaker(Voice voice)const{
        return {(voice==Voice::Player?134:184)+position(),fight.master?123:121};
    }
    void speak(Voice voice,const std::u32string& text){
        int center=std::clamp(speaker(voice).x,80,240);
        pages.sayWrapped(voice,text,prologue::smallFont,Screen::fixedSpeechWidth(center));
    }
    void say(const std::string& key,Voice voice=Voice::Other){
        for(auto& text:road::lines.at(key))speak(voice,text);
    }
    bool needsMints=false,loan=false;
    int greetingTicks=0;
    void greet(Record& record){
        greetingTicks=0;
        constexpr const char* greetings[]={"gutter","risk","leaveRoad","important"};
        say(greetings[record.scriptRandom(4)]);
    }
    void begin(int balance,Record& record,bool unlocked=false,bool hasMints=false){
        int next=0;
        for(int i=0;i<20;++i){next=record.scriptRandom(6);if(next!=opponent)break;}
        opponent=next;
        if(meetings<3)++meetings;
        phase=Phase::Talk;night=false;poor=balance<2&&!hasMints;
        needsMints=unlocked;loan=false;
        offset=replyOffset=animation=shift=direction=drawing=passCount=menuTicks=0;
        selection=-1;
        fight=Contest{false};
        // SC 111 escoge al rival. LS 200:0000 cede un ciclo antes de
        // sortear el saludo, de modo que SC 156 vuelve a ejecutarse.
        greetingTicks=cycle;
    }
    void travel(Actor& hero,int balance,Record& record,bool unlocked,bool hasMints){
        const bool due=mapTicks%cycle==0;
        for(int i=0;i<count;++i){
            auto& t=walkers[i];
            if(t.wait){
                t.wait+=t.wait<0?1:-1;
                if(!t.wait)route(t,hero.pos,false,record.scriptRandom);
                continue;
            }
            // Las partidas anteriores guardaban solo puntos sin vector subpíxel.
            // Agotar ese recorrido y usar la marcha de sala en la próxima salida.
            const bool legacy=t.target<0;
            if(legacy&&i!=following&&++t.actor.tick%cycle==0)t.actor.advance(1,1);
            if(hero.path.empty()&&(legacy||due||i==following||t.actor.path.empty())){
                // Al seguir al viajero también cuenta su proyección sobre el camino.
                bool reached=distance2(t.actor.pos,hero.pos)<4;
                if(i==following){
                    reached=reached||hero.pos==walkTarget(island::walkmap,t.actor.pos,-1).point;
                    following=-1;
                }
                if(reached){
                    leaveMap();begin(balance,record,unlocked,hasMints);return;
                }
            }
            if(i==following||(!legacy&&!due))continue;
            if(legacy?t.actor.path.empty():!t.moving()){
                t.wait=travellerWait(record.scriptRandom(5));
                t.target=-1;
                t.actor.pos={};
            }else if(!legacy)t.cycle();
        }
    }
    std::vector<std::string> topics()const{
        std::vector<std::string> result;
        if(!night)result.push_back("night");
        else if(!askedSpeech)result.push_back("speech");
        if(meetings==3)result.push_back("roads");
        if(trained)result.push_back("challenge");
        else if(poor)result.push_back("coins");
        result.push_back("sorry");
        return result;
    }
    // LS 200 de la sala 49 y SC 76/77 sortean al abrir la lista y en cada
    // ciclo de espera, incluso mientras SC 14 pronuncia la respuesta.
    int selection=-1,quiet=0;
    static constexpr int menuCycle=isla::ScriptClock::cycles(1);
    int menuTicks=0;
    void openMenu(Record& record){
        record.scriptRandom(2);
        menuTicks=menuCycle;
    }
    void advance(Record& record){
        if(greetingTicks||!pages.empty()||animation||selection>=0)return;
        if(phase==Phase::Leave){phase=Phase::Map;return;}
        if(phase==Phase::Talk&&!menuTicks)openMenu(record);
        if(phase!=Phase::Exchange)return;
        if(fight.commit(record)){
            phase=Phase::Leave;
            if(fight.yielded){phase=Phase::Map;return;}
            if(fight.player>=fight.target())say(!record.eligible()?"surrender":fight.master?"win":"ready");
            else{
                constexpr const char* lines[]={"yieldAgain","uncle","trick","lostSword","monkey"};
                say(record.lostByScore?lines[record.scriptRandom(5)]:"yieldFirst",Voice::Player);
                record.lostByScore=true;
            }
        }else if(fight.prompt(record.known,record.scriptRandom)){
            speak(Voice::Other,fight.attack(fight.pending+(fight.master?16:0)));
        }else if(!menuTicks)openMenu(record);
    }
    bool ready()const{return !greetingTicks&&pages.empty()&&!animation&&selection<0&&active();}
    int& scroll(){return fight.playerStarts?offset:replyOffset;}
    std::vector<std::u32string> labels(const Record& record){
        std::vector<std::u32string> rows;
        if(!ready())return rows;
        if(phase==Phase::Talk){
            for(auto& key:topics())rows.push_back(road::lines.at(key).front());
        }else{
            auto options=fight.choices(record.known);
            int& first=scroll();
            first=std::clamp(first,0,std::max(0,int(options.size())-6));
            for(int i=first;i<int(options.size())&&i<first+6;++i)
                rows.push_back(fight.playerStarts?fight.attack(options[i]):fight.reply(options[i]));
        }
        return rows;
    }
    // SC 17, 32, 72 y 86. Las teclas 1..6 seleccionan frases y los
    // verbos 109/110 desplazan una sola fila. El mapa y Carla comparten menú.
    void key(char code,Record& record){
        if(code>='1'&&code<='6')choose(code-'1',record);
        else if(phase==Phase::Exchange&&(code=='q'||code=='a'))choose(code=='q'?6:7,record);
    }
    int textX()const{return phase==Phase::Exchange?16:0;}
    std::vector<Choice> layout(const Record& record){
        std::vector<Choice> rows;
        for(auto& text:labels(record)){
            int i=int(rows.size());
            rows.push_back({i,145+8*i,{std::move(text)},8});
        }
        return rows;
    }
    int arrowAt(Point p,const Record& record){
        if(phase!=Phase::Exchange||!ready()||p.x<0||p.x>=16)return 0;
        if(p.y>=145&&p.y<169&&scroll()>0)return -1;
        if(p.y>=172&&p.y<196&&scroll()+6<int(fight.choices(record.known).size()))return 1;
        return 0;
    }
    void choose(int index,Record& record){
        if(!ready())return;
        if(phase==Phase::Exchange&&(index==6||index==7)){
            int before=scroll();
            scroll()+=index==6?-1:1;labels(record);
            if(scroll()!=before)openMenu(record);
            return;
        }
        auto rows=labels(record);
        if(index<0||index>=int(rows.size()))return;
        speak(Voice::Player,rows[index]);
        selection=index;
        quiet=2*menuCycle;
    }
    void deliver(Record& record){
        int index=selection;
        selection=-1;
        if(phase==Phase::Talk){
            menuTicks=0;
            auto key=topics()[index];
            if(key=="night"){night=true;say("hope");}
            else if(key=="speech"){askedSpeech=true;say("pirateTalk");}
            else if(key=="roads"){meetings=4;pages.say(Voice::Other,U"",0,isla::ScriptClock::delay(60));say("tired");}
            else if(key=="challenge"){phase=Phase::Exchange;fight.playerStarts=true;drawing=30;}
            else{
                if(key=="coins"){
                    say("spare",Voice::Player);
                    if(needsMints){
                        say("mints",Voice::Player);say("obvious");loan=true;
                    }else{
                        constexpr const char* excuses[]={"liar","never","apprentice","lastCoin"};
                        say(excuses[record.scriptRandom(4)]);
                    }
                }
                phase=Phase::Leave;
            }
            return;
        }
        drawing=menuTicks=0;
        int move=fight.choices(record.known)[scroll()+index];
        int prior=fight.player;
        if(fight.playerStarts){
            int roll=move<16?record.scriptRandom(11):0;
            fight.challenge(record.known,move,opponent+2,roll);
            if(fight.yielded)return;
            if(move>=33){
                constexpr const char* taunts[]={"rookie","laugh","classes","repeated"};
                say(taunts[record.scriptRandom(4)]);
            }else if(move>=16)say("invalid");
            else speak(Voice::Other,fight.reply(roll<skill[opponent]?move:16+record.scriptRandom(3)));
        }else{
            fight.respond(record.known,move);
            if(move==19){
                auto& text=fight.attack(fight.pending+(fight.master?16:0));
                speak(Voice::Other,road::lines.at("repeatPrefix").front()+text+road::lines.at("repeatSuffix").front());
                return;
            }
            if(fight.yielded)return;
        }
        playerPoint=fight.player>prior;
        fence(record);
    }
    void step(Record& record,audio::Effects& effects){
        if(greetingTicks){
            if(!--greetingTicks)greet(record);
            return;
        }
        if(selection>=0){
            // SC 14, 00FE–0105. Esperar al mensaje y dos cesiones antes de
            // escribir la elección. La última consulta ya no consume sorteo.
            if(!pages.empty())pages.step();
            else if(!--quiet){
                deliver(record);
                advance(record);
                return;
            }
            if(!menuTicks||!--menuTicks)openMenu(record);
            return;
        }
        if((phase==Phase::Talk||phase==Phase::Exchange)&&ready()&&menuTicks)--menuTicks;
        if(!pages.empty())pages.step();
        else if(animation){
            const int t=elapsed();
            if(t<passCount*passTicks&&t%passTicks<strikeTicks&&t%frameTicks==0)
                Swordplay::strike(effects,strikes.at(t/passTicks).at((t%passTicks)/frameTicks));
            --animation;
        }
        else if(drawing)--drawing;
        advance(record);
    }
    void skip(Record& record){
        if(greetingTicks)greet(record);
        if(selection>=0)deliver(record);
        pages.clear();animation=drawing=0;advance(record);
    }
    void click(Point p,Screen& screen,Record& record){
        if(!pages.empty()){pages.advance();advance(record);return;}
        if(animation){animation=0;advance(record);return;}
        if(int arrow=arrowAt(p,record)){choose(arrow<0?6:7,record);return;}
        for(auto& item:layout(record))
            if(item.overText(screen,{p.x-textX(),p.y})){choose(item.index,record);return;}
    }
    void draw(Screen& screen,Point cursor,const Record& record){
        auto& scene=fight.master?carla::scene:road::scene;
        screen.palette=scene.colors;screen.mask=scene.mask;screen.camera=0;
        screen.background(scene.background,0);
        bool talking=!pages.empty(),player=talking&&pages.current().voice==Voice::Player;
        bool moving=(!talking&&animation)||(phase==Phase::Leave&&passCount&&!fight.yielded);
        auto variant=fight.master?carla::fighter:road::rival;
        if(!fight.master)variant.atlas.colors=road::colors[opponent];
        // SC85 desplaza a ambos personajes ocho píxeles dos veces por punto.
        Actor pupil{gym::student,speaker(Voice::Player),Left,{}},pirate{variant,speaker(Voice::Other),Right,{}};
        pupil.tick=pirate.tick=talking?pages.current().duration:0;
        int leftLayer=0,rightLayer=0;
        if(moving){
            int t=std::min(elapsed(),passCount*passTicks-1);
            auto& pass=passes.at(t/passTicks);
            pupil.tick=pirate.tick=std::min(t%passTicks,strikeTicks-1);
            pupil.pose=pass.feet;pirate.pose=pass.opponent;
            leftLayer=pass.blade;rightLayer=pass.parry;
        }else if(phase==Phase::Exchange&&!fight.yielded){
            pupil.pose=pirate.pose=12;
            pupil.tick=pirate.tick=30-drawing;
        }
        pupil.render(screen,0,255,false,player,nullptr,leftLayer);
        pirate.render(screen,0,255,false,fight.master&&talking&&!player,nullptr,rightLayer,fight.master?0:talking&&!player?road::talk[opponent]:road::idle[opponent]);
        if(talking)screen.actorSpeech(pages.current().text,player?pupil.pos:pirate.pos,player?15:fight.master?10:road::ink[opponent]);
        auto rows=layout(record);
        if(rows.empty())return;
        std::fill(screen.pixels.begin()+320*144,screen.pixels.end(),0xff000000);
        for(auto& item:rows){
            int ink=item.overText(screen,{cursor.x-textX(),cursor.y})?14:2;
            screen.label(item.rows.front(),{textX(),item.y},ink);
        }
        if(phase==Phase::Exchange){
            auto arrow=[&](int direction,int top,std::u32string_view glyphs){
                if(arrowAt({0,top},record)!=direction)return;
                int ink=arrowAt(cursor,record)==direction?9:1;
                for(int line=0;line<3;++line)screen.label(glyphs.substr(line*2,2),{0,top+8*line},ink);
            };
            arrow(-1,145,U"\x01\x02\x05\x06\x07\x08");
            arrow(1,172,U"\x09\x0a\x05\x06\x03\x04");
        }
    }
};
}
