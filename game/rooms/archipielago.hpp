#pragma once
#include "game/cinematics/mono.hpp"
#include "engine/navigation/grid.hpp"
#include "game/cinematics/estela.hpp"
#include "game/cinematics/arte_buitres.hpp"
#include "game/puzzles/charca.hpp"
#include "game/cinematics/cumbre.hpp"
#include "game/cinematics/lanzamiento.hpp"
#include "game/cinematics/catalejo.hpp"
#include "game/puzzles/explanada.hpp"
#include "game/puzzles/laberinto.hpp"
#include "game/dialogues/navegante.hpp"
#include "game/cinematics/fantasmas.hpp"
#include "game/puzzles/iman.hpp"
#include "game/cinematics/boda.hpp"
#include "game/cinematics/visita_herman.hpp"
#include "game/dialogues/respuestas.hpp"

namespace lookout::departure {
// Sala 16, OC 248/249 y LS 200. Las dos mitades comparten el eje.
struct TerraceArt {
    int angle=2,last=0,remaining=0;
    bool busy()const{return remaining!=0;}
    Verb preferred(int id)const{
        if(!last)return Verb::Look;
        return (id==248)==(last>0)?Verb::Push:Verb::Pull;
    }
    void turn(int id,Verb verb,Actor& hero){
        last=(id==248)==(verb==Verb::Push)?1:-1;
        remaining=isla::ScriptClock::cycles(3);
        hero.pose=10;hero.tick=0;
    }
    void step(Actor& hero,Dialogue& text){
        ++hero.tick;
        // Dos esperas antes de cambiar de posición y una antes de soltar.
        if(--remaining==isla::ScriptClock::cycles(1)){
            int next=angle+last;
            if(next>=1&&next<=7)angle=next;
            else CrackPuzzle::say(text,"terraceLimit");
        }
        if(!remaining){hero.pose=0;hero.tick=0;}
    }
    bool restore(int value,int direction){
        if(value<1||value>7||(direction!=-1&&direction!=1))return false;
        if((value==1&&direction>0)||(value==7&&direction<0))return false;
        angle=value;last=direction;
        return true;
    }
};

struct Atlas {
    TerraceArt art;
    using L=Location;
    enum Optic { Absent, Spyglass, Lens, GroundLens };
    Optic optic=Absent;
    Telescope telescope;
    bool hasOptic()const{return optic==Spyglass||optic==Lens;}
    // OC 843. Derivar el guion de la sala actual reproduce EN y EX sin
    // conservar el destino de la variable 242 al salir o cargar partida.
    enum class OpticRoute { Ordinary, Panorama, RiverSun };
    static OpticRoute opticRoute(L room){
        if(room==L::Summit||room==L::Terrace)return OpticRoute::Panorama;
        if(room==L::River)return OpticRoute::RiverSun;
        return OpticRoute::Ordinary;
    }
    void examineOptic(L room,Verb verb,Actor& hero,Dialogue& text){
        if(!hasOptic())return;
        if(optic==Spyglass&&(verb==Verb::Use||verb==Verb::Look)){
            if(opticRoute(room)==OpticRoute::Panorama){
                telescope.start(room,hero,text,peak.broken,water.flowing,art.angle,home.withHerman);
                return;
            }
            if(opticRoute(room)==OpticRoute::RiverSun){
                refusal(text,verb);
                return;
            }
        }
        inspectOptic(verb,text);
    }
    void useLens(L room,int target,Actor& hero,Dialogue& text){
        if(optic==Lens&&opticRoute(room)==OpticRoute::RiverSun&&target==194)
            water.focus(hero);
        else refusal(text,Verb::Use);
    }
    bool powder=false,cannonball=false;
    bool hasFortItems()const{return hasOptic()||powder||cannonball;}
    static constexpr int fortCycle=isla::ScriptClock::cycles(1);
    static constexpr int rollTime=15*fortCycle;
    int cannonTicks=0,pickupTicks=0,fortItem=0;
    bool fortSeen=false;
    int fortHint=0;
    bool fortBusy()const{return cannonTicks||pickupTicks;}
    // EN 00E0–011E de la sala 3 activa LS 200 solo en las zonas 0 a 18.
    bool nearFort(L room,Point p)const{
        auto door=west::approach44;
        return room==L::West&&sector==Foot&&std::max(std::abs(p.x-door.x),std::abs(p.y-door.y))<=2;
    }
    bool spilled()const{return visitor.fortReady&&!cannonTicks;}
    // OC 844 y LS 200. El bit 137 dispara también la visita de Herman.
    void fortAction(Actor& hero,int id,Verb order,Dialogue& text){
        if(fortBusy())return;
        if((id==846||id==848)&&(!spilled()||(id==846&&cannonball)))return;
        for(const auto& o:fort::scene.objects)if(o.id==id)hero.facing=Direction(o.facing);
        if(order==Verb::Look){
            CrackPuzzle::say(text,id==844?"fortCannonLook":id==846?"fortBallLook":"fortPowderLook");
        }else if(id==844&&(order==Verb::Push||order==Verb::Pull)&&!visitor.fortReady){
            cannonTicks=rollTime;
        }else if((id==846||id==848)&&order==Verb::Take){
            // OC 848 permanece en el suelo. Solo se lleva el puñado (845).
            if(id==848&&powder){CrackPuzzle::say(text,"fortEnough");return;}
            fortItem=id==848?845:846;
            pickupTicks=3*fortCycle;
            hero.pose=11;hero.tick=0;
        }else refusal(text,order);
    }
    // LS 201. El cambio de propietario se produce tras dos esperas.
    bool fortStep(Actor& hero){
        if(cannonTicks){if(!--cannonTicks)visitor.fortReady=true;return true;}
        if(!pickupTicks)return false;
        ++hero.tick;
        if(--pickupTicks==fortCycle){
            if(fortItem==845)powder=true;
            else cannonball=true;
        }
        if(!pickupTicks){fortItem=0;hero.pose=0;hero.tick=0;}
        return true;
    }
    // OC 843 modifica la clase y el nombre al abrir, sin cambiar al propietario.
    void inspectOptic(Verb order,Dialogue& text){
        const bool lens=optic==Lens||optic==GroundLens;
        // SC 2, 020D–023D. Al usar se recoge antes el objeto de clase 7.
        if(order==Verb::Take||order==Verb::Use)optic=lens?Lens:Spyglass;
        if(order==Verb::Open){
            if(lens){CrackPuzzle::say(text,"lensOpen");return;}
            optic=optic==Absent?GroundLens:Lens;
            CrackPuzzle::say(text,"opticOpen");
        }else if(order==Verb::Look)CrackPuzzle::say(text,lens?"lensLook":"opticLook");
        else if(order==Verb::Use)CrackPuzzle::say(text,lens?"lensUse":"opticUse");
    }
    L dock=L::Beach,monkeyRoom=L::Jungle;
    // SC 24 ocupa la ranura 1 o queda detrás de SC 156. Al entrar en LF 2
    // con la primera ranura libre para LS 200 los dos sorteos van después.
    bool lateCaption=false;
    bool earlyRoam(L room,const GroveVisit& visit)const{
        return room==L::Jungle&&lateCaption&&visit.fed<5;
    }
    void captionOrder(L from,L target,bool rowing,const GroveVisit& visit){
        if(!mapRegion(target))lateCaption=false;
        else if(mapRegion(from))lateCaption=!lateCaption||earlyRoam(from,visit);
        else lateCaption=from==L::Crack||from==L::River||from==L::Village||
                         (from==L::Beach&&rowing);
    }
    // Cada sector contiene solo las cajas habilitadas al entrar en la sala.
    enum Sector { Foot, Upper, Sea, Northwest, Northeast, Southeast };
    int sector=Foot;
    int notes=0;
    // SC 161–163. El bit 538 fija la réplica en la primera lectura del segundo memo.
    static constexpr int firstMemo=32,secondMemo=128,palmWarning=256;
    bool memoOnTerrace()const{return !(notes&(shot.used?secondMemo:firstMemo));}
    // SC 161 y 162. En el inventario se despliega la carta con el gesto 6.
    // El traje 68 sigue activo al pasar de página, hasta la retirada con el 7.
    struct ReadMemo {
        enum Phase { Speaking=0, Last, Unfold, Fold, Pause };
        static constexpr int cue=6800;
        static constexpr int cycle=isla::ScriptClock::cycles(1);
        static void say(Dialogue& text,const std::u32string& words,Direction facing,bool last){
            text.say(Voice::Player,words,0,0,cue+2*int(last?Last:Speaking)+int(facing),cycle);
        }
        static void gesture(Dialogue& text,Phase phase,Direction facing,int cycles=11){
            text.say(Voice::Player,U" ",0,cycles*cycle,cue+2*int(phase)+int(facing));
        }
        static bool active(const Dialogue& text){
            return !text.empty()&&text.current().cue>=cue&&text.current().cue<cue+2*(Pause+1);
        }
        static Direction face(const Dialogue& text){return (text.current().cue-cue)%2?Right:Left;}
        static Actor actor(const Dialogue& text,Point at){
            const auto& page=text.current();
            int age=page.initial-page.duration;
            auto phase=Phase((page.cue-cue)/2);
            int pose=phase==Unfold?6:phase==Fold?7:phase==Pause?5:
                     (phase==Last&&page.duration<=cycle)?5:4;
            return Actor{reader,at,face(text),{},5*(age/cycle),pose};
        }
    };
    void readWarning(Dialogue& text)const{
        for(int page:{0,1,(notes&palmWarning)?2:3,4})
            ReadMemo::say(text,lines.at("memo1").at(page),Right,page!=0);
    }
    // La botella vacía sigue en la arena hasta abandonar la playa.
    bool emptyBottle=false;
    bool bottleVisible()const{return !(notes&8)||emptyBottle;}
    RiverState water;
    SeaBirds sky;
    BoatWake wake;
    Vultures vultures;
    L flightRoom=L::Beach;
    void stepVultures(L l,bool rowing,Point hero){
        // Solo las entradas a pie ejecutan SC 41. El reloj de SC 40 sigue fuera del mapa.
        L region=mapRegion(l)&&!rowing?l:L::Beach;
        if(region!=flightRoom){
            vultures.leave();
            flightRoom=region;
            if(mapRegion(region)){
                vultures.enter(hero);
                return;
            }
        }
        vultures.step(hero,mapRegion(region));
    }
    SummitScene peak;
    BoulderShot shot;
    HermanVisit visitor;
    VillageVisit tribe;
    PlazaGate gate;
    std::optional<isla::RoomWalk> entryWalk;
    void enterPlaza(Actor& hero,L& room,GroveVisit& visit,Point from,Point to){
        enter(hero,room,L::Plaza,Foot,from,visit);
        hero.facing=Front;
        auto& motion=entryWalk.emplace();
        motion.reset(hero,plaza::scene);
        motion.go(hero,terrain(room),to);
    }
    // Una nueva orden conserva la zona y el paso fraccionario de la entrada.
    isla::RoomWalk& onFoot(Actor& hero,L room){
        if(!entryWalk){
            auto& motion=entryWalk.emplace();
            motion.reset(hero,*findRoom(int(room)));
            // En la explanada, las zonas 8 y 13 comparten el borde y=129.
            // La proyección de marcha da prioridad a la 13 al regresar a la nariz.
            const auto& map=terrain(room);
            motion.trail.current=motion.trail.destination=
                (room==L::Plaza?walkTarget(map,hero.pos):nearest(map,hero.pos)).area;
        }
        return *entryWalk;
    }
    void walkOnFoot(Actor& hero,L room,Point destination,int facing=-1){
        const auto& map=terrain(room);
        // CAE2 ajusta primero el acceso del objeto. La orden de marcha
        // vuelve a proyectar el punto, incluso en los bordes oblicuos.
        if(facing>=0)destination=scriptFloor(map,destination).point;
        onFoot(hero,room).go(hero,map,destination,facing);
    }
    void cancelEntry(Actor& hero){
        if(!entryWalk)return;
        entryWalk.reset();
        hero.walkFrame=-1;
    }
    Catacombs caves;
    NavigatorTalk navigatorTalk;
    GhostVisit ghosts;
    ShipSounds shipSounds;
    FeatherPuzzle cargo;
    RootReturn home;
    Wedding wedding;
    MagnetPuzzle magnet;
    static bool handles(L l){
        return l==L::Summit||l==L::Terrace||l==L::Fort||l==L::River||l==L::Pond||remoteBeach(l)||(mapRegion(l)&&l!=L::Jungle);
    }
    static bool staircase(int id){return id==185||id==246;}
    std::u32string rockName()const{
        if(!(notes&16))return {};
        return water.identified?U"piedra de mechero":U"roca sujeta notas";
    }
    static int paper(L l){return l==L::WestBeach?1:l==L::NorthBeach?2:l==L::Pond?4:l==L::River?16:l==L::Hut?64:8;}
    int papers()const{return int(bool(notes&1))+int(bool(notes&2))+int(bool(notes&4))+int(bool(notes&16))+int(bool(notes&64));}
    std::u32string title()const{
        static constexpr const char32_t* names[]={U"",U"memo",U"memos",U"pocos memos",U"varios memos",U"un taco de memos",U"una pila de memos",U"mogollón de memos",U"demasiados memos"};
        return names[papers()+int(bool(notes&8))+int(bool(notes&firstMemo))+int(bool(notes&secondMemo))];
    }
    static void readSheet(Dialogue& text,int number,Direction facing=Right){
        auto& pages=lines.at("memo"+std::to_string(number));
        // Las separaciones FF 03 de una misma impresión no cierran la boca.
        for(int i=0;i<int(pages.size());++i){
            bool last=i+1==int(pages.size())||((number==2||number==7)&&i==2)||(number==3&&i==1);
            ReadMemo::say(text,pages[i],facing,last);
        }
    }
    static void memo(Dialogue& text,int index,Direction facing=Right){
        static constexpr int numbers[]={2,3,5,6,4,7};
        readSheet(text,numbers[index],facing);
    }
    void reread(Dialogue& text)const{
        if(!notes)return;
        ReadMemo::gesture(text,ReadMemo::Unfold,Right);
        if(notes&firstMemo)readSheet(text,0);
        if(notes&secondMemo)readWarning(text);
        if(papers()==5){for(int i:{0,1,4,2,3})memo(text,i);}
        else for(int i=0;i<papers();++i)memo(text,i);
        if(notes&8)memo(text,5);
        ReadMemo::gesture(text,ReadMemo::Fold,Right);
    }
    void collect(L l,Dialogue& text){
        Direction face=l==L::Pond||l==L::EastBeach?Left:Right;
        if(l==L::EastBeach){
            if(notes&8){CrackPuzzle::say(text,"bottleOld");return;}
            emptyBottle=true;
            auto& open=lines.at("bottleOpen");
            text.say(Voice::Player,open.front());
            ReadMemo::say(text,open.back(),face,true);
            ReadMemo::gesture(text,ReadMemo::Pause,face,4);
        }
        if(!notes)ReadMemo::say(text,lines.at("memoFirst").front(),face,true);
        memo(text,l==L::EastBeach?5:papers(),face);
        if(l==L::EastBeach){
            ReadMemo::gesture(text,ReadMemo::Pause,face,12);
            auto& end=lines.at("bottleEnd");
            for(int i=0;i<int(end.size());++i)ReadMemo::say(text,end[i],face,i+1==int(end.size()));
        }
        ReadMemo::gesture(text,ReadMemo::Fold,face);
        notes|=paper(l);
    }
    struct Edge { int id,from; L to; int next,dx,dy; };
    static constexpr Edge edges[]={
        {24,Foot,L::West,Foot,246,128},{25,Foot,L::Center,Foot,-26,176},
        {29,Sea,L::West,Sea,246,128},{30,Sea,L::East,Sea,-226,176},{31,Sea,L::East,Sea,0,0},
        {34,Foot,L::Jungle,Foot,-246,-128},{35,Foot,L::Jungle,Foot,-246,-128},
        {36,Foot,L::Center,Foot,-272,54},{37,Upper,L::Center,Upper,-272,54},
        {38,Sea,L::Center,Northwest,-272,54},{40,Sea,L::Jungle,Sea,-246,-128},
        {47,Foot,L::Jungle,Foot,26,-176},{48,Foot,L::East,Foot,-200,0},
        {49,Upper,L::West,Upper,272,-54},{50,Foot,L::West,Foot,272,-54},
        {51,Upper,L::North,Foot,39,192},{53,Northwest,L::North,Sea,39,192},
        {54,Northeast,L::North,Sea,39,192},{55,Northwest,L::West,Sea,272,-54},
        {56,Northeast,L::East,Sea,-200,0},{57,Southeast,L::East,Sea,-200,0},
        {58,Southeast,L::Jungle,Sea,26,-176},{63,Foot,L::Center,Foot,200,0},
        {65,Sea,L::North,Sea,239,192},{66,Sea,L::Jungle,Sea,226,-176},
        {68,Foot,L::Center,Foot,200,0},{70,Foot,L::Center,Upper,-39,-192},
        {75,Sea,L::Center,Northwest,-39,-192},{76,Sea,L::East,Sea,-239,-192}
    };
    const Edge* edge(int id)const{
        for(auto& e:edges)if(e.id==id&&e.from==sector)return &e;
        return nullptr;
    }
    static bool valid(L l,int b,bool rowing){
        if(!rowing)return b==Foot||(b==Upper&&(l==L::West||l==L::Center));
        return mapRegion(l)&&(l==L::Center?b>=Northwest&&b<=Southeast:b==Sea);
    }
    const WalkMap& terrain(L l)const{if(l==L::Maze)return caves.map;return mask(l,sector,l==L::Plaza?gate.latched:l==L::Summit?peak.broken:water.flowing);}
    static const WalkMap& mask(L l,int b,bool flowing=false){
        static std::map<int,WalkMap> cache;
        auto& m=cache[int(l)*10+b+(flowing?2000:0)];
        if(!m.areas.empty())return m;
        m=findRoom(int(l))->map;
        // LF 65 EN 005B. El descenso obliga a mirar de espaldas.
        if(l==L::HellHall)m.areas.at(1).flags=16;
        for(int i=0;i<int(m.areas.size());++i){
            bool open=true;
            switch(l){
                case L::Plaza:open=flowing||i<9||i>12;break;
                case L::Summit:open=!flowing||i<6;break;
                case L::River:open=!flowing||i>3;break;
                case L::Pond:open=!flowing||i!=2;break;
                // EN de LF 2, 00F3–0106. El cierre a pie solo alcanza la caja 12.
                case L::Jungle:open=b==Foot?i<9||i>12:i>=9;break;
                case L::West:open=b==(i<19?Foot:i<25?Upper:Sea);break;
                case L::Center:open=b==(i<12?Upper:i<19?Foot:Northwest+i-19);break;
                case L::East:open=(i<7)==(b==Foot);break;
                case L::North:open=(i<11)==(b==Foot);break;
                case L::WestBeach:open=i!=2;break;
                case L::EastBeach:open=i!=4;break;
                case L::NorthBeach:open=i!=1;break;
                default:continue;
            }
            if(open)m.areas[i].flags&=~128;else m.areas[i].flags|=128;
        }
        return m;
    }
    bool walk(Actor& a,L l,Point p)const{
        auto& m=terrain(l);
        if(!mapRegion(l)){a.walk(m,p);return true;}
        static std::map<int,MapGrid> grids;
        auto& grid=grids.try_emplace(int(l)*10+sector,m,320,200).first->second;
        auto goal=nearest(m,p).point;
        a.path=grid.path(a.pos,goal);a.tick=0;
        if(a.path.empty()&&goal!=a.pos)a.walk(m,goal);
        return a.pos==goal||(!a.path.empty()&&a.path.back()==goal);
    }
    const Hotspot* hit(L l,Point p,const CrackPuzzle& gap)const{
        const Hotspot* exit=nullptr;
        for(auto& o:findRoom(int(l))->objects){
            if(!o.contains(p))continue;
            int id=o.id;
            if(mapRegion(l)){
                if(edge(id)||(sector==Foot&&id==59))exit=&o;
                if((sector==Foot||sector==Sea)&&(id==41||id==42||id==77))return &o;
                if(sector==Foot&&(id==64||id==78||id==44||id==52||id==61||id==69))return &o;
            }else if(l==L::Fort){
                if(id==847||(id==842&&!(gap.acquired()&2)))return &o;
                if(id==844||(spilled()&&(id==848||(id==846&&!cannonball))))return &o;
                if(id==843&&(optic==Absent||optic==GroundLens)){
                    // Las dos variantes mantienen el área y la llegada editadas de la sala.
                    static const Hotspot scope=[&]{auto h=o;h.name=lines.at("opticName").front();return h;}();
                    static const Hotspot lens=[&]{auto h=o;h.name=lines.at("lensName").front();return h;}();
                    return optic==GroundLens?&lens:&scope;
                }
            }else if(l==L::River){
                if(!water.flowing&&(id==191||id==192))return &o;
                if(id==194||id==185||id==186||id==190||((id==163||id==295)&&!(notes&16)))return &o;
            }else if(l==L::Terrace){
                if(id==291&&memoOnTerrace())return &o;
                if(id==246||id==247)return &o;
                if(id==248||id==249)exit=&o;
            }else if(l==L::Summit){
                if(id==122||id==127||(id==123&&shot.rock))return &o;
            }else if(l==L::Pond){
                // Orden de selección del bloque RO, independiente del orden
                // numérico del mapa. Las dos cuerdas preceden a la salida
                // y al cuerpo, incluso donde se solapan sus rectángulos.
                if(id==582&&water.flowing&&!(gap.acquired()&1))return &o;
                if(id==583&&!water.flowing)return &o;
                if(id==297&&!(notes&4))return &o;
                if(id==575)exit=&o;
                else if(!exit&&id==(water.flowing?584:572))exit=&o;
            }else if(remoteBeach(l)){
                if(id==18&&dock==l)return &o;
                if(l==L::EastBeach?id==293&&bottleVisible():id==296&&!(notes&paper(l)))return &o;
                if(l==L::EastBeach?(id==71||id==72):(id==17||id==46))exit=&o;
            }
        }
        return exit;
    }
    void enter(Actor& hero,L& l,L next,int b,Point dest,GroveVisit& visit){
        if(l==L::Fort)fortSeen=true; // Una partida antigua puede estar dentro del fuerte.
        if(HermanVisit::here(l)&&l!=next){
            visitor.exit();
            visitor.fortDone=false;
        }
        cancelEntry(hero);
        if(l==L::Jungle&&l!=next)visit.exitMap();
        if(l!=next)emptyBottle=false;
        sector=b;l=next;
        // LF 80 EN, 0098–00A3. El bit 541 evita repetir la frase al regresar.
        if(l==L::Fort&&!fortSeen){fortSeen=true;fortHint=isla::ScriptClock::cycles(1);}
        if(remoteBeach(l)){
            // LF 1 se reutiliza en las tres playas. Durante la carga se ajusta
            // el actor antes de que EN cierre la zona propia de cada variante.
            for(int i=0;i<2;++i)dest=walkTarget(coast::scene.map,dest).point;
            hero.pos=walkTarget(terrain(l),dest).point;
        }else if(mapRegion(l))hero.pos=walkTarget(terrain(l),dest).point;
        else hero.pos=nearest(terrain(l),dest).point;
        hero.path.clear();hero.tick=0;
        if(l==L::Jungle&&visit.fed<5)visit.returnToTree();
        if(mapRegion(l)&&b<Sea&&visit.fed==5&&!gate.latched){
            monkeyRoom=l;visit.tiny.pos=hero.pos;visit.tiny.path.clear();
            visit.followTick=-1;visit.tiny.walkFrame=-1;
        }
    }
    void finish(Actor& hero,L& l,int id,Verb order,CrackPuzzle& gap,GroveVisit& visit,Dialogue& text,bool fruitFell=false){
        Point p=hero.pos;
        if(id==194){
            water.noticedSun=true;
            if(order==Verb::Look)CrackPuzzle::say(text,"sunGlare");
            if(order==Verb::Walk){hero.facing=Front;CrackPuzzle::say(text,"sunWalk");}
            return;
        }
        if(id==293||id==296||id==297){collect(l,text);return;}
        if(auto e=edge(id)){
            // SC 34 aplica el mismo desplazamiento a cada caminante desde su propia posición.
            bool together=visit.fed==5&&!gate.latched&&monkeyRoom==l&&e->from<Sea;
            Point monkey=visit.tiny.pos;
            enter(hero,l,e->to,e->next,id==31?Point{66,196}:Point{p.x+e->dx,p.y+e->dy},visit);
            if(together)visit.tiny.pos=walkTarget(terrain(l),{monkey.x+e->dx,monkey.y+e->dy}).point;
        }else if(id==44)enter(hero,l,L::Fort,Foot,{225,127},visit);
        else if(id==847)enter(hero,l,L::West,Foot,{115,58},visit);
        else if(id==185||id==122)enter(hero,l,L::Terrace,Foot,id==185?terrace::approach247:terrace::approach246,visit);
        else if(id==247||id==52){
            enter(hero,l,L::River,Foot,id==247?river::approach185:river::approach186,visit);
            if(!water.noticedSun)CrackPuzzle::say(text,"riverHeat");
        }
        else if(id==246)enter(hero,l,L::Summit,Foot,summit::approach122,visit);
        else if(id==291&&memoOnTerrace()&&(order==Verb::Look||order==Verb::Take)){
            if(!notes)ReadMemo::say(text,lines.at("memoFirst").front(),Right,true);
            if(shot.used){
                notes|=secondMemo;
                if(!fruitFell)notes|=palmWarning;
                readWarning(text);
            }else{
                notes|=firstMemo;
                readSheet(text,0);
            }
            ReadMemo::gesture(text,ReadMemo::Fold,Right);
        }
        else if(id==248||id==249){
            for(const auto& part:terrace::scene.objects)if(part.id==id)hero.facing=Direction(part.facing);
            if(order==Verb::Look)CrackPuzzle::say(text,"terraceArt");
            if(order==Verb::Push||order==Verb::Pull)art.turn(id,order,hero);
        }
        else if(id==123||id==127)shot.act(id,order,hero,text,art.angle);
        else if(id==64){
            enterPlaza(hero,l,visit,plaza::approach139,{224,136});
            gate.arrival=visit.fed==5&&!gate.latched?PlazaGate::arrivalDelay:0;
            if(gate.arrival)visitor.plazaSeen=true;
            gate.ape.pos=nearest(terrain(l),plaza::approach139).point;
            gate.ape.path.clear();gate.ape.facing=Right;gate.followTick=-1;gate.ape.walkFrame=-1;
        }
        else if(id==78){
            enter(hero,l,L::Village,Foot,village::approach308,visit);
            tribe.west=false;tribe.doorTicks=0;
            hero.facing=Left;
            auto& motion=entryWalk.emplace();
            motion.reset(hero,village::scene);
            motion.go(hero,village::scene,{506,133});
            tribe.welcome(hero,home.withHerman,&motion);
        }
        else if(id==186||id==190)enter(hero,l,L::Center,Foot,id==186?Point{116,134}:Point{120,135},visit);
        else if(id==163&&order==Verb::Look)water.examine(text);
        else if((id==163&&order==Verb::Take)||(id==295&&(order==Verb::Look||order==Verb::Take))){
            CrackPuzzle::say(text,id==163?"rockTake":water.identified?"rockKnown":"rockUnknown");
            collect(l,text);
        }
        else if(id==61||id==69)enter(hero,l,L::Pond,Foot,pond::approach575,visit);
        else if(id==575)enter(hero,l,L::Center,Foot,scriptFloor(mask(L::Center,Foot),{227,162}).point,visit);
        else if(id==843)inspectOptic(order,text);
        else if(id==844||id==845||id==846||id==848)fortAction(hero,id,order,text);
        else if(id==842){
            if(order==Verb::Take)gap.held|=2;
            if(order==Verb::Look)CrackPuzzle::say(text,"crack842");
        }else if(id==583){
            // Coger llega a OC 583, 001E, sin argumento. SC 4 ya llamó
            // a SC 11 y restauró Var[107] a 10, que en SC 3 cae en 010E.
            if(order==Verb::Take)refusal(text,"other");
            else refusal(text,order);
        }
        else if(id==572||id==584)water.body(order,text,order==Verb::Talk?caves.pick(6):0);
        else if(id==582){
            if(order==Verb::Take)gap.held|=1;
            if(order==Verb::Look)CrackPuzzle::say(text,"crack582");
        }
        else if(id==41||id==42||id==77){
            L next=id==41?L::WestBeach:id==42?L::EastBeach:L::NorthBeach;
            int x=id==41?(p.x-82)*4:id==42?(gap.rowing?160:(p.x-103)*5):320-4*(p.y-112);
            enter(hero,l,next,Foot,{x,gap.rowing?112:74},visit);
            if(gap.rowing)dock=l;
            gap.rowing=false;
        }else if(remoteBeach(l)){
            if(id==18&&order!=Verb::Use&&order!=Verb::Walk)return;
            gap.rowing=id==18;
            bool west=l==L::WestBeach,east=l==L::EastBeach;
            Point land=west?Point{83+p.x/4,161}:east?Point{id==72?167:97,id==72?116:132}:Point{250,186-p.x/5};
            Point water=west?Point{136,191}:east?Point{137,137}:Point{291,141};
            enter(hero,l,west?L::West:east?L::East:L::North,gap.rowing?Sea:Foot,gap.rowing?water:land,visit);
        }
    }
    // SC 166. La indicación sigue al actor hasta que vence su turno.
    L labelRoom=L::Beach;
    int labelTick=0;
    void stepLabels(L l){
        if(l!=labelRoom){labelRoom=l;labelTick=0;}
        if(mapRegion(l)&&labelTick<122)++labelTick;
    }
    bool hasMonkey(L l,const CrackPuzzle& gap)const{
        return (!gap.rowing||l==L::Jungle)&&!gate.latched&&monkeyRoom==l;
    }
    MapCaption mapLabel(L l,Point cursor,const Actor& hero,const CrackPuzzle& gap,const GroveVisit& visit)const{
        bool monkey=hasMonkey(l,gap);
        if(overMapActor(cursor,hero,gap.rowing?rowboat:hiker))return {U"Guybrush",cursor};
        if(monkey&&overMapActor(cursor,visit.tiny,smallMonkey))return {U"mono",cursor};
        if(l==flightRoom&&!gap.rowing&&overVulture(vultures,cursor))return {U"buitre",cursor};
        if(auto obj=hit(l,cursor,gap)){
            if((obj->id==59||obj->id==68)&&water.flowing)return {U"río",cursor};
            return {obj->name,cursor};
        }
        if(l==L::Jungle){
            for(const auto& o:findRoom(int(l))->objects){
                if(!o.contains(cursor))continue;
                if(o.id==26||o.id==27||(o.id==32&&!gap.rowing))return {o.name,cursor};
            }
        }
        if(!gap.rowing&&l==labelRoom&&labelTick>=2&&labelTick<122){
            if(labelTick<62)return {U"Guybrush",hero.pos};
            if(monkey)return {U"mono",visit.tiny.pos};
        }
        return {};
    }
    void drawRegion(Screen& s,L l,const Actor& hero,Point cursor,const CrackPuzzle& gap,const GroveVisit& visit)const{
        if(gap.rowing)wake.draw(s);
        else{
            if(l==L::Jungle&&dock==L::Beach)s.tile(jungle::img33,{160,152},0);
            if(l==L::West&&dock==L::WestBeach)s.tile(west::img45,{128,184},0);
            if(l==L::East&&dock==L::EastBeach)s.tile(east::img43,{128,120},0);
            if(l==L::North&&dock==L::NorthBeach)s.tile(north::img79,{264,152},0);
        }
        if(hasMonkey(l,gap))visit.tiny.render(s,0,255,false);
        const auto& map=terrain(l);
        int area=entryWalk?entryWalk->trail.current:-1;
        if(area<0||area>=int(map.areas.size()))area=nearest(map,hero.pos).area;
        int depth=area>=0?map.areas[area].depth:0;
        if(gap.rowing)hero.render(s,0,255,depth,false,&rowboat);
        else hero.renderMode4(s,{{0,15}},0,255,depth,false,&hiker);
        if(l==flightRoom&&!gap.rowing)drawVultures(s,vultures);
        mapLabel(l,cursor,hero,gap,visit).draw(s);
    }
    void draw(Screen& s,const Actor& hero,L l,const Actions& actions,const CrackPuzzle& gap,const GroveVisit& visit,const Dialogue& text,int tick)const{
        if(water.wideShot()){water.drawFlood(s,hero);return;}
        auto& room=*findRoom(int(l));
        if(l!=L::Summit&&l!=L::River)s.camera=std::clamp(hero.pos.x-160,0,room.background.width-320);
        s.palette=room.colors;s.mask=room.mask;s.background(room.background,0);
        water.draw(s,l,tick,gap.acquired()&1,notes&16);
        if(mapRegion(l)){
            drawRegion(s,l,hero,actions.cursor,gap,visit);
            return;
        }
        auto obj=hit(l,{actions.cursor.x+s.camera,actions.cursor.y},gap);
        if(l==L::Terrace){
            if(!memoOnTerrace()){
                auto& [pixels,at]=terrace::layers.at(291);
                s.tile(pixels,at,0);
            }
            Actor{sculpture,{256,110},Front,{},tick,art.angle}.renderMode4(s,{{6,12}},0,255,false);
        }
        if(l==L::Fort){
            if(gap.acquired()&2)s.tile(fort::img842,{136,120},0);
            if(hasOptic())s.tile(fort::img843,{224,120},0);
            if(spilled()){
                if(!cannonball)s.tile(fort::img846,{192,128},0);
                s.tile(fort::img848,{176,120},0);
            }
            // El traje 57 reserva la acción 3 para el vuelco, no para el reposo.
            Actor cannon{fortCannon,{203,121},Front,{},((rollTime-cannonTicks)/fortCycle)*5,cannonTicks?3:spilled()?4:0};
            cannon.renderActions(s,0,255,false,fortCannon,0,nullptr,false,0,0,{},false,-1,{},{{8,3}});
        }
        if(l==L::WestBeach){
            s.tile(coast::img21,{0,0},0);s.tile(coast::img22,{0,64},0);s.tile(coast::img23,{56,80},0);
        }
        if(l==L::EastBeach)s.tile(coast::img20,{176,112},0);
        if(l==L::NorthBeach)s.tile(coast::img19,{56,0},0);
        if(l==L::Pond&&(notes&4))s.tile(pond::img297,{72,128},0);
        if(l==L::EastBeach&&bottleVisible())s.tile(coast::img293,{64,104},0);
        if((l==L::WestBeach||l==L::NorthBeach)&&!(notes&paper(l)))s.tile(coast::img296,{280,112},0);
        if(remoteBeach(l)&&dock==l)s.tile(coast::img18,{88,104},0);
        // Los objetos 19 y 21 sustituyen parte del cielo en las playas norte y oeste.
        sky.draw(s,l);
        auto& m=terrain(l);
        if(l==L::Summit)shot.draw(s,home.withHerman);
        if(telescope.busy()){
            if(l==L::Summit&&peak.broken){
                const auto& [pixels,at]=summit::layers.at(131);
                s.tile(pixels,at,0);
            }
            telescope.draw(s,hero);
            if(!text.empty())s.actorSpeech(text.current().text,hero.pos,15);
            return;
        }
        bool visiting=HermanVisit::here(l)&&visitor.phase!=HermanVisit::Waiting;
        bool heroTalking=!text.empty()&&(!visiting||text.current().pose!=7);
        if(water.busy()){water.drawFocus(s,hero);return;}
        if(l==L::Summit)peak.draw(s,hero,heroTalking);
        else if(peak.stairTicks)Actor{stairs,hero.pos,Front,{},((SummitScene::stairDuration-peak.stairTicks)/isla::ScriptClock::cycles(1))*5,5}.render(s,0,255,false);
        else{
            // Las rocas de LF 15 ocultan los pies incluso con el traje de lectura.
            // La máscara local de 163 y 295 se ha compuesto en water.draw.
            const auto& area=m.areas.at(nearest(m,hero.pos).area);
            hero.render(s,0,room.actorScale(area,hero.pos.y),area.depth,heroTalking);
        }
        if(visiting){
            visitor.draw(s,l==L::Summit,text,actions,remoteBeach(l)?&m:nullptr);
            if(visitor.busy()){
                if(heroTalking)s.actorSpeech(text.current().text,hero.pos,15);
                return;
            }
        }
        if(l==L::Summit)shot.shakeScreen(s,tick);
        if(peak.busy()||((shot.busy()||art.busy())&&text.empty()))return;
        if(!text.blocksInput())actions.draw(s,obj);
        if(!text.empty())s.actorSpeech(text.current().text,hero.pos,15);
    }
};
}
