#pragma once
#include "engine/core/random.hpp"
#include "game/cinematics/desenlace.hpp"

namespace lookout::departure {
// LF 78, LS 200. Las ocho posiciones conservan el último dibujo elegido.
struct ChurchLights {
    unsigned seed=7819;
    unsigned flames=0;
    void step(){
        for(int i=0;i<8;++i){
            unsigned tile=isla::drawSeeded(seed,17);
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
    int age=-1;
    bool visible()const{return age>=0&&pos!=church::approach819;}
    void step(bool ready){
        if(age<0){if(ready)age=0;return;}
        if(!visible())return;
        Actor guest{pierGhost,pos,Left,{church::approach819}};
        guest.step(16,4);
        pos=guest.pos;
        ++age;
    }
    void draw(Screen& s)const{
        if(!visible())return;
        auto& room=church::scene;
        auto& area=room.map.areas.at(nearest(room.map,pos).area);
        // La pose 8 sustituye el cuerpo entero. Las demás capas solo cuentan ciclos.
        auto& frames=pierGhost.actions.at(8*4+Left).front().frames;
        if(frames.empty())return;
        int cell=frames[(age/5)%frames.size()];
        if(cell>=0)s.draw(pierGhost.atlas,pierGhost.cells.at(cell),pos,true,room.actorScale(area,pos.y),0,area.depth);
    }
};
// Parte IV. Las dos calles reutilizan los fondos de la primera visita.
struct Wedding {
    using L=Location;
    enum Phase { Free, Stop, PierTalk, PierExit, ApproachGuest, Invitation, Proof, StepAway, StepBack, Skin, VoiceTest, Smell, Cap,
                 StreetExit, Arch, ChurchEntry, Ceremony, Objection, AltarEntry, Challenge, Unmask, Governor, Dress, Escape, Pursuit, Ending };
    Phase phase=Free;
    Finale finale;
    ChurchLights lights;
    ChurchExit guestExit;
    Point groomPos{184,105};
    static constexpr Point groomGoal{178,132};
    static constexpr Point heroGoal{110,132};
    Actor approachingGroom()const{
        Actor actor{groom,groomPos,Front,{},tick};
        if(groomPos!=groomGoal)actor.path.push_back(groomGoal);
        else actor.facing=Left;
        return actor;
    }
    bool pierClear=false,streetClear=false,door=false,revealed=false;
    bool askedEscape=false,askedMarriage=false;
    int tick=0,pending=0;
    Verb order=Verb::Walk;
    bool sprayGuest=false;
    static constexpr std::pair<int,int> streetPoses[]={{1,6},{12,7},{27,8},{35,9},{39,10},{54,8},{69,11}};
    bool busy()const{return phase!=Free||pending!=0||(finale.active()&&!finale.resting());}
    void start(Phase p){if(p==Ceremony)guestExit={};phase=p;tick=0;pending=0;}
    static void say(Dialogue& d,const char* key,int actor=0){RootReturn::page(d,key,actor);}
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
        case Governor:
            if(askedEscape)return list({askedMarriage?"altar0510":"altar04B5"});
            return list({"altar0461",askedMarriage?"altar0510":"altar04B5"});
        default:return {};
        }
    }
    void choose(int i,Dialogue& d){
        if(!d.empty())return;
        auto choices=options();
        if(i<0||i>=int(choices.size()))return;
        d.say(Voice::Player,choices[i]);
        switch(phase){
        case PierTalk:{
            constexpr const char* reply[]={"pier0211","pier0261","pier02A3","pier02EC"};
            say(d,reply[i],7);start(PierExit);return;
        }
        case Governor:
            if(!askedEscape&&i==0){
                askedEscape=true;say(d,"altar05C1",10);say(d,"altar05F1",9);say(d,"altar05FC",10);
            }else if(!askedMarriage){
                askedMarriage=true;say(d,"altar0657",9);say(d,"altar066D",10);
            }else start(Dress);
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
        else if(phase==Dress||phase==Escape||phase==Pursuit){
            hero.pos={136,132};hero.facing=Right;start(Ending);say(d,"altar08B0",9);
        }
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
        order=right&&pending==447&&!door?Verb::Open:actions.selected;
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
    void step(Actor& h,L& l,Dialogue& d){
        if(l==L::Church){
            lights.step();
            guestExit.step((phase==Ceremony&&d.empty())||phase==Objection);
        }
        if(finale.active()){
            finale.step(d);
            if(finale.stage>=Finale::Crash&&l!=L::LastYard){
                enter(h,l,L::LastYard,{297,106},Left);
            }
            return;
        }
        if(!d.empty()&&phase!=Stop&&phase!=ApproachGuest)return;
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
            if(tick==75){streetClear=true;start(Free);say(d,"free0075");}
            return;
        case Arch:
            if(tick>=22)enter(h,l,L::ReturnHigh,{750,128},Left);
            return;
        case ChurchEntry:
            // La salida de la calle alta (34 EX) restaura esta velocidad.
            h.step(8,2);
            if(h.path.empty()){
                h.facing=Back;
                start(Ceremony);say(d,"church004A",1);
            }
            return;
        case Ceremony:
            if(tick>=300){say(d,"church0231",1);start(Objection);}
            return;
        case Objection:
            // LS 201 cede diez ciclos sin esperar que termine la marcha.
            if(tick==1){h.path={{145,110}};h.tick=0;}
            if(tick<=10){h.step(8,2);return;}
            // La entrada del primer plano queda fuera del área transitable.
            l=L::Altar;
            h.pos={140,160};h.path.clear();h.tick=0;h.facing=Back;
            groomPos={184,105};
            start(AltarEntry);
            return;
        case AltarEntry:{
            // LS 200 arranca ambas marchas tras el primer fotograma.
            if(tick==1)h.path.push_back(heroGoal);
            auto partner=approachingGroom();
            partner.step(4,2);
            groomPos=partner.pos;
            h.step(8,2);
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
        case Dress:
            if(tick==114){
                say(d,"altar0734");say(d,"altar0740",10);say(d,"altar078F");
                start(Escape);
            }
            return;
        case Escape:
            if(tick>30&&tick<=44){h.pos={100,std::max(105,132-(tick-30)*2)};h.facing=Back;}
            if(tick==90){
                h.pos={136,132};h.facing=Right;
                say(d,"altar07DC");say(d,"altar07F3",10);start(Pursuit);
            }
            return;
        case Pursuit:
            if(tick==32){say(d,"altar085C");say(d,"altar08B0",9);start(Ending);}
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
            h.path.clear();h.facing=Left;
            if(direct){start(StreetExit);return;}
            h.walk(street::scene.map,street::approach116);
            start(ApproachGuest);say(d,"guest0013",9);return;
        }
        if(!h.path.empty()||!pending)return;
        int id=pending;pending=0;
        if(id==862){say(d,"left000D");pending=863;return;}
        if(id==863){
            if(!pierClear){start(Stop);h.facing=Left;}
            else {
                enter(h,l,L::ReturnStreet,{437,107},Left);
                h.walk(street::scene.map,{413,131});
            }
        }else if(id==458)say(d,"back0021");
        else if(id==452)say(d,"shop0047");
        else if(id==459){streetClear=true;start(Arch);}
        else if(id==447){
            if(order==Verb::Close)door=false;
            else if(order==Verb::Open||(!door&&order==Verb::Walk))door=true;
            else if(order==Verb::Walk){
                enter(h,l,L::Church,church::approach819,Right);
                h.walk(church::scene.map,{145,142});start(ChurchEntry);
            }
        }else {
            say(d,id==442||id==445?"away002C":"wrong0064");
            pending=447;order=Verb::Walk;h.walk(high::scene.map,high::approach447);
        }
    }
    void draw(Screen& s,const Actor& h,L l,const Dialogue& d,const Actions& actions,int clock)const{
        if(finale.active()){finale.draw(s,actions,d,clock);return;}
        auto& r=*findRoom(int(l));
        s.camera=std::clamp(h.pos.x-160,0,r.background.width-320);
        s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        int who=d.empty()?-1:d.current().pose;
        Point speaker=h.pos;
        int color=15;
        if(l==L::ReturnDock){
            if(pierClear||(phase==PierExit&&tick>=69))s.tile(pier::stain,{208,120},0);
            if(phase==Stop||phase==PierTalk||phase==PierExit){
                int x=phase==Stop?std::max(210,345-4*tick):210;
                int pose=0;
                if(phase==PierExit&&tick>=44){
                    pose=tick<69?6:tick==69?7:8;
                    x+=std::max(0,tick-69)*16;
                }
                Actor{pierGhost,{x,121},pose==8?Right:Left,{},clock,pose}.render(s,0,255,false,who==7);
                if(who==7){speaker={x,121};color=11;}
            }
        }else if(l==L::ReturnStreet&&!streetClear&&(phase!=StreetExit||tick<54)){
            bool sprayed=phase==StreetExit&&tick>=45;
            Actor{weddingGuest,{240,128},Right,{},sprayed?5*(tick-45):clock,sprayed?6:0}.render(s,0,255,false,who==9);
            if(who==9){speaker={240,128};color=11;}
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
            distant(groom,{172,101},phase==Objection&&tick>0?Front:Back);
        }else if(l==L::Altar){
            if(phase!=Free&&phase<Pursuit){
                int pose=phase==Dress&&tick?(tick<18?6:tick<76?7:tick<89?8:9):phase==Escape?9:0;
                int dx=phase==Escape?12*std::max(0,tick-44):0;
                Actor{bride,{140+dx,105},dx?Right:Front,{},tick,dx?10:pose}.render(s,0,255,false);
            }
            bool present=revealed&&phase!=Free&&phase<Ending;
            if(phase==AltarEntry){
                if(!tick)Actor{groom,groomPos,Front,{}}.render(s,0,255,false);
                else approachingGroom().render(s,0,255,false);
            }else Actor{groom,groomGoal,present?Right:Left,{},clock}.render(s,0,255,false,who==9);
            if(present){
                int dx=phase==Pursuit?tick*4:0;
                Actor{governor,{220+dx,124-dx/6},dx?Right:Left,{},clock}.render(s,0,255,false,who==10);
            }
            else if(phase==Unmask&&tick)Actor{reveal,{220,124},Left,{},tick,tick<14?6:tick<26?3:tick<40?8:7}.render(s,0,255,false);
            if(who==9||who==10){speaker=who==9?Point{178,132}:Point{220,124};color=who==9?11:13;}
        }
        int scale=r.actorScale(r.map.areas.at(nearest(r.map,h.pos).area),h.pos.y);
        if(phase==Arch)scale=std::max(1,85-4*tick);
        if(phase==StreetExit&&tick){
            // LS 213. Cada cambio de postura inicia su propia pista del traje 101.
            auto spraying=h;
            for(auto [first,pose]:streetPoses)if(tick>=first){
                spraying.pose=pose;spraying.tick=5*(tick-first);
            }
            spraying.render(s,0,scale,false,false,&bottleHero,spraying.pose);
        }else if(phase==PierExit&&tick){
            int pose=tick<11?6:tick<26?7:tick<34?8:tick<38?9:tick<56?10:tick<72?8:11;
            h.render(s,0,scale,false,false,&bottleHero,pose);
        }else h.render(s,0,scale,false,who==0);
        if(l==L::Church)guestExit.draw(s);
        if(who==1)s.speech(d.current().text,159,40,2);
        else if(!d.empty())s.speech(d.current().text,speaker.x-s.camera,speaker.y-54,color);
        else if(phase==Free&&l!=L::Altar)actions.draw(s,hit(l,{actions.cursor.x+s.camera,actions.cursor.y}));
        else for(auto& c:layoutChoices(s,options())){
            int y=c.y;s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
            for(auto& row:c.rows){s.label(row,{12,y},c.contains(actions.cursor.y)?14:11);y+=9;}
        }
    }
};
}
