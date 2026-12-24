#pragma once
#include "game/rooms/isla.hpp"
#include "game/cinematics/canon.hpp"
#include "engine/inventory/actions.hpp"
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"
#include "engine/navigation/crossing.hpp"

namespace lookout::departure {
constexpr bool onShip(Location room){
    using enum Location;
    return room==Cabin||room==Deck||room==Mast||room==Passage||room==Galley||room==Hold;
}

// OC 87 bloquea el paso 10. Se mantiene la conexión del escritorio por 8 y 9.
inline const Room& cabinWithChest(){
    static const WalkMap map=[]{
        auto result=cabin::scene.map;
        result.areas.at(10).flags|=128;
        for(int from:{0,1})for(auto& path:result.routes.at(from)){
            if(path.next==10&&path.first!=10)path.next=from==0?8:9;
        }
        return result;
    }();
    const auto& base=cabin::scene;
    static const Room scene{base.background,base.mask,base.colors,map,base.scaling,base.objects};
    return scene;
}

struct Supplies {
    // LS 200 de la bodega. Se reinicia al entrar, sin consumir el azar de los puzles.
    static constexpr int holdCycle=3;
    unsigned holdTick=0;
    isla::ScriptRandom holdRandom;
    // EN 0038 comprueba el bit 321 antes de escribirlo. Solo F8 lo activa.
    bool holdSmell=false;
    int smellDelay=0;
    void enterHold(){
        holdTick=0;
        smellDelay=holdSmell?holdCycle:0;
    }
    // LS 200 de la cocina sigue su propio ciclo aunque el actor cambie de ruta.
    unsigned galleyTick=0;
    void stepGalley(){galleyTick=galleyTick%6+1;}
    bool firstGalleyFrame()const{return galleyTick<=3;}
    int holdFrame()const{return holdTick?int((holdTick-1)/holdCycle):0;}
    bool stepHold(audio::Effects& effects){
        holdTick=holdTick%(3*holdCycle)+1;
        if((holdTick-1)%holdCycle==0){
            switch(holdRandom(3)){
                case 0:effects.play(sounds::effect0065);break;
                case 1:effects.play(sounds::effect0063);break;
                case 2:effects.play(sounds::effect0064);break;
            }
        }
        return smellDelay>0&&--smellDelay==0;
    }
    bool pantry=false,cereal=false,prize=false,identified=false;
    bool cupboard=false,moved=false,open=false,paper=false;
    // OC 83 espera el mensaje del papel antes de agacharse por la canela.
    // Una vez terminada la escena, el bit guardado vuelve a representar ambas recogidas.
    static constexpr int chestGesture=ScriptClock::delay(20);
    int chestDelay=0;
    bool hasCinnamon()const{return paper&&!chestDelay;}
    bool flag=false,pan=false,locker=false,wine=false,holdRope=false;
    bool reading=false,carryingBox=false;
    // OC 87, 003F–006D. La imagen del hueco cambia en la segunda
    // cesión, y el suelo solo se bloquea después de soltar el baúl.
    int carryTick=0,turnTick=-1;
    isla::WalkCycle carryWalk;
    void startCarrying(Actor& hero){
        carryingBox=true;
        carryTick=0;turnTick=-1;carryWalk={};
        hero.facing=Right;hero.tick=hero.pose=0;hero.walkFrame=-1;
    }
    bool carryStep(Actor& hero){
        ++carryTick;
        if(carryTick<12)return false;
        if(carryTick==12){
            const auto& map=cabin::scene.map;
            hero.path=isla::AreaPath{}.plan(map,hero.pos,isla::scriptFloor(map,{156,123}));
            // La primera zancada cae en el ciclo de walkActorTo.
            carryWalk.step(hero);
            carryWalk.step(hero);
        }
        if(turnTick<0){
            carryWalk.step(hero);
            if(hero.path.empty())turnTick=carryTick+3;
        }
        if(carryTick==turnTick)hero.facing=Front;
        if(turnTick<0||carryTick<turnTick+30)return false;
        carryingBox=false;moved=true;
        hero.tick=hero.pose=0;hero.walkFrame=-1;
        return true;
    }
    int carryPose()const{return carryTick<12?10:turnTick>=0&&carryTick>=turnTick+6?11:0;}
    Actor::OverlayTime carryAge()const{
        return Actor::OverlayTime::script(carryPose()==11?carryTick-turnTick-6:carryTick);
    }
    int recipeBlack=0;
    int chewing=0;
    Point crunchAt{};
    static constexpr int crunchPeriod=ScriptClock::delay(10);
    static constexpr int crunchTail=ScriptClock::delay(30);
    static constexpr int crunchSeries=10*crunchPeriod+crunchTail;
    bool crunchVisible()const{return chewing>crunchTail&&chewing<=crunchSeries;}
    bool fuse=false,loaded=false,flame=false;
    int cuts=0,burning=0,blast=0,launch=0;
    // BB80 y BAF6 ocultan y muestran sin reiniciar el traje 81. EX 19
    // detiene la cuenta de LS 251, pero el actor conserva su siguiente celda.
    int fusePose=0;
    static constexpr int loopEnd=CannonTiming::spark+11*CannonTiming::cycle;
    void leaveDeck(){
        using T=CannonTiming;
        if(burning){
            int drawn=(burning+T::cycle-2)/T::cycle;
            if(burning<=T::spark+1)fusePose=1+std::min(T::spark-T::cycle,drawn*T::cycle);
            else fusePose=1+T::spark+(drawn*T::cycle-T::spark)%(loopEnd-T::spark);
        }
        burning=blast=0;
    }
    void resumeFuse(){
        if(!fusePose||fusePose==CannonTiming::spark)return;
        if(++fusePose>loopEnd)fusePose=CannonTiming::spark+1;
    }
    int fuseAge()const{return burning?burning:fusePose;}
    int rigging=0,loading=0;
    bool preparingCannon()const{return rigging||loading;}
    int burnt=0;
    static int burnBit(int id){
        // OC 179. El orden forma parte del formato de la partida.
        constexpr int ids[]={80,81,91,92,449,721,729,670,683};
        for(int i=0;i<9;++i)if(ids[i]==id)return 1<<i;
        return 0;
    }
    // Durante la cuenta atrás el jugador todavía puede actuar.
    bool busy()const{return reading||carryingBox||chestDelay||chewing||blast||launch||preparingCannon();}
    std::string encode()const{
        std::string bits;
        for(bool item:{pantry,cereal,prize,identified,cupboard,moved,open,paper,flag,pan,locker,wine})
            bits+=item?'1':'0';
        if(holdRope)bits+='1';
        // El prefijo de 12 o 13 bits se conserva para las partidas antiguas.
        if(fuse||loaded||flame||cuts||burnt){
            bits+='@';
            for(bool item:{fuse,loaded,flame})bits+=item?'1':'0';
            bits+=char('0'+std::clamp(cuts,0,5));
            for(int i=0;i<9;++i)bits+=(burnt&(1<<i))?'1':'0';
            if(fusePose)bits+='F'+std::to_string(fusePose);
        }
        return bits;
    }
    bool decode(std::string_view bits,bool aboard){
        auto separator=bits.find('@');
        auto extra=separator==bits.npos?std::string_view{}:bits.substr(separator+1);
        bits=bits.substr(0,separator);
        fusePose=0;
        if(separator!=bits.npos){
            if(extra.size()>13){
                auto tail=extra.substr(13);
                if(tail.size()<2||tail.size()>4||tail.front()!='F'||tail[1]=='0'||
                   tail.substr(1).find_first_not_of("0123456789")!=bits.npos||extra.front()!='1')return false;
                for(char ch:tail.substr(1))fusePose=10*fusePose+ch-'0';
                if(fusePose>loopEnd)return false;
                extra=extra.substr(0,13);
            }
            if(!aboard||extra.size()!=13||extra.substr(0,3).find_first_not_of("01")!=bits.npos
               ||extra[3]<'0'||extra[3]>'5'||extra.substr(4).find_first_not_of("01")!=bits.npos)return false;
            if(extra.find_first_not_of('0')==bits.npos)return false;
        }
        holdRope=bits.size()==13&&bits.back()=='1';
        if(holdRope){
            if(!aboard)return false;
            bits.remove_suffix(1);
        }
        if(bits.size()!=12||bits.find_first_not_of("01")!=bits.npos)return false;
        if(!aboard&&bits.find('1')!=bits.npos)return false;
        int i=0;
        for(bool* item:{&pantry,&cereal,&prize,&identified,&cupboard,&moved,&open,&paper,&flag,&pan,&locker,&wine})
            *item=bits[i++]=='1';
        chestDelay=rigging=loading=burning=blast=launch=cuts=burnt=0;
        fuse=loaded=flame=false;
        if(!extra.empty()){
            fuse=extra[0]=='1';loaded=extra[1]=='1';flame=extra[2]=='1';
            cuts=extra[3]-'0';
            for(int b=0;b<9;++b)if(extra[4+b]=='1')burnt|=1<<b;
            if((fuse&&!cuts)||(cuts&&!holdRope)||flame!=(burnt!=0))return false;
        }
        return (!prize||cereal)&&(!identified||prize)&&(!cupboard||prize)&&(!moved||prize)
            &&(!open||moved)&&(!paper||moved);
    }
    void eat(){
        if(prize||chewing)return;
        // OC 182, 00C6–0144. La recogida desde la despensa cede una
        // vez más. Las otras dos cesiones preceden a la primera frase.
        chewing=crunchSeries+ScriptClock::cycles(cereal?2:3);
        cereal=true;
    }
    bool chew(Point feet,isla::ScriptRandom& random){
        if(!chewing)return false;
        --chewing;
        if(crunchVisible()&&(crunchSeries-chewing)%crunchPeriod==0)
            crunchAt={feet.x+random(21)-10,feet.y+random(21)-60};
        return !chewing;
    }
    const Hotspot* hit(const Room& room,Point p,bool pen,bool ink)const{
        // La caja y el baúl se superponen con sus respectivos armarios.
        const Hotspot* parent=nullptr;
        for(auto& obj:room.objects){
            if(!obj.contains(p))continue;
            switch(obj.id){
                case 81:if(!pen)return &obj;break;
                case 88:if(pen&&!ink)return &obj;break;
                case 83:if(moved)return &obj;break;
                case 85:case 181:parent=&obj;break;
                case 87:if(cupboard&&!moved)return &obj;break;
                case 182:case 969:if(pantry&&!cereal)return &obj;break;
                case 183:if(!pan)return &obj;break;
                case 251:if(!flag)return &obj;break;
                case 95:if(!holdRope)return &obj;break;
                // OC 108 y 951 conservan una zona activa de 8 × 8 en
                // (0,16) hasta que pickupObject les asigna la clase 24.
                case 108:if(!wine)return &obj;break;
                case 951:if(!flame)return &obj;break;
                case 260:if(fuse)return &obj;break;
                case 179:case 264:case 265:return &obj;
                case 94:case 176:case 82:case 89:case 90:case 93:case 96:case 97:case 98:case 106:case 107:
                case 109:case 110:case 111:case 112:case 165:case 184:case 250:
                case 261:case 262:case 266:case 267:return &obj;
            }
        }
        return parent;
    }
    void scroll(Screen& s)const{
        auto& page=recipe::scene;
        Screen::FullScreen view(s,page.colors,page.mask);
        s.background(page.background,0);
        int i=0;
        for(auto& line:lines.at("recipe")){
            int x=i>=4&&i<=16?74:(320-s.textWidth(line))/2;
            s.label(line,{x,25+i*8},0);
            ++i;
        }
    }
    void draw(Screen& s,Location location,int tick)const{
        using enum Location;
        if(location==Cabin){
            // OC 83 deja activos ambos objetos al recogerlos. Comparten la
            // misma posición y la sala los dibuja en orden inverso.
            if(paper){
                if(hasCinnamon())s.tile(cabin::img904,{8,8},0);
                s.tile(cabin::img91,{8,8},0);
            }
            if(cupboard){
                s.tile(cabin::img85,{264,80},0);
                s.tile(cabin::img86,{280,80},0);
                if(moved||(carryingBox&&carryTick>=6))s.tile(cabin::img87,{280,96},0);
            }
            if(moved)s.tile(open?cabin::img84:cabin::img83,{144,112},0);
        }else if(location==Galley){
            bool phase=firstGalleyFrame();
            s.tile(phase?galley::img177:galley::img178,{176,96},0);
            s.tile(phase?galley::img179:galley::img180,{184,112},0);
            if(pantry){
                s.tile(galley::img181,{48,40},0);
                if(cereal)s.tile(galley::img182,{72,72},0);
            }
            if(pan)s.tile(galley::img183,{88,96},0);
        }else if(location==Hold){
            static constexpr Bitmap right[]={hold::img99,hold::img100,hold::img101};
            static constexpr Bitmap left[]={hold::img102,hold::img103,hold::img104};
            s.tile(right[holdFrame()],{248,88},0);
            s.tile(left[holdFrame()],{64,112},0);
            if(holdRope)s.tile(hold::img95,{200,120},0);
            if(locker)s.tile(hold::img96,{272,112},0);
        }
        else if(location==Mast&&!flag)Actor{banner,{151,67},Front,{},tick,6}.render(s,0,255,false);
    }
};
}
