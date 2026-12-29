#pragma once
#include "engine/animation/actor.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/graphics/palette_cycle.hpp"
#include "recursos.hpp"
#include <optional>
#include "engine/core/random.hpp"
#include <istream>
#include <ostream>

namespace lookout {
enum class Location { LastYard=159, Altar=45, Church=78, ReturnStreet=135, ReturnHigh=134, ReturnDock=83, Jungle=2, West=3, Center=4, East=5, North=6, Plaza=12, Maze=39, Cliff=70, GhostDeck=77, Bunks=73, Hull=75, HellHall=65, Sanctuary=69, Village=25, Hut=27, Summit=11, Terrace=16, River=15, Pond=40, Fort=80, WestBeach=130, EastBeach=131, NorthBeach=132, Crack=18, Beach=20, Grove=21, Cabin=7, Hold=8, Passage=9, Galley=14, Mast=17, Deck=19, Shipyard=59, Fortune=29, House=37, Jail=31, Mansion=36, Foyer=53, Bridge=57, Gym=43, GymInside=60, EarlyChurch=178, Alley=32, HighStreet=34, Store=30, Treasure=64, Master=61, ForkTrail=218, Tent=51, Kitchen=41, Bar=28, Street=35, Ship=272, CaptainRoom=72, Cellar=74, Brig=71, Lookout=38, Chapter=96, Dock=33, Island=85, Shore=48, Clearing=52 };
// SC 23 pide a cada objeto su verbo 90. SC 4 conserva el verbo actual
// cuando el objeto no propone otro para el botón secundario.
inline Verb islandVerb(int id,Verb current){
    auto hint=objectHints.find(id);
    return hint==objectHints.end()?current:hint->second;
}
inline bool mapRegion(Location l){return int(l)>=2&&int(l)<=6;}
inline bool remoteBeach(Location l){return int(l)>=130&&int(l)<=132;}
inline bool aboardGhost(Location l){return l==Location::Brig||l==Location::CaptainRoom||l==Location::Cellar||l==Location::GhostDeck||l==Location::Bunks||l==Location::Hull;}
inline bool weddingRoom(Location l){return l==Location::LastYard||l==Location::ReturnDock||l==Location::ReturnStreet||l==Location::ReturnHigh||l==Location::Church||l==Location::Altar;}
inline bool islandLocation(Location l){
    return weddingRoom(l)||mapRegion(l)||remoteBeach(l)||l==Location::Beach||l==Location::Grove||l==Location::Crack||l==Location::Plaza||l==Location::Maze||l==Location::Cliff||aboardGhost(l)||l==Location::HellHall||l==Location::Sanctuary||l==Location::Village||l==Location::Hut||l==Location::Summit||l==Location::Terrace||l==Location::River||l==Location::Pond||l==Location::Fort;
}
namespace woods {
inline bool contains(int id){return id>=201&&id<=220;}

// EN de LF 58 cede una vez antes de consultar el acceso que guardó SC 6.
// Las tres órdenes de marcha llegan en un mismo ciclo antes de mover al actor.
struct Path : isla::RoomWalk {
    void enter(Actor& hero,const Room& room,const Hotspot& object){
        const auto first=walkTarget(room.map,object.approach);
        hero.pos=first.point;
        hero.facing=Direction(object.facing^1);
        reset(hero,room);
        trail.current=trail.destination=first.area;
        if(object.id==668||object.id==669)
            go(hero,room,{object.id==668?294:27,120});
    }
};
struct State {
    bool ravineOpen=false,eastBank=false,petal=false,rootSeen=false,explored=false;
    const Clearing& get(int id)const{
        bool alternate=(id==207&&eastBank)||(id==209&&ravineOpen);
        return clearings.at(id+(alternate?1000:0));
    }
};
}
inline const Room* findRoom(int number,woods::State state={}){
    if(woods::contains(number))return state.get(number).room;
    switch(Location(number)){
        case Location::West:return &departure::west::scene;
        case Location::Center:return &departure::center::scene;
        case Location::East:return &departure::east::scene;
        case Location::North:return &departure::north::scene;
        case Location::Plaza:return &departure::plaza::scene;
        case Location::Maze:return &departure::maze::scene;
        case Location::CaptainRoom:return &departure::captainRoom::scene;
        case Location::Brig:return &departure::brig::scene;
        case Location::Cellar:return &departure::cellar::scene;
        case Location::Bunks:return &departure::bunks::scene;
        case Location::Hull:return &departure::hull::scene;
        case Location::GhostDeck:return &departure::ghostDeck::scene;
        case Location::EarlyChurch:case Location::Church:return &departure::church::scene;
        case Location::Altar:return &departure::altar::scene;
        case Location::ReturnStreet:return &street::scene;
        case Location::ReturnHigh:return &high::scene;
        case Location::ReturnDock:return &pier::scene;
        case Location::Cliff:return &departure::cliff::scene;
        case Location::HellHall:return &departure::hall::scene;
        case Location::Sanctuary:return &departure::sanctuary::scene;
        case Location::Village:return &departure::village::scene;
        case Location::Hut:return &departure::hut::scene;
        case Location::Summit:return &departure::summit::scene;
        case Location::Terrace:return &departure::terrace::scene;
        case Location::River:return &departure::river::scene;
        case Location::Pond:return &departure::pond::scene;
        case Location::Fort:return &departure::fort::scene;
        case Location::WestBeach:case Location::EastBeach:case Location::NorthBeach:return &departure::coast::scene;
        case Location::Crack:return &departure::crack::scene;
        case Location::Grove:return &departure::grove::scene;
        case Location::Beach:return &departure::beach::scene;
        case Location::Jungle:return &departure::jungle::scene;
        case Location::Hold:return &departure::hold::scene;
        case Location::Passage:return &departure::passage::scene;
        case Location::Galley:return &departure::galley::scene;
        case Location::Mast:return &departure::mast::scene;
        case Location::Cabin:return &departure::cabin::scene;
        case Location::Deck:return &departure::deck::scene;
        case Location::LastYard:
        case Location::Shipyard:return &shipyard::scene;
        case Location::Mansion:return &estate::scene;
        case Location::Foyer:return &estate::foyer::scene;
        case Location::Fortune:return &fortune::scene;
        case Location::House:return &hook::scene;
        case Location::Jail:return &jail::scene;
        case Location::Alley:return &alley::scene;
        case Location::HighStreet:return &high::scene;
        case Location::Bridge:return &bridge::scene;
        case Location::Gym:return &gym::scene;
        case Location::GymInside:return &gym::inside::scene;
        case Location::Store:return &store::scene;
        case Location::Treasure:return &treasure::scene;
        case Location::Master:return &master::scene;
        case Location::Tent:return &circus::scene;
        case Location::Kitchen:return &galley::scene;
        case Location::Bar:return &bar::scene;
        case Location::Street:return &street::scene;
        case Location::Lookout:return &scene;
        case Location::Dock:return &dock::scene;
        case Location::Island:return &island::scene;
        case Location::Shore:return &shore::scene;
        case Location::Clearing:return &clearing::scene;
        default:return nullptr;
    }
}

// SC 24. La posición de la etiqueta se limita antes de centrar las letras.
struct MapCaption {
    std::u32string_view text;
    Point at;
    MapCaption(std::u32string_view title={},Point anchor={}):text(title),at(anchor){
        at.x=std::clamp(at.x,40,280);
    }
    void draw(Screen& screen)const{
        if(!text.empty())screen.fixedSpeech(text,at.x,at.y,15);
    }
    static bool over(Point cursor,Point foot){
        return std::abs(cursor.x-foot.x)<=2&&cursor.y>=foot.y-3&&cursor.y<=foot.y;
    }
};
namespace island {
enum Landmark { Island=864,Coast=865,Fork=866,Circus=867,Lookout=868,Bridge=869,
                Lights=870,House=871,Town=872,HiddenTrail=994 };
// OC 994 y LS 203 abren tres zonas solo durante el recorrido automático.
struct HousePath {
    enum Phase { Free, ToHouse, FromHouse, FromTreasure };
    Phase phase=Free;
    bool discovered=false;
    RoomWalk path;
    int pause=0;
    HousePath(){path.speed={2,2};}
    void enter(Actor& hero,Landmark entry){
        for(const auto& object:scene.objects)if(object.id==entry){
            // 7BBA coloca al actor de espaldas al acceso. BA5F y B9A4
            // proyectan por separado. En 866, (72,87) → (72,86) → (71,86).
            const auto first=walkTarget(walkmap,object.approach);
            const auto last=walkTarget(walkmap,first.point);
            hero.pos=last.point;
            hero.facing=Direction(object.facing^1);
            path.reset(hero,scene);
            path.trail.current=path.trail.destination=last.area;
            return;
        }
    }
    static const WalkMap& openMap(){
        static const WalkMap opened=[](){
            auto map=walkmap;
            for(int i=43;i<=45;++i)map.areas.at(i).flags=0;
            return map;
        }();
        return opened;
    }
    bool moving()const{return phase!=Free;}
    void begin(Actor& hero,Phase direction){
        phase=direction;
        // LS 203 usa putActor. Desde el tesoro (82,66) cae en (82,69) al abrir el área 44.
        if(direction!=ToHouse)
            hero.pos=walkTarget(openMap(),direction==FromHouse?Point{92,51}:Point{82,66}).point;
        pause=direction==ToHouse?0:ScriptClock::cycles(1);
        path.reset(hero,scene);
        path.trail.current=path.trail.destination=nearest(openMap(),hero.pos).area;
        path.go(hero,openMap(),direction==ToHouse?Point{92,51}:approach866);
    }
    bool step(Actor& hero){
        if(pause){--pause;return false;}
        path.step(hero,scene,openMap());
        if(!hero.path.empty())return false;
        bool arrived=phase==ToHouse;
        // LS 203 pide (72,87). La zona 18 deja los pies en (72,86).
        // En sentido contrario OC 994 entra directamente desde la zona 45.
        if(!arrived)path.reset(hero,scene);
        phase=Free;
        return arrived;
    }
};
inline const Hotspot* landmark(Point p,bool discovered=false){
    auto obj=scene.find(p);
    if(obj&&obj->id==HiddenTrail&&!discovered)return nullptr;
    return obj;
}
inline MapCaption label(const Actor& hero,Point cursor,bool circusDiscovered,int nameTicks,bool discovered,bool yardKnown){
    if(MapCaption::over(cursor,hero.pos))return {U"Guybrush",cursor};
    if(auto obj=landmark(cursor,discovered)){
        if(obj->id==Circus&&circusDiscovered)return {U"circo",cursor};
        if(obj->id==Lights&&yardKnown)return {U"Stan: Naves Usadas",cursor};
        return {obj->name,cursor};
    }
    if(nameTicks>0)return {U"Guybrush",hero.pos};
    return {};
}
inline void render(Screen& screen,const Actor& hero){
    hero.renderMode4(screen,{{0,15}},0,255,false,false,&traveller);
}
}

namespace clearing {
// LS 202 observa el cambio de zona de la ruta. Al acabar sobre una línea
// el actor puede seguir en la zona anterior aunque otro segmento esté más cerca.
class Trail {
    RoomWalk path;
    int previous=-1;
    // EN 004E, marca 16. Invierte la orientación vertical en el talud.
    static const WalkMap& slope(){
        static const WalkMap map=[](){
            auto walk=scene.map;
            walk.areas.at(7).flags=16;
            return walk;
        }();
        return map;
    }
public:
    int area(const Actor& hero)const{return path.area(hero,scene);}
    void reset(Actor& hero){path.reset(hero,scene);previous=area(hero);}
    void go(Actor& hero,Point goal){
        if(previous<0)previous=area(hero);
        path.go(hero,slope(),goal);
    }
    bool step(Actor& hero){
        auto before=hero.pos;
        // LS 203. Al empezar un nuevo tramo se aplican los límites de la zona.
        path.speed=area(hero)>7?Point{16,8}:Point{8,2};
        path.step(hero,scene,slope());
        if(hero.pos==before)return false;
        int from=previous;
        previous=area(hero);
        if(hero.pos.x>200&&previous==6&&from!=6){
            reset(hero);
            return true;
        }
        return false;
    }
};
// LS 201 mantiene el destino anterior justo en la divisoria.
inline int cameraTarget(int x,int previous){
    if(x>228)return background.width-320;
    if(x<228)return 0;
    return previous;
}
class Flags {
    struct Pennant {
        int phase=0,wait=12;
        bool operator==(const Pennant&)const=default;
        // 12..10 es la cesión previa al sorteo. El retardo de 0, 1 o 2
        // ciclos se reanuda al vencer, en el ciclo siguiente.
        void step(ScriptRandom& random){
            if(--wait==9)wait=3*(1+random(3));
            else if(!wait){
                phase=(phase+1)%4;
                wait=12;
            }
        }
        bool valid()const{return phase>=0&&phase<=3&&wait>=1&&wait<=12;}
        int frame()const{return phase==3?1:phase;}
    };
    Pennant high,low;
    ScriptRandom random;
public:
    bool operator==(const Flags&)const=default;
    void step(ScriptRandom& shared){
        const auto before=shared;
        high.step(shared);low.step(shared);
        // Conservar las dos palabras del último sorteo para el formato @FLAGS.
        if(shared!=before)random=shared;
    }
    void step(){step(random);}
    void write(std::ostream& out)const{
        if(*this==Flags{})return;
        out<<" @FLAGS "<<high.phase<<' '<<high.wait<<' '<<low.phase<<' '<<low.wait
           <<' '<<random.first<<' '<<random.second;
    }
    bool read(std::istream& in){
        std::int64_t first,second;
        if(!(in>>high.phase>>high.wait>>low.phase>>low.wait>>first>>second)
           ||!high.valid()||!low.valid()||first<1||first>UINT32_MAX||second<1||second>UINT32_MAX)return false;
        random={std::uint32_t(first),std::uint32_t(second)};
        return true;
    }
    void draw(Screen& screen)const{
        constexpr Bitmap top[]={flag624,flag625,flag626};
        constexpr Bitmap side[]={flag627,flag628,flag629};
        screen.tile(top[high.frame()],{72,0},0);
        screen.tile(side[low.frame()],{136,16},0);
    }
};
}

namespace shore {
// LF 48, LS 200. F8 permite probar el cambio por separado sobre VGA.
// Dos cesiones del guion por fase, al ritmo habitual de la sala.
class CablePalette {
    static constexpr int half=ScriptClock::cycles(2);
    std::array<Color,256> colors{};
    int tick=-1;
public:
    // CC 1 permanece activo aunque no se use la paleta opcional de LS 200.
    int colorTime=0;
    bool active()const{return tick>=0;}
    void stop(){tick=-1;colorTime=0;}
    void toggle(){tick=active()?-1:0;}
    void step(){
        colorTime=(colorTime+1)%half;
        if(active())tick=(tick+1)%(2*half);
    }
    int highlight()const{return active()?12:13;}
    const Color* apply(const Color* original){
        std::copy_n(original,colors.size(),colors.begin());
        isla::paletteCycle<163,164>(colors.data(),1+colorTime/ScriptClock::cycles(1));
        if(active()){
            colors[13]=original[tick<half?14:12];
            colors[10]=original[tick<half?12:14];
        }
        return colors.data();
    }
};
// Al subir al poste el jugador sale temporalmente de las cajas de navegación.
struct Pole {
    enum class Phase { Ground, Up, Perched, Down, Attach, Slide, Returning };
    Phase phase=Phase::Ground;
    int tick=0;
    bool far=false, automatic=false, returned=false, doorOpen=false;
    // LS 204 activa la clase 8 del poste por el que se sube. Al
    // cruzar, LS 203 conserva las clases de ambos extremos del cable.
    bool climbedFar=false;
    Point perch()const{return far?Point{153,51}:Point{248,73};}
    bool moving()const{return phase!=Phase::Ground&&phase!=Phase::Perched;}
    bool onTop()const{return phase==Phase::Up&&tick>=ScriptClock::cycles(25);}
    bool reachedCableEnd()const{return phase==Phase::Slide&&tick==ride.arrival;}
    // LS 206 intercepta solo los clics sobre la escena y devuelve la orden a SC 4.
    bool needsDescent(int object,int y)const{
        if(!object)return y>(far?55:109);
        return object!=(far?598:599)&&(object<602||object>605);
    }
    std::optional<Point> afterDescent;
    bool footstep=false;
    void start(Actor& hero,bool up,bool cross=false){
        automatic=cross;tick=0;afterDescent.reset();footstep=false;
        phase=up?Phase::Up:Phase::Down;
        hero.path.clear();
        hero.facing=up?Back:Left;
        hero.pose=up?6:4;
        hero.tick=0;
        hero.pos=up?(far?Point{154,66}:Point{264,128}):(far?Point{153,51}:Point{248,69});
    }
    // LS 204 reproduce ocho imágenes por tramo. Los controles de sonido no ocupan un ciclo.
    void climbFrame(Actor& hero,int frame){
        for(const auto& track:ladder.actions.at(4*6+Back)){
            if(track.layer!=3)continue;
            int visible=0;
            for(int i=0;i<int(track.frames.size());++i){
                if(track.frames[i]==-4){
                    if(visible==frame)footstep=true;
                    continue;
                }
                if(visible++==frame){hero.tick=i*5;return;}
            }
        }
    }
    void attach(Actor& hero){
        phase=Phase::Attach;tick=hero.tick=0;hero.pose=8;
        hero.facing=far?Front:Back;
    }
    // LS 203. Al alcanzar un vértice, la marcha continúa en la zona
    // siguiente dentro del mismo ciclo. La fracción se reinicia por tramo.
    struct CableRide {
        int zone=0,arrival=-1;
        Point point{},target{},velocity{};
        std::int64_t x=0,y=0;
        int scale()const{return scene.actorScale(scene.map.areas.at(zone),point.y);}
        void segment(int id,bool reverse){
            zone=id;
            const auto& corners=scene.map.areas.at(zone).corners;
            point=corners[reverse?0:2];
            target=corners[reverse?2:0];
            constexpr int unit=65536;
            x=point.x*unit;y=point.y*unit;
            int dx=target.x-point.x,dy=target.y-point.y;
            // WalkSpeed(16,4). Dividir en 16.16 antes de aplicar la escala.
            int divisor=std::max(std::abs(dx),4*std::abs(dy));
            auto speed=[&](int delta){
                return divisor?int(std::int64_t(delta)*16*unit/divisor)>>8:0;
            };
            velocity={speed(dx),speed(dy)};
        }
        void advance(bool reverse,int tick){
            for(;;){
                int size=scale();
                auto move=[&](std::int64_t& value,int speed,int end){
                    value+=speed*size;
                    int pixel=int(value>>16);
                    return speed<0?std::max(end,pixel):std::min(end,pixel);
                };
                point={move(x,velocity.x,target.x),move(y,velocity.y,target.y)};
                if(point!=target)return;
                if(zone==(reverse?15:10)){
                    arrival=tick+ScriptClock::cycles(1);
                    return;
                }
                segment(zone+(reverse?1:-1),reverse);
            }
        }
    } ride;
    int scale()const{
        if(phase==Phase::Slide)return ride.scale();
        return far?40:255;
    }
    bool step(Actor& hero){
        footstep=false;
        ++tick;
        if(phase==Phase::Attach){
            hero.tick=(tick/ScriptClock::cycles(1))*5;
            if(tick<ScriptClock::delay(60))return false;
            phase=Phase::Slide;tick=0;hero.pose=2;
            ride={};
            ride.segment(far?10:15,far);
        }
        if(phase==Phase::Slide){
            if(ride.arrival<0&&tick%ScriptClock::cycles(1)==0)ride.advance(far,tick);
            hero.pos=ride.point;
            // El actor se detiene antes de que WaitForActor reanude LS 203.
            // La última actualización de la marcha ya dibuja la pose de reposo.
            const bool stopped=ride.arrival>=0;
            const int start=stopped?ride.arrival-ScriptClock::cycles(1):0;
            hero.pose=stopped?3:2;
            hero.tick=((tick-start)/ScriptClock::cycles(1))*5;
            if(ride.arrival<0||tick<ride.arrival+ScriptClock::cycles(5))return false;
            far=!far;automatic=false;
            phase=Phase::Perched;hero.pos=perch();hero.facing=Front;hero.pose=hero.tick=0;
            if(!far&&!returned){returned=true;return true;}
            return false;
        }
        // Cada imagen permanece hasta la siguiente cesión de LS 204 o 205.
        // Las marcas de pisada solo se disparan al entrar en la imagen.
        if(tick%ScriptClock::cycles(1))return false;
        const int cycle=tick/ScriptClock::cycles(1);
        bool up=phase==Phase::Up;
        int local=up?cycle:cycle-1;
        if(local<24){
            int tier=local/8;
            hero.facing=Back;
            hero.pose=up?6:7;
            hero.pos=far?Point{154,up?66-4*tier:55+4*tier}:Point{264,up?128-20*tier:89+20*tier};
            if(up)climbFrame(hero,local%8);
            else hero.tick=(local%8)*5;
            return false;
        }
        if(up&&cycle==24){
            hero.pos.y-=far?4:20;
            hero.pose=4;hero.tick=0;hero.facing=Right;
            return false;
        }
        // LS 204 devuelve el traje normal antes de habilitar los clics sobre el poste.
        if(up&&cycle==25){
            hero.pos=perch();hero.facing=Left;hero.pose=hero.tick=0;
            return false;
        }
        phase=up?Phase::Perched:Phase::Ground;
        if(far)climbedFar=up;
        // LS 205 vuelve a activar las cajas antes de colocar al actor.
        // El límite del suelo queda un píxel por debajo del punto solicitado.
        hero.pos=up?perch():far?Point{154,67}:Point{264,129};
        hero.facing=up?Left:Front;
        hero.pose=hero.tick=0;
        if(up&&automatic)attach(hero);
        return false;
    }
};
inline const Hotspot* hit(Point p,bool far=false){
    for(auto& obj:scene.objects){
        if(!obj.contains(p))continue;
        switch(obj.id){
            case 602:case 603:return &obj;
            case 596:case 598:case 606:if(far)return &obj;break;
            case 597:case 599:case 600:case 604:case 605:if(!far)return &obj;break;
        }
    }
    return nullptr;
}
}
}
