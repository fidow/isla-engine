#pragma once
#include "game/cinematics/mono.hpp"
#include "game/dialogues/respuestas.hpp"
#include "game/rooms/archipielago.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::departure {
struct Landing {
    CaveLighting lights;
    enum Stage { Free, Flight, Title, Approach, Dance, Calls, Retreat, Arrival, Wait, Speech, Exit, Buried, Rise };
    Stage stage=Free;
    static constexpr int callTime=isla::ScriptClock::delay(20); // LS 202, sala 20.
    // SC 104, 0080–00D6. La altura se presenta antes de restar la velocidad.
    // La escala aumenta en 3, 4, 5… antes de presentar cada cuadro.
    struct SeaFlight {
        static constexpr int cycle=isla::ScriptClock::cycles(1);
        int y=95,scale=4;
        bool advance(int frame){
            int next=scale+frame+3;
            if(next>255)return false;
            y-=(frame-1)/2;
            scale=next;
            return true;
        }
        void draw(Screen& screen,int frame)const{
            auto& seaRoom=sea::scene;
            screen.camera=0;
            screen.palette=seaRoom.colors;
            screen.mask=seaRoom.mask;
            screen.background(seaRoom.background,0);
            Actor{islandFlight,{164,y},Front,{},5*(frame/cycle),6}.render(screen,0,scale,0);
        }
    } flight;
    int tick=0,speech=0,pending=0,selectedItem=0;
    // LF 20, EN y LS 201. La acción 7 sustituye a la 6 durante veinte ciclos.
    Actor sandActor(Point pos)const{
        return {buried,pos,Front,{},5*(tick/isla::ScriptClock::cycles(1)),stage==Rise?7:6};
    }
    bool mintsGiven=false;
    int mintTicks=0;
    int giftTicks=0,hermanItem=0,keyTicks=0;
    bool waitingForKey=false;
    bool beforeReply()const{return giftTicks||mintTicks||keyTicks||atlas.fortHint;}
    // SC 93. Las ofertas sin intercambio dejan la propiedad intacta.
    void offerHerman(Actor& hero,Location room){
        if(room==Location::Pond&&selectedItem==583){
            // SC 2 en 0230–0237 intenta Coger antes de Dar. El rechazo
            // de OC 583 cancela la segunda orden sin llegar a SC 93.
            selectedItem=0;pending=583;order=Verb::Take;
            for(auto& obj:pond::scene.objects)if(obj.id==583)atlas.walk(hero,room,obj.approach);
            return;
        }
        if(remoteBeach(room)){
            // SC 2, 00BE. Dar a un actor exige acercarse antes de SC 93.
            // El destino en la playa está a 36 píxeles por el lado de llegada.
            auto target=atlas.visitor.pos;
            target.x+=hero.pos.x<target.x?-36:36;
            pending=7;order=Verb::Give;
            auto& motion=atlas.entryWalk.emplace();
            motion.reset(hero,*findRoom(int(room)));
            motion.go(hero,atlas.terrain(room),target);
            return;
        }
        beginHermanGift(hero,room);
    }
    void beginHermanGift(Actor& hero,Location room){
        hermanItem=selectedItem;selectedItem=pending=0;hero.path.clear();
        bool village=room==Location::Village;
        hero.facing=village||hero.pos.x<atlas.visitor.pos.x?Right:Left;
        if(!village){
            atlas.visitor.facing=hero.facing==Left?Right:Left;
            // SC 2, 00F2. OC 312 tiene su propia entrada Dar, previa a SC 93.
            if(hermanItem==312){
                hermanItem=0;
                VillageVisit::say(text,"neck017A");
                return;
            }
            atlas.visitor.phase=HermanVisit::GiftReply;
        }
        giftTicks=isla::ScriptClock::cycles(4);
    }
    void hermanAnswer(Actor& hero,Location room){
        int item=hermanItem;hermanItem=0;
        hero.pose=hero.tick=0;
        if(item==321&&atlas.tribe.picker){
            if(room==Location::Village)atlas.tribe.exchange(text);
            else{
                // SC 93, 0033–00BE. El recogedor desaparece al comenzar
                // la respuesta. Tras ella hay dos ciclos antes de recibir 277.
                atlas.tribe.picker=false;
                waitingForKey=true;
                for(int i=0;i<3;++i)VillageVisit::say(text,"villageExchange",7,i);
            }
            return;
        }
        if(item==409&&!mintsGiven){hero.pose=10;mintTicks=isla::ScriptClock::cycles(2);return;}
        const char* reply=item==843&&atlas.optic==Atlas::Spyglass?"hermanGiftScope":
            item==497?"hermanGiftMoney":item==292?"hermanGiftNotes":item==253?"hermanGiftOars":"hermanGiftOther";
        VillageVisit::say(text,reply,7);
    }
    int remoteTicks=0,sunTurn=0;
    int gateItem=0;
    bool banana=false;
    enum class Bunch { OnPalm, OnSand, Taken };
    Bunch bunch=Bunch::OnPalm;
    void dropFruit(){
        if(bunch==Bunch::OnPalm)bunch=Bunch::OnSand;
    }
    GroveVisit visit;
    CrackPuzzle gap;
    Atlas atlas;
    bool gear()const{return gap.gear()||atlas.notes||atlas.tribe.items();}
    int fruit()const{return int(banana)+visit.extra-visit.fed;}
    unsigned collectedFruit()const{
        unsigned mask=banana?1u:0u;
        if(visit.extra==4)return mask|30u;
        if(visit.extra==2)return mask|(atlas.tribe.picked?24u:6u);
        return mask;
    }
    unsigned heldFruit()const{return collectedFruit()&~visit.delivered;}
    bool restoreFruit(){
        auto all=collectedFruit();
        if(int(std::bitset<5>(all).count())!=int(banana)+visit.extra)return false;
        // Las partidas anteriores solo indicaban cuántos se habían entregado.
        if(!visit.delivered&&visit.fed){
            for(int i=0;i<visit.fed;++i){
                unsigned held=heldFruit();
                visit.delivered|=held&-held;
            }
        }
        return !(visit.delivered&~all)&&int(std::bitset<5>(visit.delivered).count())==visit.fed;
    }
    std::u32string fruitName()const{
        if(!fruit())return {};
        if(fruit()==1)return U"plátano";
        return std::u32string(1,char32_t(U'0'+fruit()))+U" plátanos";
    }
    Verb order=Verb::Walk;
    Dialogue text;
    Actor animal{monkey,{90,90},Left,{}};
    Actor guest{castaway,{90,90},Front,{}};
    isla::RoomWalk beachWalk;
    int passes=0;
    // LF 20, LS 202. Cada orden de marcha avanza ya en el ciclo en que
    // se despacha, y el guion ve la llegada al comienzo del siguiente.
    void startBeachWalk(Actor& actor,Point goal){
        auto& room=beach::scene;
        if(stage==Approach||stage==Arrival)beachWalk.reset(actor,room);
        beachWalk.go(actor,room,goal);
        for(int i=0;i<isla::ScriptClock::cycles(1);++i)beachWalk.step(actor,room);
        if(stage==Dance){actor.pose=7;actor.tick=5*std::max(0,actor.walkFrame);}
    }
    bool walked(Actor& actor){
        if(beachWalk.moving(actor)){
            beachWalk.step(actor,beach::scene);
            if(stage==Dance){
                actor.pose=actor.path.empty()?0:7;
                actor.tick=5*std::max(0,actor.walkFrame);
            }
            return false;
        }
        return tick%isla::ScriptClock::cycles(1)==0;
    }
    void beachLines(){
        // La última página se mantiene hasta que WaitForMessage se
        // reanuda. Entre páginas de la misma frase no hay tal cesión.
        const auto& pages=lines.at("beachVisit"+std::to_string(speech));
        for(size_t i=0;i<pages.size();++i){
            // SC 104 deja a Guybrush en X 344 y la cámara en 184.
            int span=Screen::fixedSpeechWidth(guest.pos.x-184);
            int chars=Screen::speechCharacters(prologue::smallFont,pages[i],span);
            int hold=i+1==pages.size()?isla::ScriptClock::cycles(1):0;
            text.say(Voice::Other,pages[i],0,isla::TextSpeed::ticks(chars)+hold);
        }
    }
    // El guardado exige reposo. SC 3 ya acepta órdenes con texto visible.
    bool busy()const{return !text.empty()||controlsBusy();}
    bool controlsBusy()const{return beforeReply()||atlas.shot.busy()||atlas.fortBusy()||atlas.water.busy()||atlas.visitor.busy()||atlas.art.busy()||atlas.telescope.busy()||atlas.wedding.busy()||atlas.home.active()||atlas.magnet.busy()||atlas.cargo.busy()||atlas.ghosts.busy()||atlas.navigatorTalk.portrait||atlas.caves.pan||atlas.caves.blockedTicks||atlas.caves.handlingGuide()||atlas.gate.busy()||atlas.tribe.busy()||atlas.peak.busy()||gap.busy()||stage!=Free||text.blocksInput()||pending!=0||visit.locked()||visit.offer!=GroveVisit::None;}
    void say(std::string key){
        for(auto& page:lines.at(key))text.say(Voice::Other,page);
    }
    void enter(Stage next){
        stage=next;tick=0;text.clear();
        switch(next){
            case Flight:flight={};break;
            case Approach:startBeachWalk(animal,{294,109});break;
            case Dance:passes=1;startBeachWalk(animal,{234,109});break;
            case Calls:animal.pose=0;break;
            case Retreat:startBeachWalk(animal,{376,71});break;
            case Arrival:startBeachWalk(guest,{294,109});break;
            case Speech:
                ++speech;
                guest.pose=speech==2?6:speech==3?8:speech==4?7:4;
                guest.tick=0;
                beachLines();
                break;
            case Exit:startBeachWalk(guest,{416,71});break;
            default:break;
        }
    }
    void skip(Actor& hero){
        auto& nav=atlas.navigatorTalk;
        if(nav.portrait&&nav.pendingReply>=0)nav.advance(text);
        if(!nav.active){
            if((nav.portrait&&!nav.examining)||atlas.caves.returnTicks)
                atlas.caves.returnFromPortrait(hero,true);
            nav.closeView();
        }
        if(atlas.caves.searchTicks)atlas.caves.putAway();
        if(atlas.gate.phase==PlazaGate::Mushrooms){
            atlas.gate.mushrooms=true;
            atlas.gate.begin(PlazaGate::Idle);
        }
        selectedItem=0;
        if(atlas.tribe.phase==VillageVisit::WaitGift)atlas.tribe.clock=isla::ScriptClock::delay(1200);
        if(atlas.tribe.phase==VillageVisit::Escape)atlas.tribe.skipEscape=true;
        if(atlas.tribe.phase==VillageVisit::EnterHut||atlas.tribe.phase==VillageVisit::LockDoor)atlas.tribe.skipDoor=true;
        if(!gap.busy())gap.selected=0;
        if(!visit.locked())visit.offer=GroveVisit::None;
        if(stage==Flight)enter(Title);
        else if(stage==Title)enter(Approach);
        else if(stage>=Approach&&stage<=Retreat)enter(Arrival);
        else if(stage>=Arrival&&stage<=Exit)enter(Buried);
        // LS 201 no instala un salto durante la incorporación.
        else text.clear();
    }
    const Hotspot* hit(Point p,int camera)const{
        if(p.y<0||p.y>=144)return nullptr;
        p.x+=camera;
        for(int id:{290,278,273,272,271,270,276,269}){
            if(id==278&&bunch!=Bunch::OnSand)continue;
            if(id==273&&(banana||bunch==Bunch::OnSand))continue;
            if(id==271&&atlas.dock!=Location::Beach)continue;
            for(auto& obj:beach::scene.objects)if(obj.id==id&&obj.contains(p))return &obj;
        }
        return nullptr;
    }
    void click(Point p,bool secondary,Actor& hero,Actions& actions,int camera,Location where){
        if(beforeReply()||stage==Speech)return;
        if(text.blocksInput()){text.advance();return;}
        if(atlas.shot.busy()||atlas.fortBusy()||atlas.water.busy()||atlas.art.busy()||atlas.telescope.busy()||atlas.magnet.busy()||atlas.ghosts.busy()||atlas.cargo.busy())return;
        if(stage==Buried&&p.x>=0){enter(Rise);return;}
        if(stage!=Free||p.x<0)return;
        if(gap.busy()||atlas.gate.busy()||atlas.peak.busy()||atlas.tribe.busy())return;
        pending=remoteTicks=0;
        if(weddingRoom(where)){
            atlas.wedding.click(p,camera,secondary,hero,actions,where,selectedItem,text);
            selectedItem=0;return;
        }
        if(where==Location::Crack){gap.click(p,secondary,hero,actions);return;}
        if(where==Location::Grove){visit.click(p,secondary,hero,actions,text,pending,order);return;}
        if(mapRegion(where)){
            auto obj=atlas.hit(where,p,gap);
            // SC 33 usa la misma marcha para ambos trajes. Solo LS 203
            // intercepta al mono a pie y la entrada a la grieta se anula en la barca.
            if(where==Location::Jungle){
                if(!gap.rowing&&visit.fed<5&&visit.onMap(p,hero))pending=2;
                else if(!obj)for(const auto& site:jungle::scene.objects)
                    if((site.id==26||site.id==27||(!gap.rowing&&site.id==32))&&site.contains(p)){
                        pending=site.id;break;
                    }
            }
            if(!pending&&obj)pending=obj->id;
            // Clase 10 de 0O. El borde 40 sí tiene punto de acceso y orientación.
            bool approach=obj&&pending==obj->id&&(!atlas.edge(pending)||pending==40)&&
                pending!=41&&pending!=59&&pending!=69&&pending!=77;
            auto& motion=atlas.entryWalk;
            auto& map=atlas.terrain(where);
            if(!motion){
                motion.emplace().reset(hero,*findRoom(int(where)));
                motion->trail.current=motion->trail.destination=nearest(map,hero.pos).area;
            }
            motion->speed=pending?Point{4,4}:Point{1,1};
            motion->go(hero,map,approach?obj->approach:p,approach?int(obj->facing):-1);
            // SC 33 vuelve a ejecutar el objeto un ciclo después del reposo.
            // Las cajas 13–17 siguen visibles al proyector de LF 2 a pie. El intento
            // sin camino ocupa dos ciclos antes de continuar con la salida.
            if(pending&&pending!=2){
                if(motion->moving(hero))remoteTicks=isla::ScriptClock::cycles(1)+1;
                else if(!gap.rowing&&where==Location::Jungle&&motion->trail.destination>=13)
                    remoteTicks=isla::ScriptClock::cycles(3);
                else remoteTicks=isla::ScriptClock::cycles(2);
            }
            return;
        }
        if(int button=Actions::hit(p);button>=0){selectedItem=0;actions.selected=verbs[button].verb;return;}
        if(p.y>=144)return;
        // SC 2 retoma la orden un ciclo después del reposo. Si ya está
        // mirando al destino, se espera además el ciclo de la propia orden.
        auto waitForArrival=[&]{
            if(!pending)return;
            remoteTicks=atlas.entryWalk&&atlas.entryWalk->moving(hero)?
                isla::ScriptClock::cycles(1)+1:isla::ScriptClock::cycles(2);
            // OC 746, 0074. La pasarela espera un ciclo tras iniciar SC 108.
            if(where==Location::Cliff&&pending>=746&&pending<=748&&(order==Verb::Walk||order==Verb::Use))
                remoteTicks+=isla::ScriptClock::cycles(1);
        };
        auto walkChosen=[&](Point goal,int facing){
            atlas.walkOnFoot(hero,where,goal,facing);
            waitForArrival();
        };
        if(Catacombs::here(where)){
            atlas.caves.click(p,where,hero,pending,order,actions,secondary,atlas.home.bottle,
                              where==Location::Cliff?&atlas.onFoot(hero,where):nullptr);
            if(where==Location::Cliff){
                if(pending&&pending!=745&&order==Verb::Look)atlas.cancelEntry(hero);
                else waitForArrival();
            }
            return;
        }
        if(FeatherPuzzle::here(where)){
            atlas.cargo.click({p.x+camera,p.y},where,secondary,actions,pending,order,selectedItem,walkChosen);
            if(secondary&&pending==784&&atlas.magnet.hatch)order=Verb::Close;
            return;
        }
        if(MagnetPuzzle::here(where)){
            atlas.magnet.click(p,where,secondary,hero,actions,pending,order,selectedItem,walkChosen);
            return;
        }
        if(where==Location::GhostDeck){
            atlas.ghosts.click({p.x+camera,p.y},secondary,actions,pending,order,walkChosen);
            if(order!=Verb::Use||pending!=803)selectedItem=0;
            return;
        }
        if(PlazaGate::here(where)){
            p.x+=camera;
            auto& gate=atlas.gate;
            auto obj=gate.hit(where,p,atlas.tribe);
            order=obj&&secondary?islandVerb(obj->id,actions.selected):actions.selected;
            gateItem=obj&&order==Verb::Use?selectedItem:0;
            selectedItem=0;
            actions.selected=Verb::Walk;
            if(obj)pending=obj->id;
            if(!obj&&where==Location::Plaza&&order!=Verb::Walk)return;
            bool approach=where!=Location::Plaza||pending==62||pending==138||pending==139||pending==149||pending==160;
            atlas.walkOnFoot(hero,where,obj?obj->approach:p,obj&&approach?obj->facing:-1);
            if(approach)waitForArrival();
            return;
        }
        if(VillageVisit::here(where)){
            p.x+=camera;
            auto obj=atlas.tribe.hit(where,p);
            if(obj&&obj->id==294&&(atlas.notes&64))obj=nullptr;
            order=obj&&secondary?atlas.tribe.prefer(obj->id,actions.selected):actions.selected;
            bool recipient=obj&&(obj->id==310||obj->id==7)&&order==Verb::Give;
            if(recipient&&!selectedItem)order=Verb::Talk;
            if(!recipient&&!(obj&&order==Verb::Use&&selectedItem==88))selectedItem=0;
            actions.selected=Verb::Walk;
            if(obj)pending=obj->id;
            atlas.walkOnFoot(hero,where,obj?obj->approach:p,obj?obj->facing:-1);
            waitForArrival();
            return;
        }
        if(where!=Location::Beach){
            p.x+=camera;
            auto obj=atlas.hit(where,p,gap);
            if(where==Location::Pond&&!secondary){
                // SC 23 descarta 583 para Hablar. SC 4 deja la cuerda
                // como primer objeto de Dar hasta elegir un destinatario.
                if(actions.selected==Verb::Give&&selectedItem==583)return;
                if(obj&&obj->id==583){
                    if(actions.selected==Verb::Talk)return;
                    if(actions.selected==Verb::Give){
                        if(!selectedItem)selectedItem=583;
                        return;
                    }
                }
            }
            order=actions.selected;actions.selected=Verb::Walk;
            if(obj){
                if(secondary){
                    if(obj->id==248||obj->id==249)order=atlas.art.preferred(obj->id);
                    else order=islandVerb(obj->id,order);
                }
                if(obj->interactAtDistance){
                    pending=obj->id;hero.path.clear();atlas.cancelEntry(hero);
                    remoteTicks=isla::ScriptClock::cycles(1); // SC 2, 02BB.
                    return;
                }
                if(order==Verb::Use&&selectedItem==88)pending=obj->id;
                if(order==Verb::Walk||(order==Verb::Use&&(selectedItem==843||Atlas::staircase(obj->id)))||obj->id==291||obj->id==248||obj->id==249||obj->id==123||obj->id==127||obj->id==582||obj->id==584||obj->id==163||obj->id==295||obj->id==842||obj->id==843||obj->id==844||obj->id==846||obj->id==848||obj->id==191||obj->id==192||obj->id==583||obj->id==194||obj->id==572||obj->id==18||obj->id==293||obj->id==296||obj->id==297)pending=obj->id;
            }
            atlas.walkOnFoot(hero,where,obj?obj->approach:p,obj?obj->facing:-1);
            waitForArrival();
            return;
        }
        auto obj=hit(p,camera);
        if(!obj||secondary||actions.selected!=Verb::Use||selectedItem!=88)selectedItem=0;
        order=actions.selected;actions.selected=Verb::Walk;
        if(obj){
            pending=obj->id;
            if(secondary)order=islandVerb(pending,order);
        }
        Point goal{p.x+camera,p.y};
        if(obj&&pending!=269)goal=obj->approach;
        atlas.walkOnFoot(hero,where,goal,obj&&pending!=269?obj->facing:-1);
        waitForArrival();
    }
    // OC 88 delega el verbo en el destino. SC 2 recoge los objetos
    // de clase 7 antes de repetir la orden y corta reenvíos recíprocos.
    bool useInk(int id,Actor& hero,Location where,bool bag){
        switch(id){
            // Estos objetos inician la misma acción con o sin complemento.
            case 138:case 185:case 246:case 271:case 303:case 314:
            case 315:case 316:case 318:case 319:
            case 18:case 272:case 300:case 572:case 584:return false;
            // OC 310, 0042. El comodín conserva la frase de la discusión.
            case 310:VillageVisit::say(text,"favorLook0042");return true;
            case 163:atlas.water.strike(hero,where,88,false,text);return true;
            case 194:atlas.water.noticedSun=true;break; // OC 194, 002A antes de reenviar a la tinta.
            case 321:
                if(!bag)atlas.tribe.picker=true;
                VillageVisit::say(text,"hutPicker",0,3);return true;
            case 759:VillageVisit::say(text,"captainRoom759",0,0);return true;
            case 762:VillageVisit::say(text,"crewJug",0,3);return true;
            case 775:VillageVisit::say(text,"ratCellar775",0,4);return true;
            case 783:VillageVisit::say(text,"brig783",0,atlas.home.bottle?3:2);return true;
            case 843:
                if(bag)atlas.examineOptic(where,Verb::Use,hero,text);
                else atlas.inspectOptic(Verb::Use,text);
                return true;
            case 582:case 842:if(!bag)gap.held|=id==582?1:2;break;
            case 846:if(!bag)atlas.cannonball=true;break;
            case 317:if(!bag)atlas.tribe.skull=true;break;
            case 738:
                if(!bag&&!atlas.tribe.idol&&!atlas.tribe.accepted)
                    atlas.gate.interact(id,Verb::Take,hero,text,atlas.tribe);
                break;
        }
        refusal(text,Verb::Use);return true;
    }
    void finish(Actor& hero,Location& where,bool mode4=false){
        int id=pending;pending=0;
        if(id==7&&order==Verb::Give&&remoteBeach(where)){
            auto& guest=atlas.visitor;
            auto dx=std::abs(guest.pos.x-hero.pos.x),dy=std::abs(guest.pos.y-hero.pos.y);
            if(selectedItem&&guest.phase==HermanVisit::Remain&&std::max(dx,dy)<=40)
                beginHermanGift(hero,where);
            else selectedItem=0;
            return;
        }
        if(order==Verb::Use&&(selectedItem==88||gateItem==88)&&
           (where==Location::Beach||Atlas::handles(where)||PlazaGate::here(where)||VillageVisit::here(where))){
            selectedItem=gateItem=0;
            if(useInk(id,hero,where,false))return;
        }
        if(Catacombs::here(where)){
            if(where==Location::Cliff&&id==923&&atlas.home.bottle&&!atlas.home.learned){
                // OC 923. Mirar tiene respuesta propia. El resto llama a LS 204.
                if(order==Verb::Look)VillageVisit::say(text,"returnGhostLook");
                else atlas.home.greetBob(hero,text);
                return;
            }
            if(where==Location::Cliff&&id==745&&atlas.cargo.root&&!atlas.home.bottle){
                atlas.caves.equipped=false;atlas.caves.progress=0;
                atlas.tribe.west=false;atlas.dock=Location::NorthBeach;
                atlas.home.title(false,text);return;
            }
            if(where==Location::Cliff&&id>=746&&id<=748){
                if(order==Verb::Look)VillageVisit::say(text,"ghostShip");
                else if(order==Verb::Walk||order==Verb::Use){
                    atlas.caves.equipped=false;atlas.ghosts.board(hero,where);
                }
            }else atlas.caves.finish(hero,where,id,order,text,atlas.tribe.guide);
            return;
        }
        if(where==Location::GhostDeck){
            if(id==804&&(order==Verb::Walk||order==Verb::Use))
                FeatherPuzzle::enter(hero,where,Location::Bunks,{53,102},Right);
            else if(id==801&&atlas.ghosts.open&&order==Verb::Walk)
                atlas.magnet.enterCabin(hero,where);
            else if(id==803){
                auto& g=atlas.ghosts;
                if(order==Verb::Use&&selectedItem==775&&atlas.magnet.grease){
                    VillageVisit::say(text,"ratCellar775",0,g.oiled?1:2);g.oiled=true;
                }else if(order==Verb::Open&&!g.oiled){
                    g.startPatrol();
                    auto& sounds=lines.at("brig803");
                    // OC 803. Seis pausas de 8 unidades. En 00FA se
                    // espera el último chirrido antes de hablar el marinero.
                    for(int i=0;i<8;++i)
                        text.say(Voice::Other,sounds.at(i),i==7?6:255,i<6?isla::ScriptClock::delay(8):0);
                }else if(order==Verb::Open)g.rightOpen=true;
                else if(order==Verb::Close)g.rightOpen=false;
                else if(order==Verb::Walk&&g.rightOpen)FeatherPuzzle::enter(hero,where,Location::Brig,{237,107},Left);
                selectedItem=0;
            }else atlas.ghosts.finish(hero,where,id,order,text);
            return;
        }
        if(FeatherPuzzle::here(where)){
            auto& m=atlas.magnet;
            if(id==784&&selectedItem==759&&m.key&&order==Verb::Use)m.unlocked=m.hatch=true;
            else if(id==784&&m.unlocked&&order==Verb::Open)m.hatch=true;
            else if(id==784&&order==Verb::Close)m.hatch=false;
            else if(id==784&&m.hatch&&(order==Verb::Walk||order==Verb::Use))
                FeatherPuzzle::enter(hero,where,Location::Cellar,{63,117},Right);
            else atlas.cargo.finish(hero,where,id,order,selectedItem,text);
            selectedItem=0;return;
        }
        if(MagnetPuzzle::here(where)){
            if(id==750){
                if(order==Verb::Open||order==Verb::Close)atlas.ghosts.rightOpen=order==Verb::Open;
                else if(order==Verb::Walk&&atlas.ghosts.rightOpen)FeatherPuzzle::enter(hero,where,Location::GhostDeck,{421,113},Left);
            }else atlas.magnet.finish(hero,where,id,order,selectedItem,text);
            selectedItem=0;return;
        }
        if(PlazaGate::here(where)){
            auto& gate=atlas.gate;
            bool walk=order==Verb::Walk||order==Verb::Use;
            int item=gateItem;
            gateItem=0;
            if(order==Verb::Talk&&gate.answersGreeting(id)){
                if(id==62)atlas.water.talks=7;
                atlas.water.greet(text,atlas.caves.pick(6));
                if(id==62)for(int page=1;page<=3;++page)VillageVisit::say(text,"plazaMonkey",2,page);
            }else if(id==744&&order==Verb::Use&&item==277&&atlas.tribe.key&&!gate.opened){
                hero.facing=Front;gate.begin(PlazaGate::Ear);
            }else if(id==138&&walk&&gate.opened){
                atlas.visitor.exit();where=Location::HellHall;atlas.tribe.visitedHall=true;hero.pos={71,17};gate.begin(PlazaGate::Down);
            }else if(id==731&&walk){atlas.caves.putAway();gate.begin(PlazaGate::Up);}
            else if(id==732&&walk&&atlas.home.bottle){
                atlas.caves.progress=6;atlas.home.cliffEntry(hero,where,text);
            }else if(id==732&&walk)atlas.caves.enter(hero,where,atlas.tribe.guide);
            else if(id==139&&walk){
                atlas.enter(hero,where,Location::East,Atlas::Foot,east::approach64,visit);
                hero.facing=Left;
            }else if((id==138||id==160)&&walk&&gate.latched&&!gate.opened){
                atlas.enter(hero,where,Location::Sanctuary,Atlas::Foot,{186,120},visit);
                hero.facing=Right; // OC 160, 002C.
            }else if(id==733&&walk)atlas.enterPlaza(hero,where,visit,plaza::approach160,{790,104});
            else gate.interact(id,order,hero,text,atlas.tribe,item);
            return;
        }
        if(VillageVisit::here(where)){
            if(id==7&&order==Verb::Give&&selectedItem&&atlas.tribe.herman()){
                offerHerman(hero,where);
                return;
            }
            if(id==308&&order==Verb::Walk&&atlas.home.bottle){
                atlas.caves.progress=6;atlas.dock=Location::EastBeach;atlas.tribe.west=false;
                atlas.home.title(true,text);return;
            }
            if(id==294&&(order==Verb::Look||order==Verb::Take)){
                if(!(atlas.notes&64))atlas.collect(where,text);
            }else if(id==310&&order==Verb::Give&&selectedItem&&selectedItem!=860)
                atlas.tribe.showGift(hero,selectedItem,atlas.gate.opened);
            else atlas.tribe.interact(id,order,hero,where,text,visit,atlas.home.withHerman);
            selectedItem=0;
            return;
        }
        if(atlas.edge(id)||Atlas::handles(where)){
            if(order==Verb::Use&&selectedItem==163&&(atlas.notes&16)){
                atlas.water.strike(hero,where,id,atlas.optic==Atlas::Absent,text);
            }else if(where==Location::River&&order==Verb::Use&&selectedItem==845&&atlas.powder&&(id==191||id==192)){
                atlas.water.primed=true;atlas.powder=false;
            }else if(order==Verb::Use&&selectedItem==843&&atlas.optic==Atlas::Lens){
                atlas.useLens(where,id,hero,text);
            }else{
                // OC 194, 003B–0043. Al girar desde atrás, el primer
                // dibujo de la pose 3 mira a la izquierda durante un ciclo.
                bool turning=id==194&&order==Verb::Walk&&hero.facing==Back;
                atlas.finish(hero,where,id,order,gap,visit,text,bunch!=Bunch::OnPalm);
                if(turning){hero.facing=Left;sunTurn=isla::ScriptClock::cycles(1);}
            }
            selectedItem=0;return;
        }
        if(id==32){
            visit.exitMap();
            where=Location::Crack;gap.enter(hero,mode4);
        }else if(id==2){
            where=Location::Grove;visit.enter(hero,atlas.caves.pick(2)!=0);
        }else if(id==279||id==280){
            if(order!=Verb::Walk){refusal(text,order);return;}
            where=Location::Jungle;visit.leave(hero);
        }else if(id==26||id==27){
            visit.exitMap();
            where=Location::Beach;
            hero.pos=walkTarget(beach::scene.map,gap.rowing?beach::approach271:Point{(hero.pos.x-128)*10,72}).point;
            if(gap.rowing)atlas.dock=Location::Beach;
            gap.rowing=false;atlas.sector=Atlas::Foot;
        }else if(id==269&&order==Verb::Walk){
            where=Location::Jungle;
            hero.pos=nearest(jungle::scene.map,{115+hero.pos.x/10,150-hero.pos.x/24}).point;
            hero.facing=Back;
            if(visit.fed<5)visit.returnToTree();
        }else{
            for(auto& obj:beach::scene.objects)if(obj.id==id)hero.facing=Direction(obj.facing);
            if(id==278&&bunch==Bunch::OnSand&&order==Verb::Take){
                banana=true;
                visit.extra=std::min(4,visit.extra+2);
                bunch=Bunch::Taken;
            }else if(id==278&&order==Verb::Look)text.say(Voice::Player,lines.at("beach278").front());
            else if(id==273&&order==Verb::Take)banana=true;
            else if(id==272&&order!=Verb::Look&&order!=Verb::Walk)refusal(text,"reach");
            else if(id==271&&(order==Verb::Use||(order==Verb::Walk&&gap.equipped))){
                if(gap.oars){
                    gap.oars=false;gap.equipped=true;gap.boarding=true;say("rowing");
                }else if(gap.equipped)gap.boarding=true;
                else say("beachOars");
            }
            else if(id==290&&order==Verb::Take)say("beach290");
            else if(order==Verb::Look){
                if(id==276)text.say(Voice::Player,lines.at("beach276").front());
                else say(id==290?"beachNotice":"beach"+std::to_string(id));
            }
        }
    }
    // La cámara y el interlocutor pueden cambiar entre dos páginas encoladas.
    // Medir la que se acaba de activar, antes de descontar su primer paso.
    void measureSpeech(const Actor& hero,Location where,int cameraCenter=-1){
        if(text.empty()||atlas.home.active()||atlas.navigatorTalk.portrait)return;
        const auto& page=text.current();
        int center;
        if(Catacombs::here(where)){
            int camera=where==Location::Maze?atlas.caves.cameraLeft():0;
            center=Catacombs::speechCenter(hero.pos,camera,page);
        }else if(MagnetPuzzle::here(where)){
            int x=page.voice==Voice::Other?atlas.magnet.speechOrigin().x:hero.pos.x;
            center=std::clamp(x,80,240);
        }else if(where==Location::GhostDeck||FeatherPuzzle::here(where)){
            int camera=std::clamp(hero.pos.x-160,0,findRoom(int(where))->background.width-320);
            if(page.voice==Voice::Other&&page.pose!=6)center=281;
            else center=std::clamp((page.voice==Voice::Other?291:hero.pos.x)-camera,80,240);
        }else if(VillageVisit::here(where))center=atlas.tribe.speechAt(where,hero.pos,page.pose).x;
        else{
            if(where!=Location::Beach&&where!=Location::Grove&&where!=Location::Crack&&
               !PlazaGate::here(where)&&(!Atlas::handles(where)||mapRegion(where)))return;
            auto& room=*findRoom(int(where));
            int camera=where==Location::Plaza&&cameraCenter>=0?cameraCenter-160:
                std::clamp(hero.pos.x-160,0,room.background.width-320);
            int x=hero.pos.x;
            if(where==Location::Beach&&stage!=Free)x=guest.pos.x;
            else if(page.pose==7&&HermanVisit::here(where))x=atlas.visitor.pos.x;
            else if(page.voice==Voice::Other&&where==Location::Plaza&&atlas.gate.latched)x=PlazaGate::grip.x;
            center=std::clamp(x-camera,80,240);
        }
        text.wrapCurrent(prologue::smallFont,Screen::fixedSpeechWidth(center));
    }
    void step(Actor& hero,Location& where,bool mode4=false){
        step(hero,where,mode4,atlas.caves.random);
    }
    void step(Actor& hero,Location& where,bool mode4,isla::ScriptRandom& scripts,int cameraCenter=-1){
        bool wasMoving=!hero.path.empty();
        // SC 35 toma la posición y el rumbo antes de que avancen los actores.
        auto wakeRoom=where;
        bool wasRowing=gap.rowing;
        if(wasRowing){
            const auto* walk=atlas.entryWalk?&atlas.entryWalk->approach:nullptr;
            bool underway=!walk||walk->phase<0||walk->phase>=3||walk->keepFrame;
            atlas.wake.step(where,true,hero,underway);
        }
        if(where==Location::Village&&pending==7&&atlas.tribe.herman())
            atlas.tribe.hermanCamera=cameraCenter<0?-1:cameraCenter-160;
        atlas.cargo.stepBunks(where,hero.pos.x);
        measureSpeech(hero,where,cameraCenter);
        advanceScene(hero,where,mode4,scripts,cameraCenter);
        if(wakeRoom!=where)atlas.captionOrder(wakeRoom,where,gap.rowing,visit);
        // LS 204 lee Var[2] antes del desplazamiento de este ciclo.
        lights.step(where,cameraCenter<0?hero.pos.x:cameraCenter);
        measureSpeech(hero,where,wakeRoom==where?cameraCenter:-1);
        // Retirar los actores en el mismo paso que cambia la sala, incluso tras la presa.
        if(stage!=Flight&&stage!=Title){
            if(atlas.caves.legacySeed)atlas.sky.step(where,hero);
            else atlas.sky.step(where,hero,atlas.caves.random);
        }
        if(atlas.caves.equipped&&!text.empty()&&text.current().voice==Voice::Player)
            atlas.caves.spoke=true;
        atlas.caves.animateHead(where,hero,wasMoving);
        if(!wasRowing||!gap.rowing||wakeRoom!=where)atlas.wake.step(where,gap.rowing,hero);
        atlas.stepVultures(where,gap.rowing,hero.pos);
        atlas.stepLabels(where);
        auto& ghosts=atlas.ghosts;
        // EN 72 lanza SC 73 antes de la marcha de OC 801. LS 201 y 202 lo
        // congelan durante la alarma y durante la atracción de la llave.
        if(where!=Location::CaptainRoom||!atlas.magnet.busy()){
            bool walking=!hero.path.empty()&&(where!=Location::CaptainRoom||ghosts.shimmer.room==where);
            ghosts.shimmer.step(where,atlas.navigatorTalk.worn&&(!ghosts.busy()||ghosts.patrolling())&&!ghosts.flash,walking);
        }
    }
    void advanceScene(Actor& hero,Location& where,bool mode4,isla::ScriptRandom& scripts,int cameraCenter){
        if(sunTurn&&!--sunTurn&&where==Location::River&&hero.path.empty()&&hero.facing==Left)
            hero.facing=Front;
        if(giftTicks){
            ++hero.tick;
            if(!--giftTicks)hermanAnswer(hero,where);
            else if(giftTicks==isla::ScriptClock::cycles(2)){hero.pose=10;hero.tick=0;}
            return;
        }
        if(mintTicks){
            ++hero.tick;
            if(!--mintTicks){
                hero.pose=hero.tick=0;mintsGiven=true;
                VillageVisit::say(text,"hermanMints",7);
            }
            return;
        }
        if(keyTicks){
            ++hero.tick;
            if(!--keyTicks){
                hero.pose=hero.tick=0;
                atlas.tribe.key=true;
                auto& visitor=atlas.visitor;
                visitor.phase=HermanVisit::Conversation;
                visitor.talk.active=false;visitor.talk.key=visitor.talk.immediateExit=true;
                for(int i=3;i<5;++i)VillageVisit::say(text,"villageExchange",0,i);
            }
            return;
        }
        ++tick;text.step();
        if(waitingForKey&&text.empty()){
            waitingForKey=false;
            hero.pose=10;hero.tick=0;keyTicks=isla::ScriptClock::cycles(2);
            return;
        }
        if(atlas.fortHint&&!--atlas.fortHint)CrackPuzzle::say(text,"fortPath");
        if(stage==Flight){
            if(tick%SeaFlight::cycle==0&&!flight.advance(tick/SeaFlight::cycle))enter(Title);
            return;
        }
        if(atlas.shot.busy()){
            if(atlas.shot.step(hero,text,atlas.home.withHerman,bunch!=Bunch::OnPalm,&atlas.caves.random))dropFruit();
            return;
        }
        if(atlas.water.busy()){
            if(atlas.water.step(hero,text)){
                atlas.enter(hero,where,Location::Center,Atlas::Foot,{148,151},visit);
                hero.facing=Front;
            }
            return;
        }
        if(atlas.art.busy()){atlas.art.step(hero,text);return;}
        if(atlas.telescope.busy()){
            atlas.telescope.step(hero,text);
            return;
        }
        if(atlas.home.active()){
            atlas.home.step(hero,where,text,scripts);
            if(where==Location::ReturnDock){atlas.caves.progress=0;selectedItem=0;}
            return;
        }
        if(weddingRoom(where)){atlas.wedding.finale.crewStranded=atlas.home.withHerman;atlas.wedding.step(hero,where,text,scripts);return;}
        if(atlas.magnet.step(hero,text,[&](int count){return atlas.caves.pick(count);}))return;
        if(atlas.cargo.step(text))return;
        if(atlas.ghosts.step(hero,where,atlas.navigatorTalk.worn,text))return;
        if(atlas.navigatorTalk.portrait){
            atlas.navigatorTalk.step(text);
            if(!atlas.navigatorTalk.portrait)atlas.caves.returnFromPortrait(hero);
            return;
        }
        if(Atlas::ReadMemo::active(text))hero.facing=Atlas::ReadMemo::face(text);
        if(tick%isla::ScriptClock::cycles(1)==0){
            if(stage==Calls)animal.tick+=5;
            if(stage==Wait||stage==Speech)guest.tick+=5;
        }
        switch(stage){
            case Title:if(tick*landingMusic.rate>=landingMusic.length*30)enter(Approach);break;
            case Approach:if(walked(animal))enter(Dance);break;
            case Dance:
                if(walked(animal)){
                    if(passes==4)enter(Calls);
                    else{
                        ++passes;
                        startBeachWalk(animal,{passes%2?234:294,109});
                    }
                }
                break;
            case Calls:if(tick>=5*callTime)enter(Retreat);break;
            case Retreat:if(walked(animal))enter(Arrival);break;
            case Arrival:if(walked(guest))enter(Wait);break;
            case Wait:if(tick>=isla::ScriptClock::delay(120))enter(Speech);break;
            case Speech:
                if(text.empty())enter(speech<3?Wait:speech==3?Speech:Exit);
                else if(text.remainingPages()==1){
                    // LS 202 termina el gesto antes de que se retire el rótulo.
                    const auto& line=text.current();
                    if(line.duration==isla::ScriptClock::cycles(1)){guest.pose=5;guest.tick=0;}
                    else if(line.duration==line.initial){guest.pose=4;guest.tick=0;}
                }
                break;
            case Exit:if(walked(guest))enter(Buried);break;
            case Rise:if(tick>=isla::ScriptClock::cycles(20))enter(Free);break;
            case Free:
                if(gap.boarding){
                    if(text.empty()){
                        gap.boarding=false;gap.rowing=true;atlas.sector=Atlas::Sea;where=Location::Jungle;
                        hero.pos={156,168};hero.facing=Front;
                        if(visit.fed<5)visit.returnToTree();
                    }
                    break;
                }
                if(where==Location::Crack){
                    bool ink=gap.busy()&&selectedItem==88&&gap.order==Verb::Use;
                    if(gap.step(hero,text)){
                        selectedItem=pending=0;order=Verb::Walk;
                        where=Location::Jungle;
                        if(visit.fed<5)visit.returnToTree();
                    }else if(ink&&!gap.busy()){
                        if(text.empty()&&gap.target)refusal(text,Verb::Use);
                        selectedItem=0;
                    }
                    break;
                }
                if(atlas.caves.guideStep(where,hero,text))break;
                if(atlas.caves.pan){atlas.caves.advanceCamera(hero,nullptr,atlas.tribe.guide);break;}
                if(where==Location::Village&&atlas.tribe.visitorActive())
                    atlas.tribe.stepVisitor([&](int count){return atlas.caves.pick(count);});
                if(where==Location::Village&&atlas.tribe.hostGestures()&&(text.empty()||atlas.tribe.gesturing>=0))
                    atlas.tribe.idleGesture([&](int count){return atlas.caves.pick(count);});
                if(auto* entry=where==Location::Village&&atlas.entryWalk?&*atlas.entryWalk:nullptr;
                   atlas.tribe.step(hero,where,text,pending,entry)){
                    if(atlas.tribe.phase==VillageVisit::Arrest)selectedItem=0;
                    if(entry&&(!entry->moving(hero)||atlas.tribe.phase==VillageVisit::Approach))atlas.cancelEntry(hero);
                    break;
                }
                if(atlas.gate.phase==PlazaGate::HandlingIdol){
                    if(!atlas.gate.handling(hero))finish(hero,where,mode4);
                    break;
                }
                if(atlas.gate.passage(where,hero,pending,text,cameraCenter,atlas.entryWalk?&*atlas.entryWalk:nullptr)){
                    if(where==Location::HellHall&&atlas.entryWalk&&!atlas.entryWalk->moving(hero))atlas.cancelEntry(hero);
                    break;
                }
                if(where==Location::Plaza&&atlas.gate.step(hero,pending,visit.fed==5,atlas.terrain(where),cameraCenter)){
                    atlas.cancelEntry(hero);
                    break;
                }
                if(atlas.peak.stairTicks){
                    if(--atlas.peak.stairTicks==0)finish(hero,where,mode4);
                    break;
                }
                if(where==Location::Cliff)atlas.visitor.talk.sanctuary=true;
                if(where==Location::Plaza){
                    if(visit.fed==5)atlas.visitor.plazaSeen=true;
                    if(atlas.visitor.plazaEntry(hero,text,pending,cameraCenter)){atlas.cancelEntry(hero);break;}
                }
                if(where==Location::Fort&&atlas.fortStep(hero))break;
                if(where==Location::Fort)
                    atlas.visitor.fortEntry(hero,atlas.hasOptic(),atlas.optic==Atlas::Lens,pending||!text.empty());
                if(atlas.visitor.step(where,hero,text,atlas.tribe,atlas.peak.busy()||pending,
                    remoteBeach(where)?&atlas.terrain(where):nullptr,atlas.home.withHerman,cameraCenter))break;
                if(where==Location::Summit&&atlas.peak.step(hero,text)){pending=0;break;}
                if(where==Location::Grove)visit.step(hero,text,[&](int count){return atlas.caves.pick(count);});
                else if(mapRegion(where)){
                    // SC 33, 114 y 115. La orden hacia un objeto se cancela al pulsar terreno libre.
                    const int speed=pending?4:1;
                    if(atlas.entryWalk){
                        atlas.entryWalk->step(hero,*findRoom(int(where)),atlas.terrain(where));
                        if(!atlas.entryWalk->moving(hero))atlas.cancelEntry(hero);
                    }else hero.stepGrid(speed);
                    if(tick%isla::ScriptClock::cycles(1)==0&&atlas.nearFort(where,hero.pos)){
                        pending=selectedItem=0;
                        atlas.enter(hero,where,Location::Fort,Atlas::Foot,{225,127},visit);
                        break;
                    }
                    if(atlas.hasMonkey(where,gap)){
                        visit.mapStep(hero,speed,[&](int count){
                            return atlas.caves.legacySeed?atlas.caves.pick(count):scripts(count);
                        },*findRoom(int(where)),atlas.terrain(where));
                    }
                }
                else if(where==Location::Maze){
                    atlas.caves.stepMaze(hero,pending);
                    if(atlas.caves.walking(hero)||atlas.caves.crossing(pending))break;
                }else if(remoteBeach(where)&&pending==7&&atlas.entryWalk){
                    auto& motion=*atlas.entryWalk;
                    motion.step(hero,*findRoom(int(where)),atlas.terrain(where));
                    if(motion.moving(hero))break;
                    atlas.cancelEntry(hero);
                }else if(atlas.entryWalk){
                    auto& motion=*atlas.entryWalk;
                    motion.step(hero,*findRoom(int(where)),atlas.terrain(where));
                    if(motion.approach.turnTicks)break;
                    if(!motion.moving(hero))atlas.cancelEntry(hero);
                }else if(where==Location::CaptainRoom){
                    atlas.magnet.cabinWalk.step(hero,captainRoom::scene);
                    if(atlas.magnet.cabinWalk.approach.turnTicks)break;
                }else hero.step(8,2);
                if(atlas.magnet.interrupt(hero,where,text)){pending=selectedItem=0;break;}
                if(pending&&hero.path.empty()&&!((mapRegion(where)||where==Location::Plaza)&&atlas.entryWalk)
                    &&!(where==Location::Grove&&visit.heroWalk.moving(hero))){
                    if(remoteTicks&&--remoteTicks)break;
                    if(where==Location::Sanctuary&&atlas.gate.beginIdol(pending,order,hero))break;
                    if(Atlas::staircase(pending))atlas.peak.stairTicks=SummitScene::stairDuration;
                    else finish(hero,where,mode4);
                }
                break;
            default:break;
        }
    }
    void draw(Screen& s,const Actor& player,const Actions& actions,Location where,
              const std::array<bool,10>& windows={})const{
        // La búsqueda de SC 107 se puede ordenar también fuera de las cuevas.
        // Las salas 39 y 70 componen sus capas usando guideTime directamente.
        auto& caves=atlas.caves;
        int pose=(!Catacombs::here(where)&&!caves.turnTicks)?caves.searchPose():0;
        std::optional<Actor> carried;
        if(Atlas::ReadMemo::active(text))carried.emplace(Atlas::ReadMemo::actor(text,player.pos));
        else if(pose)carried.emplace(Actor{navigator,player.pos,player.facing,{},
                                     5*(caves.searchAge()/isla::ScriptClock::cycles(1)),pose});
        const Actor& hero=carried?*carried:player;
        if(stage==Flight){flight.draw(s,tick);return;}
        if(atlas.home.active()){atlas.home.draw(s,hero,actions,text);return;}
        if(weddingRoom(where)){atlas.wedding.draw(s,hero,where,text,actions,tick,windows);return;}
        if(atlas.navigatorTalk.portrait){atlas.navigatorTalk.draw(s,actions,text);return;}
        if(Catacombs::here(where)){
            atlas.caves.draw(s,where,hero,actions,text,tick,atlas.home.bottle,lights);atlas.ghosts.effect(s,hero);
            return;
        }
        if(where==Location::GhostDeck){
            atlas.ghosts.draw(s,hero,actions,text,tick);
            return;
        }
        if(FeatherPuzzle::here(where)){
            atlas.cargo.draw(s,where,hero,actions,text,tick,atlas.magnet.hatch,atlas.ghosts.shimmer,atlas.shipSounds);
            return;
        }
        if(MagnetPuzzle::here(where)){
            atlas.magnet.draw(s,where,hero,actions,text,tick,atlas.ghosts.rightOpen,atlas.ghosts.shimmer,atlas.shipSounds);
            return;
        }
        if(PlazaGate::here(where)){
            bool present=where==Location::Plaza&&atlas.visitor.phase!=HermanVisit::Waiting;
            auto time=atlas.caves.guideTime(atlas.caves.guidePose(where,hero),hero);
            atlas.gate.draw(s,where,hero,actions,text,atlas.tribe,visit.fed==5,lights,
                            atlas.caves.equipped&&!pose,present&&atlas.visitor.busy(),time);
            if(present)atlas.visitor.draw(s,false,text,actions);
            return;
        }
        if(VillageVisit::here(where)){
            atlas.tribe.draw(s,where,hero,actions,text,tick,atlas.notes&64,beforeReply());return;
        }
        if(Atlas::handles(where)){
            atlas.draw(s,hero,where,actions,gap,visit,text,tick);return;
        }
        auto& room=stage==Title?partThree::scene:where==Location::Crack?crack::scene:where==Location::Grove?grove::scene:where==Location::Jungle?jungle::scene:beach::scene;
        if(&room!=&beach::scene)s.camera=0;
        else if(stage!=Free)s.camera=std::clamp(hero.pos.x-160,0,320);
        s.palette=room.colors;s.mask=room.mask;
        if(stage!=Title&&where==Location::Crack){gap.draw(s,hero,actions,text);return;}
        s.background(room.background,0);
        if(stage==Title)return;
        if(where==Location::Grove){visit.draw(s,hero,actions,text);return;}
        if(mapRegion(where)){
            atlas.drawRegion(s,where,hero,actions.cursor,gap,visit);
            return;
        }
        atlas.sky.draw(s,where);
        if(atlas.dock==Location::Beach)s.tile(beach::img271,{80,104},0);
        if(bunch==Bunch::OnSand)s.tile(beach::img278,{200,88},0);
        else if(banana)s.tile(beach::img273,{200,88},0);
        auto scale=[](Point p){
            auto& room=beach::scene;
            return room.actorScale(room.map.areas.at(nearest(room.map,p).area),p.y);
        };
        if(stage==Free){
            hero.render(s,0,scale(hero.pos),false,!text.empty());
            if(!text.blocksInput())actions.draw(s,hit(actions.cursor,s.camera));
            if(!text.empty())s.actorSpeech(text.current().text,hero.pos,15);
            return;
        }
        sandActor(hero.pos).render(s,0,255,false);
        if(stage>=Approach&&stage<=Retreat)animal.render(s,0,scale(animal.pos),false);
        if(stage==Calls){
            constexpr Point positions[]={{130,60},{120,65},{125,62},{122,57},{130,60}};
            auto at=positions[tick/callTime];
            s.fixedSpeech(lines.at("beachVisit0").at(tick/callTime),at.x,at.y,7);
        }
        if(stage>=Arrival&&stage<=Exit)guest.render(s,0,scale(guest.pos),false,!text.empty());
        if(!text.empty())s.actorSpeech(text.current().text,guest.pos,14);
    }
};
}
