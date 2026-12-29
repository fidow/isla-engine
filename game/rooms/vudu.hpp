#pragma once
#include <optional>
#include "game/dialogues/espera.hpp"
#include "game/objects/puerta.hpp"
#include "game/rooms/pueblo.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout {
struct BranchDialogue {
    using Book=std::map<std::string,std::vector<std::u32string>>;
    const Book& book;
    Dialogue pages;
    std::vector<std::string> menu;
    explicit BranchDialogue(const Book& text):book(text){}
    void say(const std::string& key,bool player=false){
        for(auto& text:book.at(key))pages.say(player?Voice::Player:Voice::Other,text);
    }
    void tell(std::initializer_list<const char*> keys){
        for(auto key:keys)say(key);
    }
    bool speaking()const{return !pages.empty();}
    bool active()const{return speaking()||!menu.empty();}
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> out;
        if(!speaking())for(auto& key:menu)out.push_back(book.at(key).front());
        return out;
    }
    std::string pick(int n){
        if(speaking()||n<0||n>=int(menu.size()))return {};
        auto key=menu[n];menu.clear();say(key,true);return key;
    }
    void wrapCurrent(const Screen& s,const Actor& hero,const Actor& npc){
        if(!speaking())return;
        auto at=pages.current().voice==Voice::Player?hero.pos:npc.pos;
        pages.wrapCurrent(s.voiceFont,s.actorSpeechWidth(at));
    }
    void speech(Screen& s,const Actor& hero,const Actor& npc,int color)const{
        if(!speaking())return;
        bool player=pages.current().voice==Voice::Player;
        auto at=player?hero.pos:npc.pos;
        s.actorSpeech(pages.current().text,at,player?15:color);
    }
};
namespace fortune {
struct Shop:BranchDialogue {
    // LS 200 espera dos cesiones para la cámara y delay(60) para la música.
    static constexpr int cameraWait=6,themeWait=isla::ScriptClock::delay(60);
    int musicDelay=cameraWait+themeWait,streetClose=0;
    bool entering=false;
    InteriorDoor door;
    bool locked()const{return returning||door.active()||(entering&&musicDelay>themeWait);}
    // LS 201 inicia LS 202 sólo cuando la adivina está en la tienda.
    static constexpr int poseTime=isla::ScriptClock::delay(300);
    int poseAge=-1;
    bool visited=false;
    ReplyWait reply;
    void startIdle(isla::ScriptRandom& draw){
        if(vision)return;
        visited=true;poseAge=0;lady.pose=9;
        draw(1);
    }
    void enter(bool street,isla::ScriptRandom& draw){
        reply={};poseAge=-1;
        startIdle(draw);
        // LS 205 restablece estas elevaciones al entrar en la tienda.
        water.pos.y=124;light.pos.y=101;water.pose=6;
        waterAge=0;lightAge=-isla::ScriptClock::cycles(2);
        water.tick=light.tick=0;
        arms=armAge=0;lady.gesture={};
        inside=false;
        entering=street;
        musicDelay=cameraWait+themeWait;
        streetClose=0;
    }
    void leave(){
        // EX detiene el tema. EN de la calle espera antes de cerrar 452 y 381.
        reply={};poseAge=-1;
        entering=false;
        musicDelay=cameraWait+themeWait;
        streetClose=themeWait;
    }
    Shop():BranchDialogue(lines){}
    Actor lady{seer,{360,100},Front};
    Actor water{pool,{327,124},Front,{},0,6};
    Actor light{glow,{334,101},Front,{},0,6};
    bool chicken=false,identified=false,inside=false,met=false;
    bool introduced=false,askedPrice=false,askedPalm=false,refused=false,curious=false;
    int vision=0;
    bool trials=false,crew=false;
    void topics(){
        if(!introduced)menu.push_back("intro");
        if(chicken&&!askedPrice)menu.push_back("cost");
        if(!askedPalm)menu.push_back("palm");
        if(refused)menu.push_back("changed");
        if(curious)menu.push_back("voyage");
        menu.push_back("leave");
    }
    void start(bool done,bool helpers){
        trials=done;crew=helpers;
        if(vision==2){pause(30);say("gone",true);pause(30);return;}
        if(vision==1){menu={"hello","back","leaveAgain"};return;}
        say(met?"again":"welcome");met=true;topics();
    }
    // LS 210 espera a LS 203/204 y a los destellos de LS 207/208.
    // En las visitas de auditoria_vga_pueblo.py, LS 203/204 y el verde
    // ocupan el hueco 1 antes del padre (3). El azul lo sigue (4 o 5).
    using Clock=isla::ScriptClock;
    enum Effect { None, Return, Rise, Sink, Vanish, Pause };
    enum class Escape { First, BeforeHelp, AfterHelp, Done };
    Escape overrideAt=Escape::Done;
    static constexpr int movement=Clock::cycles(24),descent=Clock::cycles(25);
    static constexpr int flashLength=Clock::cycles(4),greenWait=Clock::cycles(4);
    static constexpr int reappear=Clock::delay(120)+greenWait;
    bool predicting=false,visible=false,returning=false;
    int riseAge=movement,lightStart=101,flashAge=flashLength;
    bool green=false;
    // El traje 15 actualiza los brazos, el torso y la boca por separado.
    // LS 202 puede mover el torso mientras LS 210 anima las otras capas.
    int arms=0,armAge=0,waterAge=0,lightAge=0;
    void costumeStep(){
        const auto* page=speaking()?&pages.current():nullptr;
        const bool talking=page&&!page->text.empty()&&page->voice==Voice::Other;
        const bool first=page&&page->initial==page->duration;
        if(talking&&(first||lady.gesture.action!=4))lady.gesture.start(true);
        else if(!talking&&lady.gesture.action==4)lady.gesture.start(false);
        else ++lady.gesture.steps;
        if(first&&page->pose>0){arms=page->pose;armAge=0;}
        else if(arms)++armAge;
        lady.pose=poseAge<poseTime?9:8;
        lady.tick=5*(std::max(0,poseAge)%poseTime/Clock::cycles(1));
        if(!inside)waterAge=0;
        else ++waterAge;
        ++lightAge;
    }
    std::array<Color,256> tinted{};
    Effect effect()const{return speaking()?Effect(pages.current().cue):None;}
    void sequence(Effect e,int ticks,int pose=0){pages.say(Voice::Other,U"",pose,ticks,e);}
    void pause(int units,int pose=0){sequence(Pause,Clock::delay(units),pose);}
    void seerLine(const char* key,int pose){
        for(const auto& text:book.at(key))pages.say(Voice::Other,text,pose);
    }
    void disappear(bool last){
        // LS 204 espera a que termine el ascenso incluso con Escape.
        sequence(Sink,descent+movement-riseAge);
        sequence(Vanish,greenWait+Clock::delay(30));
        if(!last){
            // 0C11 imprime sin WaitForMessage. delay(180) incluye la frase.
            auto& line=book.at("horror").front();
            int duration=std::min(Clock::delay(180),isla::TextSpeed::ticks(int(line.size())));
            pages.say(Voice::Player,line,0,duration);
            if(duration<Clock::delay(180))sequence(Pause,Clock::delay(180)-duration);
        }
        vision=last?2:1;
    }
    void finishVision(){
        returning=predicting;
        predicting=visible=false;
        overrideAt=Escape::Done;
        riseAge=movement;flashAge=flashLength;
    }
    void skip(){
        if(!speaking()){menu.clear();return;}
        pages.clear();
        // 08D4 desvía a la primera despedida incluso con las tres pruebas.
        // 0DB2 salta al cierre final. 0DE1, tras «¡Socorro!», conserva a la vidente.
        auto target=overrideAt;
        overrideAt=Escape::Done;
        if(target==Escape::AfterHelp){
            vision=0;
            say("tired");
        }else if(target==Escape::First||target==Escape::BeforeHelp){
            disappear(target==Escape::BeforeHelp);
        }else finishVision();
    }
    int motionFrame()const{
        if(riseAge<movement)return riseAge/Clock::cycles(1);
        if(effect()!=Sink)return -1;
        auto& page=pages.current();
        int start=std::max(Clock::cycles(1),page.initial-descent);
        int age=page.initial-page.duration;
        return age<start?-1:(age-start)/Clock::cycles(1);
    }
    void animateVision(){
        if(!speaking()){finishVision();return;}
        auto& page=pages.current();
        int elapsed=page.initial-page.duration;
        auto e=effect();
        if(riseAge<movement)++riseAge;
        if(e==Rise&&!elapsed){riseAge=0;lightStart=light.pos.y;waterAge=0;}
        // Las elevaciones son absolutas para 4 y relativas para 12.
        // Un salto antes del ascenso también hace bajar el resplandor.
        int progress=motionFrame();
        if(riseAge<movement){
            water.pos.y=124-std::min(19,progress);
            light.pos.y=lightStart-std::min(20,progress+1);
            water.pose=7;
        }else if(progress>=0){
            if(elapsed==std::max(Clock::cycles(1),page.initial-descent))lightStart=light.pos.y;
            water.pos.y=105+std::min(19,progress);
            light.pos.y=lightStart+std::min(20,progress+1);
            if(progress>=20&&water.pose!=6){water.pose=6;waterAge=0;}
        }
        // LS 207/208 conservan el destello en curso al saltar de página.
        if(flashAge<flashLength)++flashAge;
        if(e==Rise||e==Sink){
            int wait=e==Sink?page.initial-descent:0;
            int second=wait>0&&wait<=Clock::cycles(6)?14:15;
            if(elapsed==Clock::cycles(6)||elapsed==Clock::cycles(second)){
                green=false;flashAge=0;
            }
        }else if(e==Return||e==Vanish){
            int offset=elapsed-(e==Return?Clock::delay(120):0);
            if(!offset){green=true;flashAge=0;}
            visible=e==Return?offset>=Clock::cycles(2):offset<Clock::cycles(2);
        }
        if(page.pose==-1)overrideAt=Escape::AfterHelp;
    }
    const Color* palette(const Color* original){
        // LS 207/208/209. El índice cero conserva su propia secuencia.
        constexpr int blue[][2]={{1,0},{9,1},{3,9},{1,0}};
        constexpr int emerald[][2]={{2,0},{10,2},{15,10},{2,0}};
        if(flashAge>=flashLength)return original;
        int frame=flashAge/Clock::cycles(1);
        const auto& pair=green?emerald[frame]:blue[frame];
        tinted.fill(original[pair[0]]);
        tinted[0]=original[pair[1]];
        return tinted.data();
    }
    void predict(bool first){
        predicting=true;visible=first;
        riseAge=movement;flashAge=flashLength;
        overrideAt=first?Escape::First:Escape::BeforeHelp;
        curious=refused=false;
        if(first){
            pause(60);say("vision");sequence(Rise,movement,7);seerLine("trip",11);seerLine("captain",6);
            say("good",true);say("seeMore");pause(60);say("what",true);
            pause(30);pause(30,7);say("monkey");say("wow",true);pause(30,10);say("inside");say("gross",true);
            say("waitAgain");pause(60);say("clear");sequence(Pause,Clock::cycles(10),7);
            tell({"stages","lessons"});say("which",true);
            if(!trials){say("stop");pause(30);say("return");disappear(false);return;}
        }else{
            sequence(Return,reappear);say("help",true);seerLine("returned",-1);
            // LS 210 en 0E0C imprime sin esperar. La respuesta en 0E78
            // o 0EB0 sustituye ese texto antes de presentar la pantalla.
            say(crew?"friendsReady":"friendsNeeded");sequence(Rise,movement,7);say("flash",true);say("quiet");
        }
        pause(20);say("second");pause(60);say("must");pause(60);say("mustWhat",true);
        seerLine("island",6);say("find");pause(30);tell({"hides","only"});
        say("whatNow",true);say("root");say("right",true);seerLine("more",7);pause(120);say("tell",true);
        say("cannibals");say("great",true);say("go");say("care",true);say("careWho");pause(60);say("haunt");
        disappear(true);
    }
    void choose(int index){
        auto key=pick(index);
        if(!key.empty())reply={};
        if(key.empty()||key=="leaveAgain")return;
        if(key=="hello"||key=="back"){
            if(trials)predict(false);
            else{pause(60);say("nobody",true);pause(60);}
            return;
        }
        if(key=="leave"){say("tired");return;}
        if(key=="intro"){introduced=true;say("wait");pause(30);say("surname");menu={"amazing","luck"};return;}
        if(key=="amazing")say("tricks");
        if(key=="luck"){curious=true;say("friends",true);say("mind");}
        if(key=="cost"){askedPrice=true;say("chickenPrice");pause(30);say("keep");say("why",true);say("no");}
        if(key=="palm"){askedPalm=true;say("ready");menu={"yes","refuse"};return;}
        if(key=="refuse"){refused=true;say("fine");}
        if(key=="voyage"){
            curious=false;say("journey",true);
            if(refused){tell({"thought","sure"});menu={"yes","refuse"};return;}
        }
        if(key=="yes"||key=="changed"||key=="voyage"){
            if(key=="changed")say("see");
            predict(true);return;
        }
        topics();
    }
    void inspect(){identified=true;say("inspect",true);}
    void interact(int id,Verb verb){
        using enum Verb;
        if(id==391&&verb==Take){chicken=true;say("take",true);return;}
        if(id==391&&verb==Look){inspect();return;}
        if(id==382&&verb==Take){say("ritual",true);return;}
        if(id==389&&verb==Use){say("sleep",true);return;}
        if(verb==Open&&(id==385||id==386||id==387)){say(id==386?"bites":"snakes",true);return;}
        if(id==395){say("fear",true);return;}
        if(verb==Walk)return;
        if(verb!=Look){say(id==383?"salmonella":"touch",true);return;}
        constexpr const char* names[]={"hens","chickens","atlas","baskets","basket","otherBaskets","jars","sofa","trunk","inspect","bones","cup"};
        if(id>=382&&id<=393)say(names[id-382],true);
        if(id==388)say("knuckles",true);
    }
    const Hotspot* hit(Point p)const{
        for(auto& obj:scene.objects){
            if(obj.id==394||obj.name.empty()||!obj.contains(p))continue;
            if(obj.id==391){
                if(chicken)continue;
                if(identified){
                    static const Hotspot rubber=[](Hotspot h){h.name=lines.at("rubber").front();return h;}(obj);
                    return &rubber;
                }
            }
            return &obj;
        }
        return nullptr;
    }
    void step(Screen& screen,Actor& hero,bool done,bool helpers,bool busy,isla::ScriptRandom& draw){
        if(poseAge<0)startIdle(draw);
        else{
            poseAge=(poseAge+1)%(2*poseTime);
            if(poseAge%poseTime==0)draw(1);
        }
        wrapCurrent(screen,hero,lady);
        pages.step();
        costumeStep();
        bool ending=predicting&&!speaking();
        if(predicting)animateVision();
        water.tick=5*(waterAge/Clock::cycles(1));
        light.tick=5*(std::max(0,lightAge)/Clock::cycles(1));
        if(returning){
            // Fin común de LS 210. Recuperar el control al llegar junto al expositor.
            if(ending||inside){hero.walk(scene.map,{200,107});inside=false;}
            if(hero.path.empty())returning=false;
        }
        int zone=nearest(scene.map,hero.pos).area;
        if(!busy&&!returning&&!active()){
            if(zone>4&&!inside){inside=true;start(done,helpers);}
            if(zone<4)inside=false;
        }
        // Los cuatro menús de LS 210 esperan Var[193] con un sorteo por ciclo.
        if(!speaking()&&!menu.empty())reply.step(draw);
        else reply={};
        screen.camera+=std::clamp((inside?176:0)-screen.camera,-5,5);
    }
    void draw(Screen& s,bool open)const{
        auto drawTile=[&](int id){Town::tile(s,scene,tiles,id);};
        if(open)drawTile(381);
        // El pollo está en el fondo. El objeto 391 contiene la mesa vacía.
        if(chicken)drawTile(391);
        if(!vision||(predicting&&visible&&speaking()))
            lady.render(s,0,255,0,false,nullptr,arms,0,Actor::OverlayTime::script(armAge));
        light.render(s,0,255,false);
        if(inside){
            if(motionFrame()>=0&&motionFrame()<20)drawTile(400);
            water.render(s,0,255,false);
            if(s.camera==176){drawTile(398);drawTile(399);}
        }else if(!s.camera)drawTile(397);
    }
};
}
}
