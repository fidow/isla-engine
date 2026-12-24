// Recoge los cambios de estado de la parte III. Usar con reloj_isla.py.
#include "game/partida.hpp"
#include "game/debug.hpp"
#include <iostream>
#include <stdexcept>
using namespace lookout;
using namespace lookout::departure;

template<class... Values> static void row(const char* label,Values... values){
    std::cout<<label;
    ((std::cout<<' '<<values),...);
    std::cout<<'\n';
}
template<class Step> static int until(Step step){
    for(int tick=1;tick<=2000;++tick)if(step())return tick;
    throw std::runtime_error("La secuencia no terminó");
}

static void villageTrace(Actor& hero){
    VillageVisit tribe;
    Dialogue text;
    int pending=0;
    Location room=Location::Village;
    auto measure=[&](){
        if(text.empty())return;
        auto at=tribe.speechAt(room,hero.pos,text.current().pose);
        text.wrapCurrent(prologue::smallFont,Screen::fixedSpeechWidth(at.x));
    };
    hero.pos={405,138};
    tribe.intro(text);
    while(!text.empty()){
        measure();
        row("introduccion",text.current().pose,text.current().duration);
        text.advance();
    }
    tribe.escape(hero,room);
    for(int tick=0;room==Location::Village&&tick<=900;++tick){
        if(tick%3==0)row("fuga",tick,hero.pos.x,hero.pos.y,int(hero.facing),tribe.escapeScale(),
                           tribe.escapeCamera,text.remainingPages());
        measure();text.step();
        tribe.step(hero,room,text,pending);
    }
    if(room!=Location::North||!text.empty())throw std::runtime_error("Fuga");
    for(int i=0;i<3;++i){
        for(int tick=0;tick<=57;tick+=3){
            auto state=VillageVisit::hostRoute(i).at(tick);
            row("bienvenida",i,tick,state.pos.x,state.pos.y,int(state.facing));
        }
        for(bool guide:{false,true}){
            for(int tick=0;tick<=75;tick+=3){
                auto state=VillageHost::leaving(i,tick,guide);
                row("retirada",i,int(guide),tick,state.pos.x,state.pos.y,int(state.facing));
            }
        }
    }
    tribe.begin(tribe.WaitGift);
    room=Location::Village;
    row("ofrenda",until([&]{tribe.step(hero,room,text,pending);return !text.empty();}));
    text.clear();
    tribe.favor.facts=VillageFavor::Promise;
    for(bool repeat:{false,true}){
        if(repeat)tribe.favor.facts|=VillageFavor::Repeated;
        tribe.begin(tribe.ResumeHosts);
        row("reinicio",until([&]{tribe.step(hero,room,text,pending);return !tribe.busy();}));
    }
    for(int tick=0;tick<67;++tick)row("puerta",tribe.doorFrame(tick));
    GuideDelivery gift;
    hero.pos={425,136};
    gift.start(hero,true);
    for(int tick=0;tick<1000;++tick){
        auto stage=gift.stage;
        text.clear();
        bool done=gift.step(hero,text);
        if(stage==gift.Lift||stage==gift.Return||stage==gift.Leaving||stage==gift.Farewell)
            row("entrega",int(stage),int(gift.showingHead()),gift.host(0).pos.x,gift.host(1).pos.x,gift.host(2).pos.x);
        if(done)return;
    }
    throw std::runtime_error("Entrega");
}

static void gateTrace(Actor& hero){
    PlazaGate gate;
    Dialogue text;
    for(int id:{734,735,736,737,738,739,740,741,743}){
        if(!gate.beginIdol(id,Verb::Take,hero))throw std::runtime_error("Ídolo");
        row("idolo",until([&]{return !gate.handling(hero);}));
    }
    int pending=0;
    Location room=Location::Sanctuary;
    gate.begin(gate.Ear);
    for(int tick=0;tick<400&&gate.busy();++tick){
        if(tick%3==0)row("oreja",int(room),gate.phase==gate.Ear?gate.keyPose(gate.frame).first:0,gate.mouthTile());
        gate.passage(room,hero,pending,text);
    }
    if(!gate.opened)throw std::runtime_error("Boca cerrada");
    auto& map=Atlas::mask(Location::Plaza,Atlas::Foot,false);
    hero.pos=nearest(map,plaza::approach149).point;
    gate.ape.pos=nearest(map,{610,132}).point;
    gate.begin(gate.Closing);
    auto step=[&]{gate.step(hero,pending,true,map);};
    row("nariz",until([&]{step();return gate.phase==gate.Copying;}));
    until([&]{step();return gate.phase==gate.ClimbNose;});
    row("nariz",gate.lift,gate.noseUp-gate.lift,gate.pull-gate.noseUp,until([&]{step();return gate.latched;}));
}

static void crackTrace(Actor& hero){
    Dialogue text;
    CrackPuzzle gap;
    gap.held=gap.selected=1;
    gap.phase=gap.Tie;
    auto pose=[&](int next){return until([&]{gap.step(hero,text);return hero.pose==next;});};
    row("amarre",pose(7));
    row("amarre",pose(0));
    for(bool down:{true,false}){
        gap.level=down?0:1;
        gap.destination=down?1:0;
        gap.frame=0;gap.phase=down?gap.Descend:gap.Ascend;
        hero.path.clear();hero.pose=8;
        row("grieta",pose(down?9:11));
        row("grieta",pose(10));
        row("grieta",pose(0));
    }
}

static void waterTrace(Actor& hero){
    Dialogue text;
    RiverState dam;
    for(int x=247;x<=263;++x)for(int y=128;y<=144;++y)
        row("distancia",x,y,int(dam.nearDam({x,y})));
    Atlas fort;
    for(int x=115;x<=123;++x)for(int y=53;y<=61;++y)
        row("cercania",x,y,int(fort.nearFort(Location::West,{x,y})));
    fort.fortAction(hero,844,Verb::Push,text);
    row("fuerte",until([&]{fort.fortStep(hero);return fort.spilled();}));
    fort.fortAction(hero,848,Verb::Take,text);
    row("fuerte",until([&]{fort.fortStep(hero);return fort.powder;}));
    row("fuerte",until([&]{fort.fortStep(hero);return !fort.fortBusy();}));
    dam.phase=dam.Strike;
    dam.onDam=dam.primed=true;
    hero.pos=river::approach191;
    hero.path.clear();
    auto pose=[&](int next){return until([&]{dam.step(hero,text);return hero.pose==next;});};
    row("piedra",pose(10));
    row("piedra",pose(13));
    row("piedra",pose(0));
    row("presa",pose(11));
    row("presa",pose(0));
    row("presa",until([&]{dam.step(hero,text);return dam.phase==dam.Flood;}));
    row("presa",until([&]{return dam.step(hero,text);}));
    row("lente",dam.focusStart,dam.focusEnd-dam.focusStart);
    row("catalejo",Telescope::raiseTime,Telescope::tiltTime,Telescope::levelTime,Telescope::lowerTime);
    row("escalones",SummitScene::stairDuration);
    row("cumbre",SummitScene::fallAt,SummitScene::windowAt,SummitScene::buttonsAt,SummitScene::bounceAt,
                  SummitScene::closeAt,SummitScene::speakerAt);
    row("herman",HermanVisit::fortDelay,HermanVisit::landDelay,HermanVisit::landDelay,
                  HermanVisit::beachDelay,HermanVisit::stayDelay);
    BoatWake wake;
    hero.path={{180,160}};
    row("estela",until([&]{wake.step(Location::Jungle,true,hero);return wake.marks[0].age==0;}));
    row("estela",until([&]{wake.step(Location::Jungle,true,hero);return wake.marks[0].age<0;}));
    Vultures birds;
    birds.enter(hero.pos);
    row("buitres",birds.wait,birds.returnAt(),birds.spiralAt(),birds.completeAt(),birds.stableAt());
}

static void freeWalk(int room,Point start,Direction facing,Point dest){
    auto game=debug::create(debug::destinations[debug::VillageStart]);
    auto& hero=game->hero;
    auto& land=game->landing;
    game->location=Location(room);
    land.atlas.visitor.plazaSeen=true;
    hero.pos=start;hero.facing=facing;hero.path.clear();
    land.atlas.walkOnFoot(hero,game->location,dest);
    for(int tick=0;tick<=600;++tick){
        if(tick%3==0)row("marcha",room,tick,hero.pos.x,hero.pos.y,int(hero.facing));
        if(!land.atlas.entryWalk)return;
        land.step(hero,game->location);
    }
    throw std::runtime_error("Marcha libre");
}

static void monkeyTrace(Actor& hero){
    Dialogue text;
    auto random=[](int){return 0;};
    for(int dir=0;dir<4;++dir)for(int other=0;other<4;++other)for(int x:{89,260}){
        GroveVisit visit;
        hero.pos={x,101};hero.facing=Direction(dir);hero.path.clear();
        visit.ape.facing=Direction(other);
        visit.offer=visit.Fruit;visit.offeredFruit=1;
        visit.beginApproach(hero);
        for(int tick=0;tick<=180;++tick){
            if(tick%3==0)row("mono",x,dir,other,tick,hero.pos.x,hero.pos.y,int(hero.facing),
                              int(visit.ape.facing),visit.ape.pose,visit.fed);
            if(visit.motion==visit.Eat)break;
            visit.step(hero,text,random);
        }
        if(!visit.fed)throw std::runtime_error("No se entregó la fruta");
    }
    GroveVisit visit;
    visit.motion=visit.ToTree;
    visit.walkApe({73,103});
    for(int tick=0;tick<=180;++tick){
        if(tick%3==0)row("arbol",tick,visit.ape.pos.x,visit.ape.pos.y,int(visit.ape.facing));
        if(visit.motion==visit.Climb)return;
        visit.step(hero,text,random);
    }
    throw std::runtime_error("No llegó al árbol");
}

static void birdTrace(Actor& hero){
    // Una sola secuencia para todos los tramos. La visita al claro entre
    // playas consume una tirada del mismo generador que los dos actores.
    SeaBirds sky;
    isla::ScriptRandom random;
    for(int id:{20,11,15,80,130,131,132}){
        if(id==130)random(2);
        for(int tick=0;tick<=720;++tick){
            hero.pos.x=tick<360?160:450;
            sky.step(Location(id),hero,random);
            if(tick%3)continue;
            for(int i=0;i<2;++i){
                auto& bird=sky.birds[i];
                auto dest=bird.path.front();
                row("aves",id,tick,i,bird.pos.x,bird.pos.y,int(bird.facing),dest.x,dest.y,random.first,random.second);
            }
        }
    }
}

static void hermanTrace(){
    auto leg=[](HermanVisit& npc,Location where,HermanVisit::Phase phase,Point goal,int id){
        npc.move(phase,goal);
        row("herman",id,0,npc.pos.x,npc.pos.y,int(npc.facing));
        for(int tick=1;tick<=600;++tick){
            bool done=npc.advance(where,nullptr);
            if(tick%3==0)row("herman",id,tick,npc.pos.x,npc.pos.y,int(npc.facing));
            if(done)return;
        }
        throw std::runtime_error("Herman no llegó al destino");
    };
    for(int route:{0,1}){
        HermanVisit npc;
        npc.pos=walkTarget(fort::scene.map,fort::approach847).point;
        npc.facing=Left;
        leg(npc,Location::Fort,npc.Approach,route?Point{211,127}:Point{179,129},3*route);
        npc.facing=route?Left:Right;
        leg(npc,Location::Fort,npc.FortWalk,route?Point{201,127}:fort::approach848,3*route+1);
        npc.facing=route?Left:Right;
        leg(npc,Location::Fort,npc.Leaving,fort::approach847,3*route+2);
    }
    HermanVisit npc;
    npc.pos={120,165};npc.facing=Front;
    leg(npc,Location::Summit,npc.Entering,{120,141},6);
    leg(npc,Location::Summit,npc.Leaving,{120,165},7);
    npc.pos={154,190};npc.facing=Front;
    leg(npc,Location::Pond,npc.Approach,{152,132},8);
    leg(npc,Location::Pond,npc.Leaving,{154,190},9);
}

static void cursorTrace(){
    for(int number:{3,4,73,5,17}){
        bool flying=number==5||number==17;
        const auto& suit=number==3?hiker:number==4?rowboat:number==73?smallMonkey:number==5?vulture:gull;
        for(int d=0;d<4;++d)for(int pose:{2,3,27}){
            if(flying!=(pose==27)||(flying&&d!=Front))continue;
            for(int x=160;x<168;++x){
                Actor who{suit,{x,100},Direction(d),{},0,pose};
                for(int y=95;y<=103;++y){
                    unsigned mask=0;
                    for(int i=0;i<32;++i)if(overMapActor({144+i,y},who,suit))mask|=1u<<i;
                    row("cursor",number,d,pose,x,y,mask);
                }
            }
        }
    }
}

static void rockTrace(Actor& hero){
    for(int aim=1;aim<=7;++aim){
        Dialogue text;
        bool lost=false;
        BoulderShot shot;
        shot.act(123,Verb::Push,hero,text,aim);
        for(int tick=1;tick<300;++tick){
            shot.step(hero,text,lost,false);
            if(tick%3)continue;
            if(shot.phase>shot.Fall||shot.phase==shot.Idle){
                row("roca",aim,tick,0,0,0,0);
                break;
            }
            if(shot.sound)row("roca",aim,tick,shot.sound,0,0,0);
            if(shot.phase==shot.Bounce){
                int n=shot.tick/3;
                if(n==10||n==11||n==22)continue;
            }else if(shot.phase!=shot.Rise&&shot.phase!=shot.Fall)continue;
            auto [p,scale]=shot.trajectory();
            if(scale)row("roca",aim,tick,shot.phase==shot.Bounce?202:201,p.x,p.y,scale);
        }
    }
}

int main(int argc,char** argv){
    auto game=debug::create(debug::destinations[debug::VillageStart]);
    auto& hero=game->hero;
    if(argc==2&&std::string_view(argv[1])=="--roca"){rockTrace(hero);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--cursor"){cursorTrace();return 0;}
    if(argc==2&&std::string_view(argv[1])=="--mono"){monkeyTrace(hero);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--aves"){birdTrace(hero);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--herman"){hermanTrace();return 0;}
    villageTrace(hero);
    gateTrace(hero);
    crackTrace(hero);
    waterTrace(hero);
    freeWalk(25,{506,133},Left,{350,136});
    freeWalk(12,{224,136},Right,{650,118});
}
