// Sonda para research/tiempos_cuevas.py. Usa los objetos y acciones del juego real.
#include "game/partida.hpp"
#include <cstdio>
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

static bool detail(){
    Catacombs maze;
    Point start,click,target;
    int area,face,id;
    if(!(std::cin>>maze.left>>maze.right>>id>>start.x>>start.y>>area>>click.x>>click.y
                 >>target.x>>target.y>>face))return false;
    maze.side=click.x>=320;
    maze.rebuild();
    const auto* d=maze.detail(id);
    if(!d)return false;
    Actor hero{guybrush,start,Left};
    maze.movement.trail.current=maze.movement.trail.destination=area;
    Actions actions;
    actions.selected=Verb::Look;
    int pending=0;
    Verb order;
    maze.click({click.x-320*maze.side,click.y},Location::Maze,hero,pending,order,actions);
    if(pending!=id||order!=Verb::Look)return false;
    Point raw=d->walkToCursor?click:d->object.approach;
    if(raw!=target||face!=(d->walkToCursor?255:d->object.facing))return false;
    auto projected=nearest(maze.map,raw).point;
    int count=0;
    do{
        for(int tick=0;tick<3;++tick)maze.stepMaze(hero,pending);
        if(++count==512)return false;
    }while(maze.walking(hero));
    Dialogue text;
    auto accepts=[&](Point p){
        text.clear();maze.inspect(*d,Verb::Look,p,text);
        return !text.empty()&&text.current().text!=lines.at("mazeTooFar").front();
    };
    std::cout<<projected.x<<' '<<projected.y<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<hero.facing
             <<' '<<count<<' '<<accepts(hero.pos);
    for(int delta:{15,16,17})std::cout<<' '<<accepts({projected.x+delta,projected.y-delta});
    std::cout<<'\n';
    return true;
}

static void portrait(){
    int mode,steps,stop;
    isla::ScriptRandom seed;
    std::cin>>mode>>steps>>stop>>seed.first>>seed.second;
    NavigatorEyes g;
    g.random=seed;
    g.watch(mode==101?2:mode==137?4:-1);
    for(int tick=0;tick<steps;++tick){
        if(tick)g.eyes(stop>=0&&tick>=stop);
        std::cout<<g.gaze<<' '<<g.fixed<<' '<<g.random.first<<' '<<g.random.second<<'\n';
    }
}

static void handover(){
    for(int choice:{1,2}){
        NavigatorTalk nav;
        Dialogue text;
        nav.memory=nav.Met|nav.Asked;
        nav.pleas=choice==1?3:0;nav.threats=choice==2?3:0;
        nav.begin(text,Location::Cliff);
        text.clear();
        nav.choose(choice,text);
        nav.advance(text);
        if(choice==2)std::cout<<text.current().duration<<'\n';
        text.clear();
        for(int tick=0;tick<=78;++tick){
            nav.step(text);
            std::cout<<nav.visibleGaze()<<' '<<(nav.handover>=nav.bareAt)<<' '<<nav.allowed()<<' '<<nav.portrait<<'\n';
        }
    }
}

static void lights(){
    CaveLighting state;
    for(int tick=0;tick<72;++tick){
        state.step(Location::Maze,160);
        std::array<isla::Color,256> palette{};
        for(int n=0;n<256;++n)palette[n]=n;
        state.apply(palette.data());
        for(int n:{3,2,10,1,9,11})std::cout<<palette[n]<<' ';
        std::cout<<'\n';
    }
}

static void magnet(){
    Actor hero{guybrush,{181,116},Left};
    Location room=Location::CaptainRoom;
    Dialogue text;
    MagnetPuzzle puzzle;
    isla::ScriptRandom random;
    puzzle.finish(hero,room,759,Verb::Use,800,text);
    for(int t=0;t<=63;++t){
        auto pos=puzzle.keyPosition();
        std::cout<<puzzle.key<<' '<<pos.x<<' '<<pos.y<<'\n';
        puzzle.step(hero,text,random);
    }
}

static void bob(){
    for(auto g:{RootReturn::DropHead,RootReturn::DropAfterFive}){
        Dialogue d;
        RootReturn::ghost(d,g==RootReturn::DropHead?"0024":"01E7",false,g);
        for(int t=0;t<=42;++t){
            std::cout<<RootReturn::headFrame(d)<<'\n';
            d.step();
        }
    }
    std::cout<<BobIdle::rest<<' '<<BobIdle::drop<<'\n';
}

static bool bobMenu(){
    RootReturn r;
    Actor h{guybrush,RootReturn::atBob,Right};
    Location room=Location::Cliff;
    Dialogue d;
    isla::ScriptRandom rng;
    int menu,cycles;
    if(!(std::cin>>menu>>cycles>>rng.first>>rng.second))return false;
    r.start(std::array{r.Greeting,r.Bargain,r.Promise,r.Wedding}.at(menu));
    auto step=[&]{d.step();r.step(h,room,d,rng);};
    for(int t=0;t<3*cycles;++t)step();
    std::cout<<rng.first<<' '<<rng.second;
    if(r.phase==r.Bargain){
        r.choose(1,d);
        int elapsed=0;
        while(!d.empty()&&d.current().cue==r.ReadChoice){step();++elapsed;}
        if(d.empty()||d.current().pose!=6)return false;
        for(int pc:{0x41e,0x453,0x49d,0x4c1}){
            char key[24];
            std::snprintf(key,sizeof key,"returnGhost%04X",pc);
            const auto& pages=lines.at(key);
            if(pages.front()!=d.current().text)continue;
            for(const auto& line:pages){
                if(d.empty()||d.current().text!=line)return false;
                d.advance();
            }
            if(!d.empty())return false;
            std::cout<<' '<<elapsed<<' '<<pc<<' '<<r.protests<<' '<<rng.first<<' '<<rng.second;
            break;
        }
    }
    std::cout<<'\n';
    return true;
}

static void bobReaction(){
    Location room=Location::Cliff;
    Dialogue d;
    isla::ScriptRandom rng;
    auto cells=[](const Costume& suit,RootReturn::Pose p){
        Actor actor{suit,{0,0},&suit==&sailor?Left:Right};
        auto time=Actor::OverlayTime::script(p.age);
        for(int cell:actor.sampleLayers(suit,0,false,p.action,0,{},true,time))
            if(cell>=0)std::cout<<cell<<' ';
        std::cout<<-1<<' ';
    };
    for(bool repeated:{false,true}){
        RootReturn r;
        Actor h{guybrush,RootReturn::atBob,Right};
        r.start(r.Greeting);r.warned=repeated;
        r.choose(1,d);d.advance();
        while(!d.empty()){
            if(d.current().pose==6){d.advance();continue;}
            cells(bottleHero,r.bottlePose(d));std::cout<<'\n';
            d.step();r.step(h,room,d,rng);
        }
    }
    for(bool protests:{false,true})for(bool herman:{false,true}){
        RootReturn r;
        Actor h{guybrush,RootReturn::atBob,Right};
        r.church=true;r.protests=protests;r.withHerman=herman;r.start(r.Farewell);
        auto walk=[&](auto phase){
            for(int t=1;t<=90&&r.phase==phase;++t){
                r.step(h,room,d,rng);
                if(t%3==0)std::cout<<t<<' '<<h.pos.x<<' '<<h.pos.y<<'\n';
            }
        };
        walk(r.Farewell);
        if(protests){
            if(r.phase!=r.Reaction)throw std::runtime_error("No se inició la reacción");
            while(d.empty()&&r.tick<=300){
                if(!herman){
                    auto pose=r.bottlePose(d);
                    if(pose.action)cells(bottleHero,pose);
                    std::cout<<r.bobScale()<<' ';
                    if(r.bobScale()>=0)cells(sailor,r.bobPose());
                    std::cout<<'\n';
                }
                r.step(h,room,d,rng);
            }
            if(d.empty()||d.current().text!=lines.at("returnGhost0BD1").front())
                throw std::runtime_error("Falta la reacción de Guybrush");
            d.clear();walk(r.Reaction);
        }
        if(r.phase!=r.Gather)throw std::runtime_error("No se inició el rescate");
    }
}

static void head(){
    for(bool seen:{false,true}){
        Catacombs maze;maze.emptySearchSeen=seen;
        Dialogue text;
        // La traza de tiempos_cuevas empieza en 00FE, después del giro.
        Actor hero{guybrush,{410,128},Left};
        maze.useGuide(Location::Village,hero,text);
        for(int tick=0;tick<=210;++tick){
            const auto pose=maze.guidePose(Location::Village,hero);
            std::cout<<tick<<' '<<pose<<' '<<maze.searchSound()<<' '<<maze.equipped
                     <<' '<<!text.empty()<<' '<<maze.guideTime(pose,hero).frame<<'\n';
            if(!maze.handlingGuide())break;
            bool end=maze.searchTicks==maze.nothing;
            text.clear();
            maze.guideStep(Location::Village,hero,text);
            // SC 108 arranca en el ciclo de WaitForMessage que observó el final.
            if(end&&maze.handTicks<0)--tick;
        }
    }
}

static void cliffRoutes(){
    RootReturn::RescueWalk r;
    auto run=[](isla::RoomWalk& w,Actor& a){
        for(int count=0;w.moving(a)&&count<80;++count){
            for(int t=0;t<3;++t)w.step(a,cliff::scene);
            std::cout<<a.pos.x<<' '<<a.pos.y<<' '<<a.facing<<'\n';
        }
    };
    r.arrive(false);run(r.approach,r.herman);
    r.turnBack();run(r.approach,r.herman);
    auto h=Actor{guybrush,{87,98},Left};
    for(int count=0;(!r.bob.path.empty()||r.follow.turnTicks)&&count<80;++count){
        r.move(h);
        std::cout<<r.bob.pos.x<<' '<<r.bob.pos.y<<' '<<r.bob.facing<<'\n';
    }
    r.arrive(true);run(r.approach,r.herman);
    r.player.reset(h,cliff::scene);r.player.go(h,cliff::scene,r.exit(),Left);run(r.player,h);
}

static void crewRoutes(){
    auto h=Actor{guybrush,{124,98},Left};
    auto room=lookout::Location::Cliff;
    Dialogue text;
    auto sample=[&](const RootReturn& r,int tag,int cycle){
        std::cout<<tag<<' '<<cycle;
        auto& crew=r.crew;
        for(auto* member:{&crew.carla,&crew.otis,&crew.meathook,&crew.bob}){
            const auto& a=member->actor;
            if(member->present)std::cout<<' '<<a.pos.x<<' '<<a.pos.y<<' '<<a.facing;
            else std::cout<<" -1 -1 -1";
        }
        std::cout<<' '<<h.pos.x<<' '<<h.pos.y<<' '<<h.facing<<'\n';
    };
    for(bool invited:{false,true}){
        RootReturn r;
        isla::ScriptRandom rng;
        text.clear();r.resumeCrew(h);
        for(int tick=0;tick<=150;++tick){
            if(tick)r.step(h,room,text,rng);
            if(!invited&&tick%3==0)sample(r,0,tick/3);
            if(r.phase==RootReturn::Welcome)break;
        }
        if(r.phase!=RootReturn::Welcome)throw std::runtime_error("La tripulación no llegó al acantilado");
        r.invited=invited;
        text.clear();r.start(RootReturn::Depart);
        for(int tick=0;tick<=180;++tick){
            r.step(h,room,text,rng);
            if(tick%3==0)sample(r,1+int(invited),tick/3);
            if(r.phase==RootReturn::PartFour)break;
        }
        if(r.phase!=RootReturn::PartFour)throw std::runtime_error("No se terminó la salida de la tripulación");
    }
}

static void layers(const Actor& actor){
    for(int cell:actor.sampleLayers(actor.costume))if(cell>=0)std::cout<<cell<<' ';
    std::cout<<-1<<'\n';
}

static void spray(){
    Wedding wedding;
    wedding.start(Wedding::StreetExit);
    Actor hero{guybrush,{268,128},Left};
    for(wedding.tick=1;wedding.tick<Wedding::streetEnd;++wedding.tick){
        layers(wedding.streetHero(hero));
        if(wedding.tick>=Wedding::guestHit&&wedding.tick<Wedding::guestGone)
            layers(wedding.streetVisitor(0));
    }
}

static void sinking(){
    bool sunk=false;
    for(int pass=0;pass<2;++pass){
        BoulderShot shot;
        Actor hero{guybrush,{95,137},Right};
        Dialogue text;
        shot.impact(text,sunk,false);
        for(int tick=0;tick<100;++tick){
            bool showing=shot.phase==BoulderShot::Sink||shot.phase==BoulderShot::Splash;
            std::cout<<sunk<<' '<<shot.sound<<' '<<showing<<' '<<!text.empty()<<'\n';
            if(!showing)break;
            layers(shot.impactActor());
            shot.step(hero,text,sunk,false);
        }
    }
}

// Dos dibujos idénticos salvo el mensaje. La sonda coloca sobre el segundo
// los píxeles de A422 y compara también los que deberían quedar despejados.
static int lineId(const Dialogue& text,const char* key){
    if(text.empty())return 0;
    const auto& pages=lines.at(key);
    auto found=std::find(pages.begin(),pages.end(),text.current().text);
    return found==pages.end()?-1:1+int(found-pages.begin());
}

static bool patrol(){
    Landing visit;
    auto& deck=visit.atlas.ghosts;
    Actor hero{guybrush,{419,115},Right};
    auto room=Location::GhostDeck;
    visit.pending=803;
    visit.order=Verb::Open;
    visit.finish(hero,room);
    for(int tick=0;tick<600;++tick){
        if(tick%3==0)
            std::cout<<tick<<' '<<deck.guard.pos.x<<' '<<deck.guard.pos.y<<' '
                     <<deck.guard.facing<<' '<<deck.ajar()<<' '<<lineId(visit.text,"brig803")
                     <<' '<<deck.squeaked<<'\n';
        if(!deck.busy())return tick%3==0&&deck.squeaked&&!deck.rightOpen&&visit.text.empty();
        visit.step(hero,room);
    }
    return false;
}

static bool deckIdle(){
    Actor hero{guybrush,{419,115},Right};
    auto room=Location::GhostDeck;
    GhostVisit deck;
    Dialogue text;
    for(int tick=0;tick<=240;++tick){
        if(tick%3==0){
            auto guard=deck.restingGuard();
            std::cout<<tick<<' '<<guard.pose<<' '<<guard.tick/5<<'\n';
        }
        if(deck.step(hero,room,true,text))return false;
    }
    return true;
}

static bool cabinAlarm(){
    Landing visit;
    auto& random=visit.atlas.caves.random;
    auto& magnet=visit.atlas.magnet;
    Actor hero{guybrush,{179,116},Left};
    auto room=Location::CaptainRoom;
    if(!(std::cin>>random.first>>random.second)||!magnet.interrupt(hero,room,visit.text))return false;
    for(int tick=0;tick<600;++tick){
        if(tick%3==0)
            std::cout<<tick<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<hero.facing<<' '
                     <<magnet.captain.pos.x<<' '<<magnet.captain.pos.y<<' '<<magnet.captain.facing<<' '
                     <<lineId(visit.text,"captainRoom201")<<' '<<magnet.busy()<<' '
                     <<random.first<<' '<<random.second<<'\n';
        if(!magnet.busy()&&visit.text.empty())return tick%3==0;
        visit.step(hero,room);
    }
    return false;
}

static bool squeak(){
    Landing visit;
    Actor hero{guybrush,{421,113},Right};
    auto room=Location::GhostDeck;
    visit.pending=803;
    visit.order=Verb::Open;
    visit.finish(hero,room);
    for(const auto& line:lines.at("brig803")){
        visit.measureSpeech(hero,room);
        if(visit.text.empty()||visit.text.current().text!=line)return false;
        int duration=visit.text.current().duration;
        std::cout<<duration<<' ';
        for(int tick=0;tick<duration;++tick)visit.text.step();
    }
    std::cout<<'\n';
    return visit.text.empty();
}

static bool speech(){
    int room,who,index,count;
    Point feet;
    std::string key;
    if(!(std::cin>>room>>who>>feet.x>>feet.y>>key>>index>>count))return false;
    auto line=lines.at(key).at(index);
    auto draw=[&](std::u32string value){
        auto screen=std::make_unique<Screen>(dock::scene.colors,dock::scene.mask,font,prologue::smallFont,9);
        Point player=room==77?Point{421,113}:room==72?Point{250,116}:who==6?Point{124,98}:feet;
        Actor hero{guybrush,player,Right};
        Dialogue d;
        d.say(who?Voice::Other:Voice::Player,std::move(value),who);
        Actions actions;
        if(room==39){
            Catacombs maze;maze.left=4;maze.right=15;maze.side=0;maze.rebuild();
            maze.draw(*screen,Location::Maze,hero,actions,d,0,false,{});
        }else if(room==77){
            GhostVisit deck;deck.startPatrol();
            deck.draw(*screen,hero,actions,d,0);
        }else if(room==72){
            MagnetPuzzle cabin;
            cabin.phase=index<4?MagnetPuzzle::Search:MagnetPuzzle::Return;
            cabin.captain.pos={144,116}; // Movimiento posterior al inicio del texto.
            cabin.draw(*screen,Location::CaptainRoom,hero,actions,d,0,false,{},{});
        }else if(room==86){
            NavigatorTalk nav;
            nav.portrait=true;
            nav.draw(*screen,actions,d);
        }else if(room==70&&who==255){
            Catacombs caves;
            caves.draw(*screen,Location::Cliff,hero,actions,d,0,false,{});
        }else if(room==73||room==75){
            FeatherPuzzle cargo;
            cargo.draw(*screen,Location(room),hero,actions,d,0,false,{},{});
        }else{
            RootReturn home;
            home.phase=room==70?RootReturn::CrewMenu:RootReturn::Arrival;
            home.draw(*screen,hero,actions,d);
        }
        return screen;
    };
    auto actual=draw(line),expected=draw(U" ");
    for(int i=0;i<count;++i){
        int at,color;
        if(!(std::cin>>at>>color)||at<0||at>=320*144||color<0||color>255)return false;
        expected->pixels[at]=expected->palette[color];
    }
    int diff=0;
    for(size_t i=0;i<actual->pixels.size();++i)diff+=actual->pixels[i]!=expected->pixels[i];
    std::cout<<diff<<'\n';
    return true;
}

int main(){
    std::string action;
    while(std::cin>>action){
        if(action=="detail"){if(!detail())std::cout<<"invalid\n";}
        else if(action=="speech"){if(!speech())return 2;}
        else if(action=="squeak"){if(!squeak())return 2;}
        else if(action=="patrol"){if(!patrol())return 2;}
        else if(action=="deckIdle"){if(!deckIdle())return 2;}
        else if(action=="cabin"){if(!cabinAlarm())return 2;}
        else if(action=="gaze")portrait();
        else if(action=="handover")handover();
        else if(action=="lights")lights();
        else if(action=="magnet")magnet();
        else if(action=="bob")bob();
        else if(action=="bobMenu"){if(!bobMenu())return 2;}
        else if(action=="bobReaction")bobReaction();
        else if(action=="head")head();
        else if(action=="cliff")cliffRoutes();
        else if(action=="crew")crewRoutes();
        else if(action=="sinking")sinking();
        else if(action=="spray")spray();
        else return 1;
    }
}
