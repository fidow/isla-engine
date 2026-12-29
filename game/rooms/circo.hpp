#pragma once
#include "game/rooms/cocina.hpp"
#include "game/objects/doblones.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::circus {
enum class Phase {
    Enter, Interrupt, Approach, Offer, Price, Helmet, Give, ShowItem, TryOn, Approval, RemovePan, Follow, WalkAcross,
    AtCannon, Echo, CallOut, EchoPause, Prepare, FaceFront, Perform, Flight, Landed, Relief, Check, Answer, Pay, Farewell, Exit
};
struct Show {
    static constexpr int fee=478;
    static constexpr int cycle=ScriptClock::cycles(1);
    // Antes de LS 208, LS 207 cede tres veces y otras seis tras el giro.
    // TIMER_NEXT=1 en LS 208. A 2750 ciclos, la copia presenta una pareja
    // de posiciones cada tres cuadros de vídeo (9 pasos por 7 saltos).
    // Después del último se restauran las poses y LS 207 reanuda el diálogo.
    static constexpr int startRun=9*cycle,endRun=45,turnAfterRun=50;
    bool heard=false,agreed=false,paid=false;
    Phase phase=Phase::Enter;
    Actor alfredo{brothers,{100,110},Right},bill{brothers,{115,110},Left};
    Actor airborne{stunt,{239,36},Front};
    Dialogue lines,argument,echo;
    int ticks=0,flame=0,flicker=0,dispute=0;
    bool music=true;
    void change(Phase next){phase=next;ticks=0;}
    // LS 205–207 fijan las coordenadas incluso mientras se mueve la cámara.
    // Las respuestas a un objeto, el eco de Guybrush y sus opciones normales
    // usan la posición del actor. X=0 indica que no hay Pos explícito.
    static Point fixed(Cue cue,int who){
        using enum Cue;
        if((cue>=discussion1&&cue<=discussion10)||(cue>=argument1&&cue<=argument23))return {80,30};
        if(cue>=ready1&&cue<=relief2)return {240,who==3?64:40};
        if((cue>=question1&&cue<=reward4)||(cue>=farewell1&&cue<=farewell10))return {who==4?110:80,35};
        if(cue>=welcome1&&cue<=follow2&&who!=1)return {who==3?148:219,58};
        return {};
    }
    void say(Cue cue,int who=3){
        int center=fixed(cue,who).x;
        if(!center)center=who==3?alfredo.pos.x-64:who==4?bill.pos.x-64:cue==Cue::echo1?215:179;
        for(auto text:script.at(cue)){
            // SC 14 lee el verbo de LS 207, 0B9A. En la voz, FE 08 y su
            // sangría cuentan para el reloj sin forzar otra línea ni dibujarse.
            if(cue==Cue::haveHelmet){
                constexpr std::u32string_view indent=U"\n     ";
                auto split=text.find(indent);
                if(split!=text.npos){
                    text.erase(split,indent.size());
                    int count=Screen::speechCharacters(prologue::smallFont,text,Screen::fixedSpeechWidth(center));
                    lines.say(Voice::Player,std::move(text),who,0,int(cue),1,count+int(indent.size()));
                    continue;
                }
            }
            auto at=text.find(U"{pago}");
            if(at!=text.npos){
                auto amount=std::to_string(fee);
                text.replace(at,6,std::u32string(amount.begin(),amount.end()));
            }
            if(cue>=Cue::pitch1&&cue<=Cue::pitch27){
                // LS 207, 045C–08D8. Las primeras 19 frases se reemplazan por
                // reloj. En 0724 y 0750 se añaden ocho cesiones entre giros.
                int count=Screen::speechCharacters(prologue::smallFont,text,Screen::fixedSpeechWidth(center));
                int span=cue<=Cue::pitch19?ScriptClock::delay(60):TextSpeed::ticks(count)+cycle;
                if(cue==Cue::pitch16||cue==Cue::pitch17)span+=8*cycle;
                lines.say(Voice::Other,std::move(text),who,span,int(cue),1,count);
                if(cue==Cue::pitch21)lines.say(Voice::Other,{},0,ScriptClock::delay(60),int(cue));
                continue;
            }
            lines.sayWrapped(who==1?Voice::Player:Voice::Other,std::move(text),prologue::smallFont,
                             Screen::fixedSpeechWidth(center),who,0,int(cue));
        }
    }
    void exchange(Cue first,Cue last,int actor=3){
        for(int i=int(first);i<=int(last);++i){
            say(Cue(i),actor);
            actor=7-actor;
        }
    }
    void start(Actor& hero,Screen& screen){
        change(Phase::Enter);
        music=true;dispute=0;flame=-1;flicker=0;
        lines.clear();argument.clear();echo.clear();
        // LS 204 reinicia ambos actores incluso al volver tras rechazar la oferta.
        alfredo.path.clear();bill.path.clear();
        alfredo.tick=bill.tick=0;
        alfredo.pose=0;bill.pose=8;
        recipient=3;shownItem=-1;
        alfredo.pos={100,110};bill.pos={115,110};
        alfredo.facing=Right;bill.facing=Left;
        hero.pos=approach616;hero.walk(walkmap,{243,135});
        screen.camera=64;
        if(!heard)exchange(Cue::discussion1,Cue::discussion10);
    }
    std::vector<Cue> options()const{
        using enum Cue;
        if(!lines.empty())return {};
        switch(phase){
        case Phase::Interrupt:return {attention1,attention2,attention3,attention4,attention5};
        case Phase::Offer:return {accept,price,refuse};
        case Phase::Price:return {deal,decline};
        case Phase::Helmet:return {noHelmet,haveHelmet};
        case Phase::Answer:return {dazed1,dazed2};
        default:return {};
        }
    }
    void select(int n){
        using enum Cue;
        auto items=options();
        if(n<0||n>=int(items.size()))return;
        auto choice=items[n];
        if(phase==Phase::Answer){
            say(n?answer2:answer1,1);
            exchange(reward1,reward4);
            change(Phase::Pay);
            return;
        }
        say(choice,1);
        switch(phase){
        case Phase::Interrupt:argument.clear();change(Phase::Approach);break;
        case Phase::Offer:case Phase::Price:
            if(choice==price){say(offer);change(Phase::Price);}
            else if(choice==refuse||choice==decline)change(Phase::Exit);
            else{
                agreed=true;
                if(choice==accept)say(payment);
                say(helmet);change(Phase::Helmet);
            }
            break;
        case Phase::Helmet:
            if(choice==haveHelmet){exchange(request1,request5,4);change(Phase::Give);}
            else{exchange(need1,need5,4);change(Phase::Exit);}
            break;
        default:break;
        }
    }
    void skip(){
        lines.clear();
        if(phase==Phase::Enter)argument.clear();
        // LS 207, 0E43–0EC3. La omisión detiene también el guion del eco.
        if(phase==Phase::Echo||phase==Phase::CallOut||phase==Phase::EchoPause)change(Phase::Prepare);
    }
    bool inventory()const{return phase==Phase::Give&&!lines.blocksInput();}
    // SC 3 y las descripciones sin cutscene mantienen disponibles los verbos.
    void comment(const Actor& hero,const Screen& screen,const std::u32string& text){
        lines.sayInterruptible(Voice::Player,text,1,-1);
        lines.wrapCurrent(prologue::smallFont,screen.actorSpeechWidth(hero.pos));
    }
    bool freezesScripts()const{
        // LS 207 (0010, 0DC1 y 1189) y LS 200 (0039).
        return (phase==Phase::Enter&&!argument.empty())||
            (phase>=Phase::TryOn&&phase<=Phase::RemovePan)||
            (phase>=Phase::Follow&&phase<=Phase::Check)||
            (phase==Phase::Answer&&!lines.empty())||phase==Phase::Farewell;
    }
    // LS 210, 0000–003F. La cacerola 333 llega como Kitchen::Pan.
    // El resultado equivale al bit 103. La rutina corta no cambia el traje.
    // LS 207 instala LS 200, que intercala la espera y la aprobación entre poses.
    static constexpr int poseSteps=5*cycle;
    bool helmetStep(int item,int brother,Actor& hero,int elapsed){
        if(item!=Kitchen::Pan){
            if(elapsed==0)say(Cue::invalid,brother);
            return false;
        }
        if(elapsed==0||elapsed==poseSteps){
            hero.pose=elapsed==0?6:7;
            hero.tick=0;
        }
        return elapsed>=2*poseSteps;
    }
    // LS 200. Al dar un objeto responde el hermano señalado. Usar la
    // cacerola desde el inventario lleva a la misma demostración.
    int recipient=3,shownItem=-1;
    int brotherAt(Point world)const{
        // LS 200, actorFromPos. Durante la entrega ambos están en Y=138, a escala completa.
        // Las capas marcan franjas de ocho píxeles y comparten los límites verticales.
        auto hit=[&](const Actor& actor){
            Point offset{};
            int top=144,bottom=-1;
            bool strip=false;
            for(int index:actor.sampleLayers(actor.costume))if(index>=0){
                auto cell=actor.costume.cells.at(index).positioned(offset);
                const bool mirror=actor.facing==Left&&!actor.costume.keepOrientation;
                const int left=actor.pos.x+(mirror?-cell.x-cell.w:cell.x);
                strip|=world.x/8>=left/8&&world.x/8<=(left+cell.w)/8;
                top=std::min(top,actor.pos.y+cell.y);
                bottom=std::max(bottom,actor.pos.y+cell.y+cell.h);
            }
            return strip&&world.y>=top&&world.y<=bottom;
        };
        return hit(alfredo)?3:hit(bill)?4:0;
    }
    void give(int item,Kitchen& food,Actor& hero,int brother=3){
        if(!inventory()||item==-1)return;
        if(item>=Kitchen::Meat&&item<=Kitchen::Fish&&food.place[item]!=Kitchen::Bag)return;
        food.selected=food.usingItem=-1;
        lines.clear();
        recipient=brother;shownItem=item;
        hero.walk(walkmap,{243,135});
        change(Phase::ShowItem);
    }
    void click(Point p,Screen& screen,Actions& actions,Kitchen& food,Actor& hero,bool secondary,
               std::span<const InventorySlot> slots){
        if(lines.blocksInput()){lines.advance();return;}
        if(!inventory())return;
        auto reset=[&](){food.selected=food.usingItem=-1;actions.selected=Verb::Walk;};
        auto button=Actions::hit(p);
        if(button>=0){reset();actions.selected=verbs[button].verb;return;}
        for(const auto& slot:slots)if(slot.contains(p)){
            if(secondary||actions.selected==Verb::Look){
                if(slot.id>=Kitchen::Meat&&slot.id<=Kitchen::Fish)
                    comment(hero,screen,Kitchen::description(slot.id).front());
                reset();return;
            }
            if(actions.selected==Verb::Use){
                if(slot.id==Kitchen::Pan)give(slot.id,food,hero);
                reset();return;
            }
            if(actions.selected==Verb::Give)food.selected=slot.id;
            return;
        }
        if(p.y<0||p.y>=144||p.x<0||p.x>=320)return;
        Point world{p.x+screen.camera,p.y};
        if(scene.find(world)&&actions.selected==Verb::Walk){change(Phase::Exit);return;}
        int actor=brotherAt(world);
        if(actor&&actions.selected==Verb::Give){
            for(const auto& slot:slots)if(slot.id==food.selected){
                give(slot.id,food,hero,actor);break;
            }
        }
        reset();
    }
    bool step(Actor& hero,Screen& screen,Town& town,Kitchen& food,Purse& purse,audio::Effects& effects){
        using enum Cue;
        // LS 201 espera entre 6 y 16 unidades a 60 Hz antes de cada cambio.
        if(!flicker)flicker=ScriptClock::delay(6+town.random(11));
        if(!--flicker)flame=town.random(3);
        hero.step();alfredo.step();bill.step();
        lines.step();echo.step();
        // LS 207, 0E0C. Guybrush aún lleva el traje normal.
        if(phase==Phase::Follow&&!lines.empty()&&lines.current().pose==4&&hero.pose!=8){
            hero.pose=8;hero.tick=0;
        }
        // LS 207 (01FD) arranca LS 205 antes de habilitar el menú.
        if(phase==Phase::Interrupt||(phase==Phase::Enter&&lines.empty()&&hero.path.empty())){
            argument.step();
            if(argument.empty()){
                // LS 205. Cada grupo termina con la misma réplica. El cuarto sólo la repite.
                static constexpr int cycle[]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,22,23,
                                              15,16,22,23,17,18,19,20,21,22,23,22,23};
                int line=cycle[dispute];
                auto cue=Cue(int(argument1)+line-1);
                for(const auto& text:script.at(cue))
                    argument.sayWrapped(Voice::Other,text,prologue::smallFont,Screen::fixedSpeechWidth(80),
                                        line%2&&line!=21?3:4,0,int(cue));
                dispute=(dispute+1)%int(std::size(cycle));
            }
        }
        if(phase>=Phase::WalkAcross)screen.camera+=std::clamp(112-screen.camera,-4,4);
        if(phase==Phase::Pay&&!lines.empty()&&lines.current().pose==3)music=true;
        // LS 209 interrumpe la discusión. LS 207 y 208 siguen mientras habla Guybrush.
        if(phase==Phase::Approach){
            ++ticks;
            if(ticks==3*cycle)alfredo.facing=bill.facing=Front;
            if(ticks>startRun&&ticks<=endRun){
                int moved=1+(7*(ticks-startRun-1)+3)/9;
                alfredo.pos={100+8*moved,110+2*moved};
                bill.pos={115+12*moved,110+2*moved};
            }
            if(ticks<turnAfterRun)return false;
            alfredo.facing=Right;bill.facing=Left;hero.facing=Front;
            // 03F1 no espera a que se agote la frase elegida en LS 209.
            lines.clear();
        }
        if(!lines.empty())return false;
        ++ticks;
        switch(phase){
        case Phase::Enter:
            // EN 51 trae al actor desde 616 mirando a la izquierda. LS 207
            // no ordena el giro 246 hasta acabar la carrera de los hermanos.
            if(hero.path.empty()){hero.facing=Left;change(Phase::Interrupt);}
            break;
        case Phase::Approach:
            if(heard)exchange(welcome1,welcome2);
            else {exchange(pitch1,pitch21);exchange(pitch22,pitch27);}
            heard=true;
            if(agreed){say(helmet);change(Phase::Helmet);}
            else change(Phase::Offer);
            break;
        case Phase::ShowItem:
            if(!hero.path.empty()){ticks=0;break;}
            hero.facing=Front;
            if(ticks<1+2*cycle)break; // Dos cesiones después de girarse.
            helmetStep(shownItem,recipient,hero,0);
            change(shownItem==Kitchen::Pan?Phase::TryOn:Phase::Give);
            shownItem=-1;
            break;
        case Phase::TryOn:
            // Cinco cesiones y una espera de 30 unidades a 60 Hz.
            if(ticks==poseSteps+ScriptClock::delay(30)){say(valid,4);change(Phase::Approval);}
            break;
        case Phase::Approval:
            helmetStep(Kitchen::Pan,recipient,hero,poseSteps);
            change(Phase::RemovePan);
            break;
        case Phase::RemovePan:
            if(helmetStep(Kitchen::Pan,recipient,hero,poseSteps+ticks)){
                hero.pose=0;hero.tick=0;exchange(follow1,follow2);change(Phase::Follow);
            }
            break;
        case Phase::Follow:
            bill.walk(walkmap,{360,125});alfredo.walk(walkmap,{396,143});
            hero.walk(walkmap,{315,120});hero.pose=6;change(Phase::WalkAcross);break;
        case Phase::WalkAcross:
            if(hero.path.empty()){hero.facing=Front;hero.pose=0;}
            if(bill.path.empty())bill.facing=Left;
            if(hero.path.empty()&&alfredo.path.empty()&&bill.path.empty()){
                alfredo.facing=Back;change(Phase::AtCannon);
            }
            break;
        case Phase::AtCannon:
            if(ticks==3*cycle){exchange(ready1,ready3);change(Phase::Echo);}
            break;
        case Phase::Echo:
            if(ticks==1)hero.walk(walkmap,{327,121});
            else if(hero.path.empty()){
                hero.facing=Right;say(echo1,1);change(Phase::CallOut);
            }
            break;
        case Phase::CallOut:
            change(Phase::EchoPause);break;
        case Phase::EchoPause:
            // LS 202 termina al imprimir la segunda línea, sin esperar a que desaparezca.
            if(ticks==4*cycle){
                echo.sayWrapped(Voice::Other,script.at(echo2).front(),prologue::smallFont,Screen::fixedSpeechWidth(160));
                change(Phase::Prepare);
            }
            break;
        case Phase::Prepare:
            // LS 207 (0ECF) pide (318,122). CE06 trunca la proyección
            // en la rampa de la caja 1 y el actor se detiene en (317,122).
            if(ticks==1)hero.walk(walkmap,scriptFloor(walkmap,{318,122}).point);
            else if(hero.path.empty()){
                hero.facing=Front;change(Phase::FaceFront);
            }
            break;
        case Phase::FaceFront:
            // LS 207 espera tres ciclos antes de iniciar LS 203.
            if(ticks==3*cycle){hero.tick=0;hero.pose=8;change(Phase::Perform);}
            break;
        case Phase::Perform:
            if(ticks==29*cycle){
                hero.tick=0;hero.pose=9;music=false;
                effects.play(sounds::effect0061);
            }
            if(ticks==34*cycle){
                airborne.tick=0;airborne.pos={239,36};airborne.pose=10;change(Phase::Flight);
            }
            break;
        case Phase::Flight:{
            constexpr Point arc[]={{239,36},{225,36},{209,39},{188,44},{170,48}};
            // LS 203. El efecto de caída empieza al quinto ciclo.
            if(ticks%cycle)break;
            int frame=ticks/cycle;
            if(frame<5){
                airborne.tick=5*frame;airborne.pos=arc[frame];
            }else if(frame==5){
                effects.stop(sounds::effect0061);
                effects.play(sounds::effect0062);
            }else if(frame>=8&&frame<=12){
                int t=frame-7;
                airborne.pos={170,50+t*(t+1)/2};
            }else if(frame>=13&&frame<=20)airborne.pos.y+=5;
            else if(frame==21){airborne.pose=11;airborne.tick=0;}
            else if(frame==22){
                food.place[Kitchen::Pan]=Kitchen::Consumed;
                change(Phase::Landed);
            }
            break;
        }
        case Phase::Landed:
            if(ticks==5*cycle){exchange(relief1,relief2);change(Phase::Relief);}
            break;
        case Phase::Relief:
            alfredo.walk(walkmap,{150,115});bill.walk(walkmap,{190,115});change(Phase::Check);break;
        case Phase::Check:
            if(alfredo.path.empty()&&bill.path.empty()){
                alfredo.facing=Right;bill.facing=Left;
                exchange(question1,question2);change(Phase::Answer);
            }
            break;
        case Phase::Pay:
            if(!paid){purse.change(fee,0);paid=true;}
            music=true;exchange(farewell1,farewell10);change(Phase::Farewell);break;
        case Phase::Farewell:case Phase::Exit:
            hero.pose=0;music=false;argument.clear();return true;
        default:break;
        }
        return false;
    }
    // LS 204. Las dos series del traje 27 reinician la boca con cada frase.
    Actor brotherFrame(int id,const Page* line)const{
        auto frame=id==3?alfredo:bill;
        bool approaching=phase==Phase::Approach&&ticks>startRun&&ticks<=endRun;
        bool talking=line&&line->pose==id;
        if(approaching||!frame.path.empty())frame.pose=id==3?2:7;
        else if(talking){
            frame.pose=id==3?4:9;
            frame.tick=5*((line->initial-line->duration)/cycle);
        }else frame.pose=id==3?3:8;
        return frame;
    }
    static int brotherScale(const Actor& actor){
        // El traje 27 sigue la escala de la pista también en los saltos de LS 208.
        const auto& area=walkmap.areas.at(nearest(walkmap,actor.pos).area);
        return scene.actorScale(area,actor.pos.y);
    }
    static Actor helmetFrame(const Actor& hero){
        auto gesture=hero;
        gesture.tick=5*std::min(4,hero.tick/cycle);
        return gesture;
    }
    void draw(Screen& screen,const Actor& hero){
        screen.palette=scene.colors;screen.mask=scene.mask;
        screen.background(background,0);
        const Bitmap flames[]={flame613,flame614,flame615};
        if(flame>=0)screen.tile(flames[flame],{72,48},0);
        auto& current=phase==Phase::Interrupt?argument:lines;
        auto line=current.empty()?nullptr:&current.current();
        int glance=0;
        if(line&&line->cue>=int(Cue::pitch1)&&line->cue<=int(Cue::pitch27)){
            // Las acciones 7 y 8 miran al hermano que está hablando.
            auto cue=Cue(line->cue);
            int age=line->initial-line->duration;
            glance=line->pose==3?7:8;
            if(cue==Cue::pitch16&&age>=8*cycle)glance=7;
            if(cue==Cue::pitch17&&age>=5*cycle&&age<5*cycle+ScriptClock::delay(60))glance=8;
            if(cue<=Cue::pitch19&&age>=TextSpeed::ticks(line->characters()))line=nullptr;
        }
        int who=line?line->pose:0;
        auto left=brotherFrame(3,line);
        auto right=brotherFrame(4,line);
        bool alfredoInFront=phase==Phase::WalkAcross&&alfredo.pos.y>hero.pos.y;
        if(!alfredoInFront)left.render(screen,0,brotherScale(left),false);
        auto colors=std::array<Color,256>{};
        std::copy_n(scene.colors,256,colors.begin());
        colors[brothersSheet.colors[5]]=scene.colors[2];
        colors[brothersSheet.colors[13]]=scene.colors[10];
        screen.palette=colors.data();
        right.render(screen,0,brotherScale(right),false);
        screen.palette=scene.colors;
        if(phase>=Phase::Flight&&phase<=Phase::Farewell)
            airborne.render(screen,0,255,false);
        if(phase==Phase::TryOn||phase==Phase::Approval||phase==Phase::RemovePan){
            // Las dos pistas del traje 40 contienen cinco imágenes sin bucle.
            helmetFrame(hero).render(screen,0,255,false,false,&stunt);
        }else if(phase==Phase::Perform||(phase==Phase::Flight&&ticks<3*cycle)){
            // Las últimas tres celdas del humo coinciden con el actor 11 en el aire.
            auto cannon=hero;
            cannon.tick=5*(phase==Phase::Flight?5+ticks/cycle:hero.tick/cycle);
            cannon.render(screen,0,255,false,false,&stunt);
        }else if(phase<Phase::Flight||phase==Phase::Exit){
            auto& area=walkmap.areas.at(nearest(walkmap,hero.pos).area);
            hero.render(screen,0,scene.actorScale(area,hero.pos.y),area.depth,who==1,nullptr,glance);
        }
        if(alfredoInFront)left.render(screen,0,brotherScale(left),false);
        // LS 202 imprime la respuesta del eco con el narrador 255.
        if(!echo.empty())screen.fixedSpeech(echo.current().text,160,8,15);
        if(who){
            Point foot=who==3?alfredo.pos:who==4?bill.pos:hero.pos;
            Point pos=fixed(Cue(line->cue),who);
            int ink=who==3?13:who==4?10:15;
            if(pos.x)screen.fixedSpeech(line->text,pos.x,pos.y,ink);
            else screen.actorSpeech(line->text,foot,ink);
        }
    }
};
}
