#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"
#include "game/cinematics/desenlace.hpp"

namespace lookout::departure {
// LF 78, LS 200. Las ocho posiciones conservan el último dibujo elegido.
struct ChurchLights {
    isla::ScriptRandom ceremony;
    unsigned flames=0;
    int wait=0;
    void step(){step(ceremony);}
    void step(isla::ScriptRandom& draw){
        if(wait){--wait;return;}
        wait=isla::ScriptClock::cycles(1)-1;
        for(int i=0;i<8;++i){
            unsigned tile=draw(17);
            if(tile==16)continue; // El archivo de esta sala termina en 836.
            unsigned bit=1u<<(tile%8);
            flames=tile<8?flames&~bit:flames|bit;
        }
    }
    void draw(Screen& s)const{
        for(int i=0;i<8;++i){
            auto& [pic,origin]=church::layers.at(821+i+8*((flames>>i)&1));
            s.tile(pic,origin,0);
        }
    }
};
// LF 78, LS 203. El invitado cruza mientras se puede contestar.
struct ChurchExit {
    Point pos=church::approach820;
    isla::Stride leg;
    int age=-1;
    bool visible()const{return age>=0&&pos!=church::approach819;}
    void step(bool ready){
        if(age<0){
            if(!ready)return;
            leg.begin(pos,church::approach819,{16,4});
        }else if(!visible())return;
        if(++age%isla::ScriptClock::cycles(1)==0){
            auto& room=church::scene;
            auto& area=room.map.areas.at(nearest(room.map,pos).area);
            pos=leg.advance(pos,room.actorScale(area,pos.y));
        }
    }
    int cell()const{
        auto& frames=pierGhost.actions.at(8*4+Left).front().frames;
        return frames.empty()||!visible()?-1:frames[(age/isla::ScriptClock::cycles(1))%frames.size()];
    }
    void draw(Screen& s)const{
        if(!visible())return;
        auto& room=church::scene;
        auto& area=room.map.areas.at(nearest(room.map,pos).area);
        // La pose 8 sustituye el cuerpo entero. Las demás capas solo cuentan ciclos.
        int frame=cell();
        if(frame>=0)s.draw(pierGhost.atlas,pierGhost.cells.at(frame),pos,true,room.actorScale(area,pos.y),0,area.depth);
    }
};
// Parte IV. Las dos calles reutilizan los fondos de la primera visita.
struct Wedding {
    using L=Location;
    enum Phase { Free, Stop, PierTalk, PierExit, ApproachGuest, Invitation, Proof, StepAway, StepBack, Skin, VoiceTest, Smell, Cap,
                 StreetExit, Arch, ChurchEntry, Ceremony, Objection, AltarEntry, Challenge, Unmask, Governor, Dress, Escape, Pursuit, Chase, Ending };
    Phase phase=Free;
    Finale finale;
    ChurchLights lights;
    ChurchExit guestExit;
    isla::WalkCycle churchWalk;
    isla::Stride groomLeg;
    Point groomPos{184,105};
    static constexpr Point groomGoal{178,132};
    static constexpr Point heroGoal{110,132};
    Direction distantGroom()const{
        // La media vuelta de espaldas al frente pasa por la izquierda.
        return phase!=Objection||!tick?Back:tick<=isla::ScriptClock::cycles(1)?Left:Front;
    }
    Actor approachingGroom()const{
        Actor actor{groom,groomPos,Front,{},tick};
        if(groomPos!=groomGoal){
            actor.path.push_back(groomGoal);
            actor.walkFrame=std::max(0,tick/isla::ScriptClock::cycles(1)-1);
        }
        else actor.facing=Left;
        return actor;
    }
    bool pierClear=false,streetClear=false,door=false,revealed=false;
    bool askedEscape=false,askedMarriage=false;
    Dialogue mutter;
    int tick=0,pending=0;
    Verb order=Verb::Walk;
    bool sprayGuest=false;
    using Clock=isla::ScriptClock;
    // LS 213 en la calle. Los dos delay(30) ocupan seis ciclos cada uno.
    static constexpr std::pair<int,int> streetPoses[]={{0,6},{11,7},{17,8},{25,9},{29,10},{44,8},{50,11}};
    static constexpr int guestHit=Clock::cycles(35)+1,guestGone=Clock::cycles(44)+1;
    static constexpr int streetEnd=Clock::cycles(56)+1;
    static constexpr int ceremonyTimeout=Clock::delay(600);
    Actor streetVisitor(int clock)const{
        bool sprayed=phase==StreetExit&&tick>=guestHit;
        int age=sprayed?5*((tick-guestHit)/Clock::cycles(1)):clock;
        return {weddingGuest,{240,128},Right,{},age,sprayed?6:0};
    }
    Actor streetHero(const Actor& h)const{
        // LS 213. Cada cambio de postura inicia su propia pista del traje 101.
        Actor spraying{bottleHero,h.pos,h.facing};
        int cycle=(tick-1)/Clock::cycles(1);
        for(auto [first,pose]:streetPoses)if(cycle>=first){
            spraying.pose=pose;spraying.tick=5*(cycle-first);
        }
        return spraying;
    }
    // LS 200 de la sala 45. La imagen 967 entra con la acción 9.
    static constexpr int dressSeven=Clock::cycles(11)+Clock::delay(60);
    static constexpr int dressEight=dressSeven+Clock::cycles(26)+Clock::delay(60);
    static constexpr int dressDown=dressEight+Clock::cycles(8);
    static constexpr int dressEnd=dressDown+Clock::delay(60);
    static constexpr std::pair<int,int> dressPoses[]={{0,6},{dressSeven,7},{dressEight,8},{dressDown,9}};
    // La acción 9 sigue animándose al comenzar el diálogo. LS 200 inicia la
    // marcha en paralelo a la última frase y retira a cada actor al llegar.
    struct ExitWalk {
        isla::RoomWalk path;
        Point feet{};
        Direction facing=Front;
        std::deque<Point> steps;
        int frame=-1;
        Actor figure(const Costume& costume)const{
            return Actor{costume,feet,facing,steps,0,0,frame};
        }
        void begin(const Costume& costume,Point origin,Direction dir,Point speed){
            path={};path.speed=speed;feet=origin;facing=dir;steps.clear();frame=-1;
            auto actor=figure(costume);
            path.go(actor,altar::scene,{340,105});
            steps=actor.path;
        }
        void step(const Costume& costume){
            auto actor=figure(costume);
            path.step(actor,altar::scene);
            feet=actor.pos;facing=actor.facing;frame=actor.walkFrame;steps=actor.path;
        }
        void draw(Screen& screen,const Costume& costume,int pose=0)const{
            auto actor=figure(costume);
            actor.pose=pose;
            actor.tick=5*std::max(0,frame);
            int depth=altar::scene.map.areas.at(path.area(actor,altar::scene)).depth;
            actor.render(screen,0,255,depth);
        }
    };
    ExitWalk leaving;
    isla::RoomWalk chase;
    int dressAge=0,afterExit=0;
    bool running=false;
    void escape(Actor& hero,Dialogue& d){
        if(phase==Escape){
            ++dressAge;
            if(!tick&&!d.empty()&&d.current().text!=lines.at("altar078F").front())return;
            ++tick;
            constexpr int wait=Clock::delay(60);
            if(tick==wait){
                chase={};chase.go(hero,altar::scene,{100,105});
            }else if(tick>wait&&!running){
                chase.step(hero,altar::scene);
                if(!chase.moving(hero)){
                    hero.facing=Right;
                    leaving.begin(bride,{140,105},Front,{12,4});
                    running=true;
                }
            }else if(running){
                if(!leaving.steps.empty())leaving.step(bride);
                else if(++afterExit==wait){
                    say(d,"altar07DC");
                    start(Pursuit);
                }
            }
        }else if(phase==Pursuit){
            if(!tick){
                if(!d.empty())return;
                chase.go(hero,altar::scene,{136,132});
                say(d,"altar07F3",10);
            }else if(chase.moving(hero)){
                chase.step(hero,altar::scene);
                if(!chase.moving(hero))hero.facing=Right;
            }else if(d.empty()){
                leaving.begin(governor,{220,124},Right,{8,2});
                start(Chase);
                say(d,"altar085C");
                return;
            }
            ++tick;
        }else{
            if(!leaving.steps.empty())leaving.step(governor);
            else if(d.empty()){start(Ending);say(d,"altar08B0",9);}
        }
    }
    bool busy()const{return phase!=Free||pending!=0||(finale.active()&&!finale.resting());}
    void start(Phase p){
        if(p==Ceremony)guestExit={};
        if(p==ChurchEntry||p==Objection||p==AltarEntry)churchWalk={};
        phase=p;tick=0;pending=0;
    }
    void walkInChurch(Actor& hero){
        churchWalk.stepScaled(hero,[&]{
            auto& room=church::scene;
            auto& area=room.map.areas.at(nearest(room.map,hero.pos).area);
            return room.actorScale(area,hero.pos.y);
        });
    }
    // Anchura de 9EB4 al hablar. El menú conserva la fuente de los verbos.
    int speechWidth(int actor)const{
        int center=160;
        if(actor==1)center=phase==Governor?160:159;
        else if(actor==10)center=220;
        else if(actor==9){
            int camera=(phase==StepAway?309:street::approach116.x)-160;
            center=phase>=AltarEntry?groomGoal.x:240-camera;
        }else if(actor==7)center=210;
        else if(phase==PierTalk)center=128;
        else if(phase==Ceremony)center=145;
        else if(phase==Pursuit)center=100;
        else if(phase==Chase)center=136;
        else if(phase>=AltarEntry)center=heroGoal.x;
        return Screen::fixedSpeechWidth(center);
    }
    void say(Dialogue& d,const char* key,int actor=0)const{
        RootReturn::page(d,key,actor,speechWidth(actor));
    }
    // LS 200, 0564–05A6. El menú permanece activo mientras habla el actor 9.
    // Tras la última página queda un ciclo en silencio antes de repetir 0573.
    void beginMutter(){
        if(askedEscape||askedMarriage||!mutter.empty())return;
        say(mutter,"altar0573",9);
        mutter.say(Voice::Other,U"",0,Clock::cycles(1));
    }
    std::vector<std::u32string> options()const{
        auto list=[](std::initializer_list<const char*> keys){
            std::vector<std::u32string> out;
            for(auto k:keys)out.push_back(lines.at(k).front());
            return out;
        };
        switch(phase){
        case PierTalk:return list({"pier00BF","pier011A","pier016B","pier01BC"});
        case Invitation:return list({"guest0072","guest00B9","guest00FF","guest015F"});
        case Proof:return list({"guest022B","guest0260","guest02C5"});
        case Skin:return list({"guest0405","guest044A","guest04B4"});
        case VoiceTest:return list({"guest05A7","guest05EA","guest0654"});
        case Smell:return list({"guest077A","guest07E5","guest0842"});
        case Cap:return list({"guest0951","guest0988","guest09BF","guest09F7"});
        case Ceremony:return list({"church0109","church0158","church01A1","church01DB"});
        case Challenge:return list({"altar005B","altar00C3","altar010C","altar0163"});
        case Governor:{
            std::vector<std::u32string> out;
            if(!askedEscape)out.push_back(lines.at("altar0461").front());
            if(!askedMarriage)out.push_back(lines.at("altar04B5").front());
            out.push_back(lines.at("altar0510").front());
            return out;
        }
        default:return {};
        }
    }
    auto choices(const Screen& s)const{
        return phase==Governor?layoutChoices(s,options(),145,8,320):layoutChoices(s,options());
    }
    bool overChoice(const isla::Choice& c,const Screen& s,Point p)const{
        return phase==Governor?c.overText(s,p):c.contains(p.y);
    }
    void choose(int i,Dialogue& d){
        if(!d.empty())return;
        auto choices=options();
        if(i<0||i>=int(choices.size()))return;
        d.sayWrapped(Voice::Player,choices[i],prologue::smallFont,speechWidth(0));
        switch(phase){
        case PierTalk:{
            constexpr const char* reply[]={"pier0211","pier0261","pier02A3","pier02EC"};
            say(d,reply[i],7);start(PierExit);return;
        }
        case Governor:
            // LS 201 cancela el bucle con la primera elección válida.
            mutter.clear();
            if(i==int(choices.size())-1)start(Dress);
            else if(!askedEscape&&i==0){
                askedEscape=true;say(d,"altar05C1",10);say(d,"altar05F1",9);say(d,"altar05FC",10);
            }else{
                askedMarriage=true;say(d,"altar0657",9);say(d,"altar066D",10);
            }
            return;
        case Invitation:
            if(i==0){say(d,"guest0205",9);start(Proof);return;}
            if(i==2)break;
            [[fallthrough]];
        case Proof:
            if(phase==Proof&&i==1)break;
            say(d,"guest0366");start(StepAway);return;
        case Skin:
            if(i==2)break;
            say(d,"guest0532",9);start(VoiceTest);return;
        case VoiceTest:
            if(i==2)break;
            say(d,i?"guest0703":"guest06CC",9);say(d,"guest0725",9);start(Smell);return;
        case Smell:
            if(i==2)break;
            say(d,i?"guest08CF":"guest08B7",9);say(d,"guest08F2",9);start(Cap);return;
        case Cap:if(i!=3)say(d,"guest0A61");break;
        case Ceremony:say(d,"church0231",1);start(Objection);return;
        case Challenge:{
            constexpr const char* answer[]={"altar01E3","altar0209","altar0247","altar027E"};
            say(d,answer[i],9);start(Unmask);return;
        }
        default:return;
        }
        start(StreetExit);
    }
    void skip(Actor& hero,Dialogue& d){
        if(finale.active()){finale.skip(d);return;}
        d.clear();
        if(phase==Stop){hero.pos={128,121};hero.facing=Right;start(PierTalk);}
        else if(phase==StepAway||phase==StepBack){
            hero.path.clear();hero.pos=street::approach116;hero.facing=Left;start(Skin);
        }
        else if(phase==Unmask){revealed=true;start(Governor);}
        else if(phase>=Dress&&phase<Ending){
            hero.path.clear();hero.walkFrame=-1;
            hero.pos={136,132};hero.facing=Right;start(Ending);say(d,"altar08B0",9);
        }
        if(phase==Governor)beginMutter();
    }
    const Hotspot* hit(L l,Point p)const{
        for(auto& o:findRoom(int(l))->objects){
            if(!o.contains(p))continue;
            int id=o.id;
            if((l==L::ReturnDock&&(id==862||id==863))||
               (l==L::ReturnStreet&&(id==458||id==459||id==452||(id==116&&!streetClear)))||
               (l==L::ReturnHigh&&id>=441&&id<=447&&id!=444))return &o;
        }
        return nullptr;
    }
    void click(Point p,int camera,bool right,Actor& h,Actions& actions,L l,int item,Dialogue& d){
        if(l==L::Altar||l==L::Church)return;
        if(int b=Actions::hit(p);b>=0){actions.selected=verbs[b].verb;return;}
        if(p.y>=144)return;
        p.x+=camera;
        auto o=hit(l,p);
        pending=o?o->id:0;
        order=right&&pending==447?(door?Verb::Close:Verb::Open):actions.selected;
        actions.selected=Verb::Walk;
        // OC 783 invierte los operandos para pasar la botella a OC 116.
        sprayGuest=order==Verb::Use&&item==783&&pending==116;
        if(order==Verb::Use&&item==783&&pending&&!sprayGuest){
            pending=0;h.path.clear();d.say(Voice::Player,lines.at("brig783")[3]);return;
        }
        if(l==L::ReturnDock){
            if(pending==862)h.facing=Right;
            h.walk(pier::scene.map,{pending?309:std::clamp(p.x,7,312),121});
        }else h.walk(findRoom(int(l))->map,o?o->approach:p);
    }
    void enter(Actor& h,L& l,L next,Point pos,Direction face){
        l=next;h.pos=nearest(findRoom(int(l))->map,pos).point;
        h.path.clear();h.pose=0;h.facing=face;start(Free);
    }
    void step(Actor& h,L& l,Dialogue& d){step(h,l,d,lights.ceremony);}
    void step(Actor& h,L& l,Dialogue& d,isla::ScriptRandom& random){
        if(l==L::Church){
            lights.step(random);
            guestExit.step((phase==Ceremony&&d.empty())||phase==Objection);
        }
        if(finale.active()){
            finale.step(d,random);
            if(finale.stage>=Finale::Crash&&l!=L::LastYard){
                enter(h,l,L::LastYard,{297,106},Left);
            }
            return;
        }
        if(phase>=Escape&&phase<=Chase){escape(h,d);return;}
        if(!d.empty()&&phase!=Stop&&phase!=ApproachGuest&&!(phase==Free&&pending==459))return;
        ++tick;
        switch(phase){
        case Free:break;
        case Stop:
            h.pos.x=std::max(128,h.pos.x-5);
            if(tick==2)d.say(Voice::Player,lines.at("pier003A").front(),0,19);
            if(tick==22)d.say(Voice::Other,lines.at("pier004E").front(),7,17);
            if(tick==40){h.facing=Right;start(PierTalk);say(d,"pier006C",7);}
            return;
        case PierExit:
            if(tick==86){pierClear=true;start(Free);say(d,"pier03A1");}
            return;
        case ApproachGuest:
            if(!h.path.empty()){h.step(4,2);tick=0;return;}
            h.facing=Left;
            if(tick==2){d.clear();say(d,"guest003A",9);start(Invitation);}
            return;
        case StepAway:case StepBack:
            if(tick==1)h.walk(street::scene.map,phase==StepAway?Point{309,128}:street::approach116);
            h.step(4,2);
            if(h.path.empty()){
                if(phase==StepAway){say(d,"guest0382",9);start(StepBack);}
                else {h.facing=Left;say(d,"guest03AC",9);start(Skin);}
            }
            return;
        case StreetExit:
            if(tick==streetEnd){streetClear=true;start(Free);say(d,"free0075");}
            return;
        case Arch:
            if(tick>=22)enter(h,l,L::ReturnHigh,{750,128},Left);
            return;
        case ChurchEntry:
            // La salida de la calle alta (34 EX) restaura esta velocidad.
            walkInChurch(h);
            if(h.path.empty()){
                h.facing=Back;
                start(Ceremony);say(d,"church004A",1);
            }
            return;
        case Ceremony:
            if(tick>=ceremonyTimeout){say(d,"church0231",1);start(Objection);}
            return;
        case Objection:
            // LS 201 cede diez ciclos sin esperar que termine la marcha.
            if(tick==1){h.path={{145,110}};h.tick=0;}
            if(tick<=Clock::cycles(10)){walkInChurch(h);return;}
            // La entrada del primer plano queda fuera del área transitable.
            l=L::Altar;
            h.pos={140,160};h.path.clear();h.tick=0;h.facing=Back;
            groomPos={184,105};
            groomLeg.begin(groomPos,groomGoal);
            start(AltarEntry);
            return;
        case AltarEntry:{
            // LS 200 arranca ambas marchas tras el primer fotograma.
            if(tick==1)h.path.push_back(heroGoal);
            if(tick%Clock::cycles(1)==0&&groomPos!=groomGoal)
                groomPos=groomLeg.advance(groomPos);
            churchWalk.step(h);
            if(groomPos==groomGoal&&h.path.empty()){
                h.facing=Right;
                start(Challenge);say(d,"altar003E",9);
            }
            return;
        }
        case Unmask:
            if(tick>=52){
                revealed=true;start(Governor);
                say(d,"altar030D");say(d,"altar0327",9);say(d,"altar033A",1);
                say(d,"altar0355",9);say(d,"altar0367",10);say(d,"altar03EA",10);
            }
            return;
        case Governor:
            mutter.step();
            beginMutter();
            return;
        case Dress:
            if(tick==dressEnd){
                say(d,"altar0734");say(d,"altar0740",10);say(d,"altar078F");
                dressAge=dressEnd-dressDown;
                running=false;afterExit=0;
                start(Escape);
            }
            return;
        case Ending:start(Free);finale.begin();return;
        default:return;
        }
        if(l==L::Altar)return;
        h.step(4,2);
        if(l==L::ReturnStreet&&!streetClear&&((h.pos.x<299&&h.pos.y>120)||(pending==116&&h.path.empty()))){
            // LS 212 cancela la frase al cruzar el límite, incluso con la botella.
            bool direct=pending==116&&sprayGuest&&h.pos==street::approach116;
            sprayGuest=false;
            h.path.clear();h.facing=Left;d.clear();
            if(direct){start(StreetExit);return;}
            h.walk(street::scene.map,street::approach116);
            start(ApproachGuest);say(d,"guest0013",9);return;
        }
        if(!h.path.empty()||!pending)return;
        int id=pending;pending=0;
        if(id==862){
            pending=863;
            RootReturn::page(d,"left000D",0,Screen::fixedSpeechWidth(130));
            return;
        }
        if(id==863){
            if(!pierClear){start(Stop);h.facing=Left;}
            else {
                // OC 863 entra por el arco 458 sin dar otra orden de marcha.
                enter(h,l,L::ReturnStreet,{437,108},Front);
            }
        }else if(id==458){
            // La vuelta por el arco se interrumpe con doSentence(10,459,0).
            say(d,"back0021");
            pending=459;order=Verb::Walk;h.walk(street::scene.map,street::approach459);
        }
        else if(id==452)say(d,"shop0047");
        else if(id==459){streetClear=true;start(Arch);}
        else if(id==447){
            h.facing=Back;
            if(order==Verb::Close)door=false;
            else if(order==Verb::Open)door=true;
            else if(order==Verb::Walk&&door){
                enter(h,l,L::Church,church::approach819,Right);
                h.walk(church::scene.map,{145,142});start(ChurchEntry);
            }
        }else {
            say(d,id==441?"alley0030":id==442||id==445?"away002C":"wrong0064");
            pending=447;order=Verb::Walk;h.walk(high::scene.map,high::approach447);
        }
    }
    int ghostX()const{return phase==Stop?std::max(210,345-4*tick):210;}
    bool murmuring(const Dialogue& d)const{
        return phase==Governor&&d.empty()&&!mutter.empty()&&!mutter.current().text.empty();
    }
    void drawSpeech(Screen& s,const Actor& h,L l,const Dialogue& d)const{
        if(murmuring(d))s.actorSpeech(mutter.current().text,groomGoal,11);
        if(d.empty())return;
        auto& page=d.current();
        // LS 205 fija la frase de la izquierda antes de redirigir a 863.
        if(l==L::ReturnDock&&phase==Free&&pending==863){
            s.fixedSpeech(page.text,130,50,15);
            return;
        }
        switch(page.pose){
        // El sacerdote habla fuera de plano. LS 201 y LS 200 dan las dos posiciones.
        case 1:s.fixedSpeech(page.text,l==L::Altar?160:159,l==L::Altar?20:40,2);break;
        case 7:s.actorSpeech(page.text,{ghostX(),121},11);break;
        case 9:s.actorSpeech(page.text,l==L::Altar?groomGoal:Point{240,128},11);break;
        case 10:s.actorSpeech(page.text,{220,124},13);break;
        default:s.actorSpeech(page.text,h.pos,15);break;
        }
    }
    void draw(Screen& s,const Actor& h,L l,const Dialogue& d,const Actions& actions,int clock)const{
        if(finale.active()){finale.draw(s,actions,d,clock);return;}
        auto& r=*findRoom(int(l));
        s.camera=std::clamp(h.pos.x-160,0,r.background.width-320);
        s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        int who=d.empty()?-1:d.current().pose;
        if(l==L::ReturnDock){
            if(pierClear||(phase==PierExit&&tick>=69))s.tile(pier::stain,{208,120},0);
            if(phase==Stop||phase==PierTalk||phase==PierExit){
                int x=ghostX();
                int pose=0;
                if(phase==PierExit&&tick>=44){
                    pose=tick<69?6:tick==69?7:8;
                    x+=std::max(0,tick-69)*16;
                }
                Actor{pierGhost,{x,121},pose==8?Right:Left,{},clock,pose}.render(s,0,255,false,who==7);
            }
        }else if(l==L::ReturnStreet&&!streetClear&&(phase!=StreetExit||tick<guestGone)){
            streetVisitor(clock).render(s,0,255,false,who==9);
        }else if(l==L::ReturnHigh&&door)s.tile(high::img447,{528,80},0);
        else if(l==L::Church){
            auto tile=[&](int id){auto& [pic,p]=church::layers.at(id);s.tile(pic,p,0);};
            lights.draw(s);
            tile(973);tile(974);
            auto distant=[&](const Costume& suit,Point pos,Direction face){
                auto& area=r.map.areas.at(nearest(r.map,pos).area);
                Actor{suit,pos,face,{},clock}.render(s,0,r.actorScale(area,pos.y),area.depth);
            };
            distant(bride,{147,101},Front);
            distant(groom,{172,101},distantGroom());
        }else if(l==L::Altar){
            if((phase==Dress&&tick>=dressDown)||phase>=Escape)s.tile(altar::img967,{112,88},0);
            if(phase==Escape&&running){
                if(!leaving.steps.empty())leaving.draw(s,bride,10);
            }else if(phase!=Free&&phase<Pursuit){
                int pose=phase==Escape?9:0,age=phase==Escape?5*(dressAge/Clock::cycles(1)):tick;
                if(phase==Dress)for(auto [first,action]:dressPoses)if(tick>=first){
                    pose=action;
                    age=5*((tick-first)/Clock::cycles(1));
                }
                Actor{bride,{140,105},Front,{},age,pose}.render(s,0,255,false);
            }
            bool present=revealed&&phase!=Free&&phase<Ending;
            if(phase==AltarEntry){
                if(!tick)Actor{groom,groomPos,Front,{}}.render(s,0,255,false);
                else approachingGroom().render(s,0,255,false);
            }else{
                // LS 201 gira al novio hacia Guybrush hasta la respuesta de 05BD o 0653.
                bool listening=who==0&&(phase==Dress||(phase==Governor&&(askedEscape||askedMarriage)));
                Actor{groom,groomGoal,present&&!listening?Right:Left,{},clock}.render(s,0,255,false,who==9||murmuring(d));
            }
            if(phase==Chase){
                if(!leaving.steps.empty())leaving.draw(s,governor);
            }else if(present){
                Actor{governor,{220,124},phase==Escape&&running?Right:Left,{},clock}.render(s,0,255,false,who==10);
            }
            else if(phase==Unmask&&tick)Actor{reveal,{220,124},Left,{},tick,tick<14?6:tick<26?3:tick<40?8:7}.render(s,0,255,false);
        }
        int scale=r.actorScale(r.map.areas.at(nearest(r.map,h.pos).area),h.pos.y);
        if(phase==Arch)scale=std::max(1,85-4*tick);
        if(phase==StreetExit&&tick){
            streetHero(h).render(s,0,scale,false);
        }else if(phase==PierExit&&tick){
            int pose=tick<11?6:tick<26?7:tick<34?8:tick<38?9:tick<56?10:tick<72?8:11;
            h.render(s,0,scale,false,false,&bottleHero,pose);
        }else h.render(s,0,scale,false,who==0);
        if(l==L::Church)guestExit.draw(s);
        drawSpeech(s,h,l,d);
        if(!d.empty())return;
        if(phase==Free&&l!=L::Altar)actions.draw(s,hit(l,{actions.cursor.x+s.camera,actions.cursor.y}));
        else for(auto& c:choices(s)){
            int y=c.y;
            if(phase!=Governor)s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
            int ink=overChoice(c,s,actions.cursor)?14:phase==Governor?2:11;
            for(auto& row:c.rows){s.label(row,{phase==Governor?0:12,y},ink);y+=c.rowHeight;}
        }
    }
};
}
