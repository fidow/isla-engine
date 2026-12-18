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
    void speech(Screen& s,const Actor& hero,const Actor& npc,int color)const{
        if(!speaking())return;
        bool player=pages.current().voice==Voice::Player;
        auto at=player?hero.pos:npc.pos;
        s.speech(pages.current().text,at.x-s.camera,at.y-53,player?15:color);
    }
};
namespace fortune {
struct Shop:BranchDialogue {
    // LS 200 espera dos cesiones para la cámara y delay(60) para la música.
    static constexpr int cameraWait=6,themeWait=30;
    int musicDelay=cameraWait+themeWait,streetClose=0;
    bool entering=false;
    InteriorDoor door;
    bool locked()const{return door.active()||(entering&&musicDelay>themeWait);}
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
        if(vision==2){say("gone",true);return;}
        if(vision==1){menu={"hello","back","leaveAgain"};return;}
        say(met?"again":"welcome");met=true;topics();
    }
    // LS 210 coordina el diálogo con el ascenso y descenso de LS 203/204.
    enum Effect { None, Return, Rise, Sink, Vanish };
    static constexpr int movement=24, flashLength=4;
    bool predicting=false,visible=false;
    std::array<Color,256> tinted{};
    Effect effect()const{return speaking()?Effect(pages.current().cue):None;}
    void sequence(Effect e,int ticks){pages.say(Voice::Other,U"",0,ticks,e);}
    void disappear(){
        sequence(Sink,movement);
        sequence(Vanish,flashLength+15);
    }
    void finishVision(){
        predicting=visible=false;
        water.pos.y=124;light.pos.y=101;water.pose=6;
    }
    void skip(){
        if(speaking()){pages.clear();finishVision();}
        else menu.clear();
    }
    void animateVision(){
        if(!speaking()){finishVision();return;}
        int remaining=pages.current().duration;
        switch(effect()){
        case Return: visible=remaining<=2;break;
        case Vanish: visible=remaining>17;break;
        case Rise: case Sink:{
            int progress=std::min(19,movement-remaining);
            int height=effect()==Rise?progress:19-progress;
            water.pos.y=124-height;light.pos.y=101-height;
            water.pose=effect()==Sink&&progress==19?6:7;
            break;
        }
        default:break;
        }
    }
    const Color* palette(const Color* original){
        // LS 207/208/209. El índice cero conserva su propia secuencia.
        constexpr int blue[][2]={{1,0},{9,1},{3,9},{1,0}};
        constexpr int green[][2]={{2,0},{10,2},{15,10},{2,0}};
        auto e=effect();
        if(e==None)return original;
        int left=pages.current().duration;
        bool poolMotion=e==Rise||e==Sink;
        int frame=poolMotion?movement-left-6:(e==Return?flashLength:flashLength+15)-left;
        if(poolMotion&&frame>=8)frame-=8;
        if(frame<0||frame>=flashLength)return original;
        const auto& pair=poolMotion?blue[frame]:green[frame];
        tinted.fill(original[pair[0]]);
        tinted[0]=original[pair[1]];
        return tinted.data();
    }
    void predict(bool first){
        predicting=true;visible=first;
        curious=refused=false;
        if(first){
            say("vision");sequence(Rise,movement);tell({"trip","captain"});say("good",true);say("seeMore");say("what",true);
            say("monkey");say("wow",true);say("inside");say("gross",true);
            tell({"waitAgain","clear","stages","lessons"});say("which",true);
            if(!trials){tell({"stop","return"});disappear();say("horror",true);vision=1;return;}
        }else{
            sequence(Return,60+flashLength);say("help",true);say("returned");say("governor",true);
            say(crew?"friendsReady":"friendsNeeded");sequence(Rise,movement);say("flash",true);say("quiet");
        }
        tell({"second","must"});say("mustWhat",true);tell({"island","find","hides","only"});
        say("whatNow",true);say("root");say("right",true);say("more");say("tell",true);
        say("cannibals");say("great",true);say("go");say("care",true);tell({"careWho","haunt"});
        disappear();vision=2;
    }
    void choose(int index){
        auto key=pick(index);
        if(!key.empty())reply={};
        if(key.empty()||key=="leaveAgain")return;
        if(key=="hello"||key=="back"){if(trials)predict(false);else say("nobody",true);return;}
        if(key=="leave"){say("tired");return;}
        if(key=="intro"){introduced=true;tell({"wait","surname"});menu={"amazing","luck"};return;}
        if(key=="amazing")say("tricks");
        if(key=="luck"){curious=true;say("friends",true);say("mind");}
        if(key=="cost"){askedPrice=true;tell({"chickenPrice","keep"});say("why",true);say("no");}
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
    void step(Screen& screen,const Actor& hero,bool done,bool helpers,bool busy,isla::ScriptRandom& draw){
        if(poseAge<0)startIdle(draw);
        else{
            poseAge=(poseAge+1)%(2*poseTime);
            if(poseAge%poseTime==0)draw(1);
        }
        lady.step();water.step();light.step();
        lady.pose=speaking()&&pages.current().voice==Voice::Other?10:poseAge<poseTime?9:8;
        pages.step();
        if(predicting)animateVision();
        int zone=nearest(scene.map,hero.pos).area;
        if(!busy&&!active()){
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
        if(!vision||(predicting&&visible&&speaking()))lady.render(s,0,255,false);
        light.render(s,0,255,false);
        if(inside){
            if(water.pos.y<124&&water.pos.y>105)drawTile(400);
            water.render(s,0,255,false);
            if(s.camera==176){drawTile(398);drawTile(399);}
        }else if(!s.camera)drawTile(397);
    }
};
}
}
