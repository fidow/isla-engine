#include "game/debug_menu.hpp"
#include "game/cinematics/prologo.hpp"
#include <cstdio>
#include <string_view>
#include "engine/core/random.hpp"
static bool capasDeTraje(){
    using namespace lookout;
    const auto& original=shore::pulley;
    const Font font{};
    auto actual=std::make_unique<Screen>(shore::scene.colors,shore::scene.mask,font);
    auto expected=std::make_unique<Screen>(*actual);
    constexpr int shift[]={0,-1,-2,1};
    constexpr int frames[]={0,0,1,1,2,2,3,3,0,0,2,2,0,0};
    for(int scale:{40,119,255})for(auto direction:{Front,Back}){
        for(int step=0;step<14;++step){
            Actor actor{original,{160,56},direction,{},step*5,2};
            actual->pixels.fill(0);expected->pixels.fill(0);
            actor.render(*actual,0,scale,0);
            int base=frames[step];
            auto draw=[&](int i,int dy){
                Cell c=original.cells.at(i);
                c.y+=dy;
                expected->draw(original.atlas,c,actor.pos,false,scale,0,0);
            };
            draw(base,0);
            draw(direction==Front?4:9,shift[base]);
            if(direction==Front)draw(5+base,shift[base]);
            if(actual->pixels!=expected->pixels)return false;
        }
    }
    // Capa oculta, sustitución y huecos. Solo las imágenes finales suman.
    auto suit=original;
    suit.actions.clear();
    suit.actions[4]={{0,false,{0}},{2,false,{1}},{4,false,{4}},{8,false,{6}}};
    suit.actions[32]={{0,false,{-1}},{2,false,{3}}};
    suit.cells[0].dx=71;suit.cells[1].dy=66;
    suit.cells[3].dx=13;suit.cells[3].dy=-5;
    suit.cells[4].dx=-7;suit.cells[4].dy=14;
    Actor actor{suit,{125,67},Left,{},0,8};
    for(int scale:{91,255}){
        actual->pixels.fill(0);expected->pixels.fill(0);
        actor.render(*actual,0,scale,0);
        auto draw=[&](int id,int x,int y){
            auto c=suit.cells.at(id);
            c.x+=x;c.y+=y;
            expected->draw(suit.atlas,c,actor.pos,true,scale,0,0);
        };
        draw(3,0,0);draw(4,13,5);draw(6,6,-9);
        if(actual->pixels!=expected->pixels)return false;
    }
    return true;
}
static bool indicaciones(){
    using namespace isla;
    using Maze=lookout::departure::Catacombs;
    Maze maze;
    maze.left=1;maze.right=12;maze.side=1;maze.target=510;maze.rebuild();
    if(maze.direction({517,53})!=Back||maze.direction({517,55})!=Back||
       maze.direction({516,53})!=Right)return false;
    // LS 207. El actor 11 sigue la línea superior a escala reducida.
    constexpr std::array<Point,3> steps{{{427,53},{433,53},{438,53}}};
    if(maze.bearingPath({422,53},*maze.door(510))!=steps||maze.direction({422,53})!=Right)return false;
    {
        Actor actor{lookout::departure::navigator,{517,53},Front,{}};
        actor.path.push_back({570,53});
        for(int i=0;i<12;++i)maze.advanceBearing(actor);
        if(!maze.readingExit||maze.indication(actor.pos)!=4)return false;
        actor.path.clear();actor.pos={570,53};
        for(int i=0;i<15;++i){
            maze.advanceBearing(actor);
            if(maze.indication(actor.pos)!=4)return false;
        }
        maze.advanceBearing(actor);
        if(maze.indication(actor.pos)!=Left||maze.bearingFacing!=Left)return false;
        actor.path.push_back({517,53});
        for(int i=0;i<3;++i)maze.advanceBearing(actor);
        actor.path.clear();actor.pos={517,53};
        maze.advanceBearing(actor);
        if(maze.indication(actor.pos)!=Back||maze.searching())return false;
        maze.equipped=true;maze.bearingFacing=Front;
        actor.path.push_back({570,53});
        for(int i=0;i<3;++i)maze.advanceBearing(actor);
        actor.path.clear();actor.pos={570,53};
        for(int i=0;i<3;++i)maze.advanceBearing(actor);
        actor.path.push_back({567,53});
        for(int i=0;i<3;++i)maze.advanceBearing(actor);
        actor.path.clear();actor.pos={567,53};
        for(int i=0;i<10;++i)maze.advanceBearing(actor);
        if(maze.direction(actor.pos)!=Back||maze.indication(actor.pos)!=Left||
           maze.guidePose(lookout::Location::Maze,actor)!=13)return false;
    }
    maze.left=3;maze.right=11;maze.target=538;maze.rebuild();
    if(maze.direction({587,53})!=Right||maze.direction({599,53})!=Right||
       maze.direction({600,53})!=Front||maze.direction({611,53})!=Front)return false;
    {
        Maze m;
        m.left=1;m.right=11;m.side=1;m.rebuild();
        Actor hero{lookout::departure::navigator,{611,53},Front,{}};
        m.walk(hero,{585,53});
        for(int x:{605,599,594,588,585}){
            for(int i=0;i<ScriptClock::cycles(1);++i)m.stepWalk(hero);
            if(hero.pos!=Point{x,53}||hero.facing!=Left||m.walking(hero)!=(x!=585))return false;
        }
        m.walk(hero,{323,53});
        for(int i=1;i<=6;++i){
            m.stepWalk(hero);
            if(hero.pos!=Point{585,53}||!hero.path.empty()||m.walking(hero)!=(i<6))return false;
        }
    }
    // LS 202 observa X 328 al ciclo siguiente de cruzar X 336.
    // La primera franja coincide con el primer paso hacia X 304.
    {
        Maze m;
        m.left=1;m.right=11;m.side=1;m.rebuild();
        Actor hero{lookout::departure::navigator,{484,56},Front,{}};
        int pending=906;
        m.walk(hero,{323,117});
        for(int cycle=1;cycle<=90;++cycle){
            for(int j=0;j<ScriptClock::cycles(1);++j){
                if(m.pan)m.advanceCamera(hero);
                else m.stepMaze(hero,pending);
            }
            if(m.cameraLeft()!=320-8*std::max(0,cycle-50))return false;
            if(cycle==50&&(hero.pos!=Point{328,116}||pending!=906))return false;
            if(cycle==51&&(hero.pos!=Point{320,116}||pending))return false;
            if(cycle>=52&&(hero.pos!=Point{315,116}||m.walking(hero)))return false;
        }
        m.advanceCamera(hero);
        if(m.returnEdge!=315||m.pan)return false;
        pending=906;
        m.walk(hero,{316,117});
        for(int cycle=1;cycle<=2;++cycle){
            for(int j=0;j<ScriptClock::cycles(1);++j){
                if(m.pan)m.advanceCamera(hero);
                else m.stepMaze(hero,pending);
            }
            if(cycle==1&&(hero.pos!=Point{316,117}||m.cameraLeft()!=0))return false;
            if(cycle==2&&(hero.pos!=Point{323,117}||m.cameraLeft()!=8))return false;
        }
    }
    // LS 200 cierra la zona 29 aunque siga visible la pieza 15.
    {
        Maze m;
        m.left=4;m.right=15;m.side=1;m.rebuild();
        Actor hero{lookout::departure::navigator,{336,117},Front,{}};
        if(m.map.areas.at(29).blocked())return false;
        m.replaceHalf(hero,7);
        if(!m.changed29()||!m.map.areas.at(29).blocked())return false;
        m.side=0;
        m.replaceHalf(hero,16);
        if(m.changed29()||m.map.areas.at(29).blocked())return false;
        m.replaceHalf(hero,13);
        if(!m.changed29()||m.map.areas.at(29).blocked())return false;
    }
    // LS 203 cambia la pieza en el ciclo 32. LS 206 ya ha agotado
    // las cinco puertas y debe continuar por los pasos en el ciclo 34.
    {
        Maze m;
        m.left=8;m.right=16;m.side=1;m.entry=507;m.target=906;m.equipped=true;
        m.random={1685046375u,386847758u};m.rebuild();
        Actor hero{lookout::departure::navigator,{336,117},Front,{}};
        m.resetWalk(hero);
        m.pan=ScriptClock::cycles(32)+1;
        while(m.pan){
            m.advanceGuide(hero);
            m.advanceCamera(hero);
            m.animateHead(lookout::Location::Maze,hero,false);
        }
        if(m.probeTicks!=ScriptClock::cycles(4))return false;
        if(m.left!=6||m.target!=906||m.random!=ScriptRandom{941698294u,2338626883u})return false;
    }
    // Desviar el paseo de la 538 a una zona aislada. El tramo actual
    // se completa después de esperar un ciclo.
    {
        Maze m;
        m.left=10;m.right=18;m.side=1;m.rebuild();
        Actor hero{lookout::departure::navigator,{611,53},Front,{}};
        m.resetWalk(hero);
        m.walk(hero,{585,53});
        int cycle=0;
        for(int expected:{605,605,599,594,588,585}){
            if(++cycle==2)m.walk(hero,{336,117});
            for(int j=0;j<ScriptClock::cycles(1);++j)m.stepWalk(hero);
            if(hero.pos!=Point{expected,53})return false;
        }
    }
    // LS 201. La semilla 17 da tres veces la pieza 11 antes de elegir la 12.
    maze.legacySeed=17;
    if(maze.roll(0,true,11)!=12||maze.legacySeed!=1276228565u)return false;
    for(bool first:{false,true}){
        Maze check;
        check.left=1;check.right=12;check.side=1;check.target=510;check.rebuild();
        check.equipped=true;check.turn.first=first;
        Actor actor{lookout::departure::navigator,{517,53},Front,{}};
        actor.path.push_back({570,53});
        for(int tick=0;tick<=10;++tick){
            if(tick==4){actor.path.clear();actor.pos={570,53};}
            int expected=tick<(first?10:9)?(first?17:12):13;
            for(int i=0;i<ScriptClock::cycles(1);++i){
                check.advanceGuide(actor);
                if(check.guidePose(lookout::Location::Maze,actor)!=expected)return false;
            }
        }
    }
    auto firstRoom=[](std::optional<unsigned> seed,int west,int east,int entrance){
        Maze caves;
        caves.legacySeed=seed;
        Actor hero{lookout::departure::navigator,{0,0},Front,{}};
        auto room=lookout::Location::HellHall;
        caves.enter(hero,room,false);
        return room==lookout::Location::Maze&&caves.left==west&&caves.right==east&&caves.entry==entrance;
    };
    if(!firstRoom(std::nullopt,10,17,538))return false;
    // EN 007B ejecuta la guía si el objeto pertenece a Guybrush,
    // aunque todavía no lo lleve en la mano.
    for(bool owns:{false,true}){
        Maze caves;
        Actor hero{lookout::departure::navigator,{0,0},Front,{}};
        auto room=lookout::Location::HellHall;
        caves.enter(hero,room,owns);
        if(caves.entry!=538||caves.equipped)return false;
        if(owns){
            if(caves.target!=538||caves.probeTicks!=ScriptClock::cycles(3)||
               caves.random!=ScriptRandom{825400200u,2539019475u})return false;
        }else if(caves.target||caves.searching()||
                 caves.random!=ScriptRandom{3157340827u,784644786u})return false;
    }
    // 7193 rechaza el grupo cero, 5 descarta una puerta ausente y 22
    // regenera el par 5/16 sin cuevas móviles antes de admitir el grupo cero.
    if(!firstRoom(7193,4,13,507)||!firstRoom(5,4,16,507)||!firstRoom(22,1,11,538))return false;
    // Semilla local 7193. Con repeticiones, el quinto objeto distinto
    // aparece en el sorteo 11. Los dos siguientes dan 906 y 905.
    auto guide=[&](int a,int b,int entry,Point from,int expected,unsigned state){
        maze.left=a;maze.right=b;maze.entry=entry;maze.side=from.x>=320;
        maze.legacySeed=7193;maze.rebuild();maze.guide(from);
        return maze.target==expected&&maze.legacySeed==state;
    };
    if(!guide(1,12,538,{585,53},510,101930660u)||
       !guide(4,14,538,{585,53},538,1912609246u)||
       !guide(4,14,507,{165,56},906,2540484517u)||
       !guide(9,18,507,{101,56},905,758973632u)||
       !guide(1,11,509,{159,47},509,758973632u))return false;
    return Maze::facingProbe({20,60},{8,61})==Left&&
           Maze::facingProbe({20,60},{9,59})==Back&&
           Maze::facingProbe({20,60},{31,61})==Front&&
           Maze::facingProbe({20,60},{32,59})==Right;
}
static bool coloresActores(){
    using namespace lookout;
    using namespace isla;
    std::array<Color,256> paletteProbe{};
    for(int i=0;i<256;++i)paletteProbe[i]=0xff000000u+i;
    auto s=std::make_unique<Screen>(paletteProbe.data(),estate::foyer::scene.mask,font);
    auto expected=std::make_unique<Screen>(paletteProbe.data(),estate::foyer::scene.mask,font);
    estate::OfficeEffects noise;
    noise.pose=6;
    noise.pos={160,75};
    const auto& burst=estate::foyer::burst;
    Actor mark{burst,noise.pos,Front,{},0,6};
    std::array<Byte,16> original{};
    std::copy_n(burst.atlas.colors,16,original.begin());
    auto adjusted=original;
    adjusted[1]=adjusted[9]=3;
    adjusted[4]=adjusted[12]=5;
    for(bool enabled:{false,true,false}){
        s->pixels.fill(0);
        expected->pixels.fill(0);
        s->mode4=enabled;
        noise.draw(*s);
        mark.renderActions(*expected,0,255,0,burst,0,(enabled?adjusted:original).data());
        if(s->pixels!=expected->pixels)return false;
        if(enabled){
            expected->pixels.fill(0);
            mark.render(*expected,0,255,0);
            if(s->pixels==expected->pixels)return false;
        }
    }
    // El índice 0 del viajero sigue siendo transparente al cambiar la tinta.
    s->mode4=true;
    s->pixels.fill(0);
    expected->pixels.fill(0);
    Actor traveller{island::traveller,{160,75},Front,{}};
    traveller.renderMode4(*s,{{0,15}},0,255,0);
    traveller.render(*expected,0,255,0);
    return s->pixels==expected->pixels&&std::equal(original.begin(),original.end(),burst.atlas.colors);
}
static bool prologoModo4(){
    using namespace lookout;
    namespace p=lookout::prologue;
    p::Opening opening;
    opening.start();
    auto s=std::make_unique<Screen>(p::palette,p::foreground,font);
    auto model=std::make_unique<Screen>(p::palette,p::foreground,font);
    s->mode4=model->mode4=true;
    opening.tick=p::islandAt;
    if(opening.current(true)!=0||opening.current()!=-1)return false;
    opening.tick+=63;
    if(opening.current(true)!=1||opening.current()!=0)return false;
    for(int tick:{p::islandAt,p::titleAt}){
        p::drawBackdrop(*s,tick,p::islandAt,p::titleAt);
        model->background(p::scene.background,0);
        if(tick==p::titleAt)model->tile(p::img113,{48,24},0);
        if(s->pixels!=model->pixels)return false;
    }
    return true;
}
static bool coloresSala(){
    using namespace lookout;
    std::array<Color,256> paletteProbe{};
    Byte ramp[17];
    for(int i=0;i<17;++i){ramp[i]=Byte(i);paletteProbe[i]=0xff000000u+i;}
    Screen screen{paletteProbe.data(),{},font};
    auto check=[&](Bitmap background,std::initializer_list<std::pair<int,int>> changes){
        Bitmap pattern{17,1,ramp};
        pattern.mode4Colors=background.mode4Colors;
        if(!pattern.mode4Colors)return false;
        for(bool enabled:{false,true}){
            screen.mode4=enabled;
            screen.background(pattern,0);
            {
                Screen::FullScreen nested(screen,paletteProbe.data());
                screen.background(Bitmap{17,1,ramp},1);
                if(screen.roomColors)return false;
            }
            if(screen.roomColors!=(enabled?pattern.mode4Colors:nullptr))return false;
            screen.background(pattern,0);
            screen.tile(Bitmap{17,1,ramp},{0,1},0);
            for(int i=0;i<17;++i){
                int expected=i;
                if(enabled)for(auto [source,target]:changes)if(i==target)expected=source;
                if(screen.pixels[i]!=paletteProbe[expected]||screen.pixels[320+i]!=paletteProbe[expected])return false;
            }
        }
        return true;
    };
    return check(departure::passage::background,{{5,8}})&&
           check(gym::background,{{15,7},{11,8},{3,1}})&&
           check(duel::road::background,{{12,8},{0,1},{3,0}})&&
           check(gym::inside::background,{{15,7},{5,8}})&&
           check(departure::sanctuary::background,{{5,8},{3,4}})&&
           check(woods::clearings.at(215).room->background,{{15,8},{15,14},{15,4}})&&
           check(woods::clearings.at(218).room->background,{{15,8},{15,14},{5,4}});
}
static bool checkInspector(lookout::debug::Navigator& menu,lookout::Coast& g){
    using lookout::debug::Inspector;
    const auto before=saveGame(g);
    menu.open=true;
    if(menu.hit({268,185})!=menu.inspectButton)return false;
    menu.inspect(g);
    auto& view=*menu.inspector;
    if(view.pages.size()!=15||view.pages.front().fields.front().value!=Inspector::number(int(g.location))
       ||menu.hit({25,185})!=menu.previousPage||menu.hit({155,185})!=menu.inspectButton
       ||menu.hit({290,185})!=menu.nextPage)return false;
    for(const auto& page:view.pages){
        if(page.fields.empty()||page.fields.size()>9||g.screen.textWidth(page.title)>165)return false;
        for(const auto& item:page.fields)
            if(item.name.empty()||item.value.empty()||g.screen.textWidth(item.name)>186
               ||g.screen.textWidth(item.value)>106)return false;
        menu.draw(g);
        view.move(1);
    }
    if(view.index!=0)return false;
    view.move(-1);
    if(view.index!=14)return false;
    menu.inspect(g);
    menu.open=false;
    return !menu.inspector&&saveGame(g)==before;
}
// El mismo selector del juego con un flujo compartido de prueba. El
// comparador externo ejecuta EN 39, LS 200 y LS 201 en este mismo orden.
static bool sorteosCuevas(bool log){
    using Maze=lookout::departure::Catacombs;
    isla::ScriptRandom random;
    int group=Maze::initialGroup;
    for(int round=0;round<128;++round){
        int previous=group;
        group=Maze::chooseGroup(previous,random);
        int west=Maze::choosePiece(group,false,0,random);
        int east=Maze::choosePiece(group,true,0,random);
        int nextWest=Maze::choosePiece(group,false,west,random);
        int nextEast=Maze::choosePiece(group,true,east,random);
        if(previous==group||west==nextWest||east==nextEast)return false;
        if(!round&&(group!=2||west!=10||east!=17||nextWest!=9||nextEast!=18))return false;
        if(log)std::printf("%d %d %d %d %d %u %u\n",group,west,east,nextWest,nextEast,
                           unsigned(random.first),unsigned(random.second));
    }
    return true;
}

static bool alcanceCuevas(bool trace,bool routes){
    using Maze=lookout::departure::Catacombs;
    for(int dx=-8;dx<=8;++dx)for(int dy=-8;dy<=8;++dy)
        if(Maze::withinExit({320+dx,53+dy},{320,53})!=(dx>-8&&dx<8&&dy>-8&&dy<8))return false;
    Maze maze;
    int total=0,accepted=0,hops=0,ties=0;
    for(int l=1;l<=10;++l)for(int r=11;r<=18;++r){
        if(Maze::piece(l).group!=Maze::piece(r).group)continue;
        maze.left=l;maze.right=r;maze.rebuild();
        for(int i=0;i<int(maze.map.routes.size());++i){
            for(auto range:maze.map.routes[i])for(int j=range.first;j<=range.last;++j){
                if(i==j)continue;
                if(l==3&&r==12){
                    if(i==18&&(j==50||j==57)&&range.next==19)++ties;
                    if(i==50&&j==18&&range.next==49)++ties;
                }
                ++hops;
                if(routes)std::printf("%d %d %d %d %d\n",l,r,i,j,range.next);
            }
        }
        for(const auto& door:maze.doors){
            auto p=door.approach;
            auto floor=isla::scriptFloor(maze.map,p).point;
            bool ok=Maze::withinExit(floor,p);
            ++total;accepted+=ok;
            if(trace)std::printf("%d %d %d %d %d %d %d %d\n",l,r,door.id,p.x,p.y,floor.x,floor.y,int(ok));
        }
    }
    return total==124&&accepted==112&&hops==6004&&ties==3;
}
static int sondaCuevas(){
    lookout::departure::Catacombs maze;
    int l,r,entry,id,initial;
    while(std::scanf("%d%d%d%d%d",&l,&r,&entry,&id,&initial)==5){
        if(!maze.validPiece(l,false)||!maze.validPiece(r,true)||initial<0||initial>3)return 1;
        if(l!=maze.left||r!=maze.right){maze.left=l;maze.right=r;maze.rebuild();}
        if(!maze.door(entry)||!maze.door(id))return 1;
        auto start=entry==538?isla::Point{585,53}:maze.door(entry)->approach;
        maze.probeExit(start,*maze.door(id),isla::Direction(initial),[](const auto& p){
            std::printf("%d %d %d %d %d ",p.pos.x,p.pos.y,int(p.facing),p.area,p.phase);
        });
        std::puts("");
    }
    return 0;
}
static int rumboCuevas(){
    lookout::departure::Catacombs maze;
    int l,r,x,y,id;
    while(std::scanf("%d%d%d%d%d",&l,&r,&x,&y,&id)==5){
        if(!maze.validPiece(l,false)||!maze.validPiece(r,true)||x<0||x>=640||y<0||y>=144)return 1;
        if(l!=maze.left||r!=maze.right){maze.left=l;maze.right=r;maze.rebuild();}
        if(!maze.door(id))return 1;
        maze.target=id;
        for(auto p:maze.bearingPath({x,y},*maze.door(id)))std::printf("%d %d ",p.x,p.y);
        std::printf("%d\n",maze.direction({x,y}));
    }
    return 0;
}
static int reorientarCuevas(){
    using namespace lookout::departure;
    Catacombs maze;
    maze.left=1;maze.right=12;maze.side=1;maze.target=510;maze.equipped=true;maze.rebuild();
    int start,stop,nearDoor,again,end,first;
    while(std::scanf("%d%d%d%d%d%d",&start,&stop,&nearDoor,&again,&end,&first)==6){
        if(start<1||start>=stop||stop>end||end>100||again<stop||again>end)return 1;
        maze.clearSearch();
        maze.turn.first=first!=0;
        maze.bearingFacing=isla::Front;
        isla::Actor actor{navigator,{517,53},isla::Front,{}};
        for(int tick=0;tick<end+10;++tick){
            bool moving=(tick>=start&&tick<stop)||(tick>=again&&tick<end);
            actor.path.clear();
            if(moving)actor.path.push_back({570,53});
            // La segunda marcha corta termina al otro lado del umbral
            // de 25. La sonda de la primera parada sigue mirando a la izquierda.
            bool brief=again>stop&&end<=stop+5;
            actor.pos.x=tick<stop||nearDoor?517:brief&&tick>=end?567:570;
            // Muestrear al inicio del ciclo de guiones, antes de mover los actores.
            maze.advanceGuide(actor);
            std::printf("%d %d ",maze.indication(actor.pos,moving),maze.guidePose(lookout::Location::Maze,actor));
            for(int i=1;i<isla::ScriptClock::cycles(1);++i)maze.advanceGuide(actor);
        }
        std::puts("");
    }
    return 0;
}
// Comparación con el dibujante DOS en research/perfiles_cuevas.py.
// Conservar los índices del traje, incluido el negro opaco, sin el fondo.
static int perfilesCuevas(bool dump){
    unsigned combined=2166136261u;
    using namespace lookout;
    using namespace lookout::departure;
    Color palette[256]{};
    for(int i=0;i<256;++i)palette[i]=i?i:256;
    auto& room=maze::scene;
    Font font{};
    auto screen=std::make_unique<Screen>(palette,room.mask,font);
    Catacombs m;
    for(int l=1;l<=10;++l)for(int r=11;r<=18;++r){
        if(m.piece(l).group!=m.piece(r).group)continue;
        m.left=l;m.right=r;m.rebuild();
        if(m.doors.size()==3)continue;
        for(auto& o:m.doors){
            if(m.crossing(o.id))continue;
            Point pos=o.id==538?Point{585,53}:walkTarget(m.map,o.approach).point;
            const auto& area=m.map.areas.at(nearest(m.map,pos).area);
            int scale=room.actorScale(area,pos.y);
            screen->camera=pos.x>=320?320:0;
            screen->background(room.background,0);
            m.drawPieces(*screen);
            Actor actor{navigator,pos,Front,{}};
            if(dump)std::printf("%d %d %d %d %d %d %d",l,r,o.id,pos.x,pos.y,scale,int(area.depth));
            for(auto facing:{Left,Right,Front,Back})for(int frame=0;frame<8;++frame){
                actor.facing=facing;
                screen->pixels.fill(0);
                actor.render(*screen,0,scale,area.depth,false,&navigator,12,0,Actor::OverlayTime::script(isla::ScriptClock::cycles(frame)));
                unsigned hash=2166136261u;
                for(unsigned i=0;i<320*144;++i)if(auto p=screen->pixels[i]){
                    hash=(hash^i)*16777619u;
                    hash=(hash^p)*16777619u;
                }
                combined=(combined^hash)*16777619u;
                if(dump)std::printf(" %08x",hash);
            }
            if(dump)std::puts("");
        }
    }
    if(!dump&&combined!=0xc2afbba6u){
        std::fprintf(stderr,"Traje 92 en las 58 entradas: %08x\n",combined);
        return 1;
    }
    return 0;
}
static int ritmoNavegante(bool dump){
    using namespace lookout::departure;
    using namespace isla;
    unsigned checksum=2166136261u;
    for(auto facing:{Left,Right,Front,Back})for(int pose=12;pose<=17;++pose){
        Actor hero{navigator,{484,56},facing,{}};
        for(int tick=0;tick<48;++tick){
            hero.tick=100+tick;
            auto layers=hero.sampleLayers(navigator,0,false,pose,0,{},true,Actor::OverlayTime::script(tick));
            if(dump)std::printf("%d %d %d %d %d %d %d\n",int(facing),pose,tick,layers[0],layers[1],layers[2],layers[3]);
            for(int i=0;i<4;++i)checksum=(checksum^unsigned(layers[i]))*16777619u;
        }
    }
    if(!dump&&checksum!=0x95c66107u)return 1;
    return 0;
}
// Mismo calendario de órdenes que research/marcha_navegante.py.
// Mantener la búsqueda activa para observar su fase al volver al reposo.
static int marchaNavegante(bool dump){
    using namespace lookout::departure;
    using namespace isla;
    unsigned checksum=2166136261u;
    for(int first=0;first<4;++first)for(int last=0;last<4;++last)
    for(int redirect=0;redirect<=int(first!=last);++redirect)for(int duration:{1,2,4,7,9}){
        Catacombs maze;
        maze.equipped=true;maze.turn.action=12;
        Actor hero{navigator,{484,56},Direction(first),{}};
        int stop=2+duration+2*redirect;
        for(int tick=0;tick<ScriptClock::cycles(stop+5);++tick){
            bool moving=!hero.path.empty();
            if(tick==ScriptClock::cycles(2))hero.path.push_back({520,56});
            if(tick==ScriptClock::cycles(2+2*redirect))hero.facing=Direction(last);
            if(tick==ScriptClock::cycles(stop))hero.path.clear();
            maze.animateHead(lookout::Location::Maze,hero,moving);
            auto time=maze.guideTime(12,hero);
            auto cells=hero.sampleLayers(navigator,0,false,12,0,{},true,time);
            if(dump)std::printf("%d %d %d %d %d %d %d %d %d\n",first,last,duration,redirect,tick,
                               cells[0],cells[1],cells[2],cells[3]);
            for(int i=0;i<4;++i)checksum=(checksum^unsigned(cells[i]))*16777619u;
        }
    }
    return !dump&&checksum!=0xbe5f04d7u;
}
static int marchaCuevas(bool cross=false,bool back=false,bool draw=false){
    using namespace lookout::departure;
    using namespace isla;
    Catacombs maze;
    ScriptRandom stream;
    int l,r,x,y,facing,tx,ty;
    while(std::scanf("%d%d%d%d%d%d%d",&l,&r,&x,&y,&facing,&tx,&ty)==7){
        if(!maze.validPiece(l,false)||!maze.validPiece(r,true)||facing<0||facing>3)return 1;
        if(back||l!=maze.left||r!=maze.right){maze.left=l;maze.right=r;maze.rebuild();}
        Actor hero{navigator,walkTarget(maze.map,{x,y}).point,Direction(facing),{}};
        maze.resetWalk(hero);
        maze.side=x>=320;
        maze.pan=0;maze.searchedDuringPan=false;
        maze.returnEdge=maze.entry=maze.target=0;
        for(int leg=0;leg<=int(back);++leg){
            if(leg){
                int replacement;
                if(!maze.pan)return 1;
                if(draw){
                    // Sólo los sorteos de LS 200/201 comparten este estado de prueba.
                    maze.random=stream;
                    replacement=maze.roll(maze.piece(l).group,!maze.side,maze.side?l:r);
                    stream=maze.random;
                }else if(std::scanf("%d",&replacement)!=1||!maze.validPiece(replacement,!maze.side)
                         ||maze.piece(replacement).group!=maze.piece(l).group)return 1;
                maze.replaceHalf(hero,replacement);
                if(draw){
                    unsigned long long active=0;
                    if(maze.map.areas.size()!=61)return 1;
                    for(size_t i=0;i<maze.map.areas.size();++i)
                        if(!maze.map.areas[i].blocked())active|=1ull<<i;
                    std::printf("%d %d %u %u %llu ",maze.left,maze.right,
                                unsigned(stream.first),unsigned(stream.second),active);
                }
                tx=maze.side?323:316;
            }
            maze.walk(hero,{tx,ty});
            int pending=cross?(ty==53?905:906):0;
            for(int i=0;i<512;++i){
                for(int j=0;j<ScriptClock::cycles(1);++j){
                    if(maze.pan)maze.advanceCamera(hero);
                    else maze.stepMaze(hero,pending);
                }
                if(leg==int(back))std::printf("%d %d %d %d ",hero.pos.x,hero.pos.y,int(hero.facing),maze.movement.trail.current);
                if(cross&&leg==int(back))std::printf("%d %d ",maze.cameraLeft(),int(maze.walking(hero)));
                if(!pending&&!maze.walking(hero)&&maze.pan<=ScriptClock::cycles(1))break;
            }
            if(maze.walking(hero))return 1;
        }
        std::puts("");
    }
    return 0;
}
static int intercaladoCuevas(){
    using namespace lookout::departure;
    using namespace isla;
    int l,r,x,y,entry,delay,passage;
    unsigned first,second;
    while(std::scanf("%d%d%d%d%d%d%d%u%u",&l,&r,&x,&y,&entry,&delay,&passage,&first,&second)==9){
        Catacombs m;
        if(!m.validPiece(l,false)||!m.validPiece(r,true)||delay<1||delay>40)return 1;
        m.left=l;m.right=r;m.side=x>=320;m.entry=entry;m.target=passage;m.equipped=true;
        m.random={first,second};m.rebuild();
        Actor hero{navigator,{x,y},Front,{}};
        m.resetWalk(hero);
        m.pan=ScriptClock::cycles(delay)+1;
        Catacombs::ProbeTrace trace;
        int elapsed=0,ready=-1;
        while(m.pan||m.probeTicks){
            bool probing=m.probeTicks>0;
            m.advanceGuide(hero);
            if(probing&&!m.probeTicks)ready=elapsed;
            auto previous=trace.size();
            if(m.pan)m.advanceCamera(hero,&trace);
            for(size_t i=previous;i<trace.size();++i){
                trace[i].start+=elapsed;
                trace[i].delivery+=elapsed;
            }
            m.animateHead(lookout::Location::Maze,hero,false);
            ++elapsed;
            if(elapsed>ScriptClock::cycles(512))return 1;
        }
        std::printf("%d %d %d %u %u %d",m.left,m.right,m.target,
                    unsigned(m.random.first),unsigned(m.random.second),ready);
        for(auto attempt:trace)std::printf(" %d %d %d %d %d",attempt.start,attempt.id,
            attempt.duration,attempt.delivery,int(attempt.accepted));
        std::puts("");
    }
    return 0;
}
static int entradaCuevas(){
    using namespace lookout::departure;
    using namespace isla;
    int previous,owns;
    unsigned first,second;
    while(std::scanf("%d%u%u%d",&previous,&first,&second,&owns)==4){
        if(previous<0||previous>2||owns<0||owns>1)return 1;
        Catacombs m;
        m.left=std::array{1,4,9}[previous];
        m.random={first,second};
        Actor hero{navigator,{0,0},Front,{}};
        auto room=lookout::Location::HellHall;
        Catacombs::ProbeTrace trace;
        m.enter(hero,room,owns,&trace);
        std::printf("%d %d %d %d %u %u %d",m.left,m.right,m.entry,m.target,
                    unsigned(m.random.first),unsigned(m.random.second),m.probeTicks);
        for(auto attempt:trace)std::printf(" %d %d %d %d %d",attempt.start,attempt.id,
            attempt.duration,attempt.delivery,int(attempt.accepted));
        std::puts("");
    }
    return 0;
}
static int serieEntradas(bool reload){
    using namespace lookout::debug;
    using namespace lookout::departure;
    auto game=create(destinations[MazeStart]);
    for(int i=0;i<128;++i){
        auto& m=game->landing.atlas.caves;
        Catacombs::ProbeTrace trace;
        int previous=int(m.probeFacing);
        m.enter(game->hero,game->location,game->landing.atlas.tribe.guide,&trace);
        std::printf("%d %d %d %d %d %d %u %u %d",previous,int(m.probeFacing),
                    m.left,m.right,m.entry,m.target,unsigned(m.random.first),
                    unsigned(m.random.second),m.probeTicks);
        for(auto attempt:trace)std::printf(" %d %d %d %d %d",attempt.start,attempt.id,
            attempt.duration,attempt.delivery,int(attempt.accepted));
        std::puts("");
        for(int tick=0;tick<2000&&(m.walking(game->hero)||m.searching()||m.hintDelay);++tick){
            game->step();
            if(!game->landing.text.empty())game->skip();
        }
        if(m.walking(game->hero)||m.searching()||m.hintDelay)return 2;
        if(reload){
            auto saved=lookout::saveGame(*game);
            auto copy=lookout::loadGame(saved);
            if(!copy||copy->landing.atlas.caves.probeFacing!=m.probeFacing||
               copy->landing.atlas.caves.random!=m.random||copy->landing.atlas.caves.target!=m.target){
                std::fprintf(stderr,"Entrada %d, piezas %d y %d, puerta %d\n",i,m.left,m.right,m.entry);
                return 3;
            }
            game=std::move(copy);
        }
    }
    return 0;
}
static int verbosCuevas(bool dump){
    using namespace isla;
    using namespace lookout::departure;
    using enum Verb;
    for(int id:{507,508,509,510,538}){
        for(auto verb:{Open,Close,Push,Pull,Walk,Take,Talk,Give,Use,Look,TurnOn,TurnOff}){
            Catacombs m;
            m.left=id==507?4:1;m.right=id==510?12:id==507?13:11;
            m.side=m.entranceSide(id);m.target=id;m.equipped=true;m.progress=5;
            m.rebuild();
            auto door=m.door(id);
            if(!door)return 1;
            Actor hero{navigator,door->approach,Front,{}};
            Dialogue text;
            auto room=lookout::Location::Maze;
            auto before=m.random;
            m.finish(hero,room,id,verb,text,true);
            int action=0;
            if(room==lookout::Location::Cliff){
                if(!text.empty()||m.progress!=6)return 1;
                action=2;
            }else{
                if(room!=lookout::Location::Maze||text.empty()||m.progress!=5||m.target!=id||
                   m.random!=before||hero.pos!=door->approach)return 1;
                if(text.current().text==lines.at("mazeCave").front())action=1;
                else{
                    Dialogue expected;
                    lookout::refusal(expected,verb);
                    if(expected.empty()||text.current().text!=expected.current().text)return 1;
                }
            }
            if(dump)std::printf("%d %d\n",id,action);
            if(action!=(verb==Look?int(id!=507&&id!=508):verb==Walk||id==538?2:0))return 1;
        }
    }
    return 0;
}
static bool salidaAnticipada(){
    using namespace lookout::debug;
    using namespace isla;
    auto game=create(destinations[MazeStart]);
    auto& m=game->landing.atlas.caves;
    m.left=10;m.probeFacing=Right;m.random={825400200u,2539019475u};
    m.enter(game->hero,game->location,true);
    if(m.entry!=507||m.target!=906||m.probeTicks!=ScriptClock::cycles(16))return false;
    for(int i=0;i<ScriptClock::cycles(5);++i)m.advanceGuide(game->hero);
    auto saved=lookout::saveGame(*game);
    auto start=saved.find(" TRIALS ");
    if(start==std::string::npos)return false;
    auto bad=saved;
    bad.insert(start+8,"0 ");
    if(lookout::loadGame(bad))return false;
    auto copy=lookout::loadGame(saved);
    if(!copy||lookout::saveGame(*copy)!=saved)return false;
    auto& c=copy->landing.atlas.caves;
    c.finish(copy->hero,copy->location,c.entry,Verb::Walk,copy->landing.text,true);
    if(copy->location!=lookout::Location::HellHall||c.probeFacing!=Right||
       c.random!=ScriptRandom{4031313906u,1286169689u})return false;
    for(int i=0;i<ScriptClock::cycles(2);++i)m.advanceGuide(game->hero);
    m.back(game->hero,game->location);
    return m.random==ScriptRandom{1224208929u,747320702u};
}
static int interrumpirCuevas(){
    using namespace lookout::debug;
    using namespace lookout::departure;
    int previous,facing;
    unsigned first,second;
    while(std::scanf("%d%u%u%d",&previous,&first,&second,&facing)==4){
        if(previous<0||previous>2||facing<0||facing>3)return 1;
        auto game=create(destinations[MazeStart]);
        auto& m=game->landing.atlas.caves;
        m.left=std::array{1,4,9}[previous];
        m.random={first,second};m.probeFacing=isla::Direction(facing);
        m.enter(game->hero,game->location,true);
        int reloads=0;
        while(m.probeTicks){
            auto leave=[](auto& caves,auto hero){
                auto room=lookout::Location::Maze;
                isla::Dialogue text;
                caves.finish(hero,room,caves.entry,isla::Verb::Walk,text,true);
                return room==lookout::Location::HellHall&&!caves.searching()&&!caves.target;
            };
            auto test=m;
            if(!leave(test,game->hero))return 2;
            std::printf("%u %u %d ",unsigned(test.random.first),unsigned(test.random.second),int(test.probeFacing));
            if(!m.walking(game->hero)){
                auto saved=lookout::saveGame(*game);
                auto copy=lookout::loadGame(saved);
                if(!copy)return 3;
                auto& restored=copy->landing.atlas.caves;
                if(!leave(restored,copy->hero)||test.random!=restored.random||test.probeFacing!=restored.probeFacing)return 4;
                ++reloads;
            }
            for(int j=0;j<isla::ScriptClock::cycles(1);++j){
                m.advanceGuide(game->hero);
                int pending=0;
                m.stepMaze(game->hero,pending);
            }
        }
        std::printf("%d\n",reloads);
    }
    return 0;
}
static int desvioCuevas(bool reload){
    using namespace lookout::debug;
    using namespace isla;
    int previous,facing,y,repeat;
    unsigned first,second;
    while(std::scanf("%d%u%u%d%d%d",&previous,&first,&second,&facing,&y,&repeat)==6){
        if(previous<0||previous>2||facing<0||facing>3||(y!=53&&y!=117))return 1;
        auto game=create(destinations[MazeStart]);
        auto& start=game->landing.atlas.caves;
        start.left=std::array{1,4,9}[previous];
        start.random={first,second};start.probeFacing=Direction(facing);
        start.enter(game->hero,game->location,true);
        int tick=0,pending=0;
        while(game->landing.atlas.caves.probeTicks){
            if(tick>512)return 2;
            if(reload&&!game->landing.atlas.caves.walking(game->hero)){
                game=lookout::loadGame(lookout::saveGame(*game));
                if(!game)return 3;
            }
            auto& m=game->landing.atlas.caves;
            if(tick==1)m.walk(game->hero,{m.side?336:304,y});
            if(tick==4&&repeat)m.walk(game->hero,{m.side?570:120,170-y});
            for(int j=0;j<ScriptClock::cycles(1);++j){
                m.advanceGuide(game->hero);
                m.stepMaze(game->hero,pending);
            }
            ++tick;
        }
        auto& m=game->landing.atlas.caves;
        std::printf("%d %d %d %u %u %d %d %d %d\n",m.left,m.right,m.target,
                    unsigned(m.random.first),unsigned(m.random.second),int(m.probeFacing),tick,
                    game->hero.pos.x,game->hero.pos.y);
    }
    return 0;
}
static bool barridoDeLaGuia(){
    using namespace lookout;
    using namespace lookout::debug;
    using namespace lookout::departure;
    auto g=create(destinations[MazeStart]);
    if(!g)return false;
    auto& h=g->hero;
    auto& c=g->landing.atlas.caves;
    c.left=6;c.right=16;c.side=1;c.equipped=true;c.rebuild();
    h.pos={336,117};h.facing=Right;
    c.resetWalk(h);
    c.walk(h,{321,117});
    int pending=906;
    for(int i=0;i<3;++i){
        for(int j=0;j<3;++j){
            bool moving=!h.path.empty();
            if(c.pan)c.advanceCamera(h);
            else c.stepMaze(h,pending);
            c.animateHead(Location::Maze,h,moving);
        }
        const isla::Point points[]={{328,117},{318,118},{316,120}};
        if(h.pos!=points[i]||h.facing!=Front||c.guideTime(17,h).stride!=int(i==2))return false;
    }
    // LS 202 conserva el desplazamiento del traje quieto. Si la cabeza
    // cambia de celda, se vuelve a dibujar también el cuerpo recortado.
    c.left=1;c.right=11;c.side=0;c.rebuild();
    h.pos={315,116};h.facing=Left;c.resetWalk(h);
    c.turn.action=c.headPose=15;c.headFacing=Left;
    auto& s=g->screen;
    auto band=[&](int pan,int age){
        c.pan=pan;c.headTick=3*age;
        c.draw(s,Location::Maze,h,g->actions,g->landing.text,0,false,g->landing.lights);
        std::vector<isla::Color> pixels;
        for(int y=h.pos.y-45;y<h.pos.y;++y)for(int x=(c.side?321:305);x<=(c.side?334:319);++x)
            pixels.push_back(s.pixels[y*320+x-s.camera]);
        return pixels;
    };
    if(band(1,3)!=band(0,3)||band(1,11)!=band(4,10)||band(1,11)==band(0,11))return false;
    c.left=2;c.right=11;c.side=1;c.rebuild();
    h.pos={326,53};h.facing=Right;c.resetWalk(h);
    c.turn.action=c.headPose=13;c.headFacing=Right;
    if(band(1,30)!=band(4,29)||band(1,30)==band(0,30))return false;
    return true;
}
static bool giroDeLaGuia(){
    using namespace lookout;
    using namespace lookout::debug;
    auto g=create(destinations[MazeStart]);
    if(!g||g->location!=Location::HellHall)return false;
    auto& h=g->hero;
    auto& c=g->landing.atlas.caves;
    h.pos={791,122};h.facing=Left;g->screen.camera=632;
    c.equipped=true;g->landing.lights.step(g->location,792);
    h.path={{790,122}};
    c.animateHead(g->location,h,false);
    h.path.clear();
    for(int t=0;t<=18;++t){
        if(t==9)c.spoke=true;
        c.animateHead(g->location,h,t==0);
        auto saved=saveGame(*g);
        auto at=saved.find(" @GUIDE ");
        if(at==std::string::npos||c.headPose!=14||c.headTick!=t-3)return false;
        if(c.guideTime(14,h).frame!=std::max(0,t/3-1))return false;
        auto restored=loadGame(saved);
        if(!restored)return false;
        auto& guide=restored->landing.atlas.caves;
        if(guide.spoke!=c.spoke)return false;
        if(guide.headPose!=14||guide.headTick!=c.headTick||guide.headFacing!=Left)return false;
        g->draw();restored->draw();
        if(!std::equal(g->screen.pixels.begin(),g->screen.pixels.begin()+320*144,
                       restored->screen.pixels.begin()))return false;
        if(!t){
            auto base=saved.substr(0,at);
            if(!loadGame(base+"\n"))return false;
            for(auto bad:{"-4","1000000001","x","0 @GUIDE 0","0:4","0:"})
                if(loadGame(base+" @GUIDE "+bad+"\n"))return false;
        }
    }
    return true;
}
static bool ciclosDeColor(){
    using namespace lookout;
    using namespace lookout::debug;
    using namespace lookout::departure;
    using L=Location;
    for(auto room:{L::Maze,L::HellHall,L::Shore}){
        auto g=create(destinations[room==L::Shore?LookoutStart:MazeStart]);
        if(room==L::Shore){
            g->location=room;g->hero.pos={22,134};g->screen.camera=0;
        }else if(room==L::Maze){
            auto& m=g->landing.atlas.caves;
            m.enter(g->hero,g->location,g->landing.atlas.tribe.guide);
            for(int i=0;i<2000&&(m.walking(g->hero)||m.searching()||m.hintDelay);++i){
                g->step();
                if(!g->landing.text.empty())g->skip();
            }
        }
        if(g->location!=room)return false;
        // Reiniciar en EN y detenerse en el último paso de la última fase.
        auto& lights=g->landing.lights;
        lights={};
        const int cycle=isla::ScriptClock::cycles(1);
        const int period=room==L::Shore?2:lights.period(room);
        for(int t=0;t<period*cycle;++t){
            std::array<isla::Color,256> entries;
            for(int i=0;i<256;++i)entries[i]=i;
            if(room==L::Shore){
                g->cablePalette.colorTime=t;
                auto p=g->cablePalette.apply(entries.data());
                if(p[163]!=164-t/cycle||p[164]!=163+t/cycle)return false;
            }else{
                lights.step(room,640);
                lights.apply(entries.data());
                auto check=[&](int start,int count){
                    for(int i=0;i<count;++i)
                        if(entries[start+i]!=unsigned(start+(1+t/cycle+count-i)%count))return false;
                    return true;
                };
                if(!check(192,room==L::Maze?16:7)||(room==L::HellHall&&!check(176,16)))return false;
            }
        }
        auto saved=saveGame(*g);
        auto tag=saved.find(" @CYCLE ");
        if(tag==std::string::npos||!loadGame(saved.substr(0,tag)+"\n"))return false;
        auto invalid=[&](const std::string& value){
            return !loadGame(saved.substr(0,tag)+" @CYCLE "+value+"\n");
        };
        if(!invalid("x")||!invalid("-1")||!invalid("1 @CYCLE 1"))return false;
        if(room==L::Shore){
            if(!invalid("6")||!invalid("0 1 0 2"))return false;
        }else if(!invalid("-1 0 0 0")||!invalid(std::to_string(period)+" 0 0 0")||
                 !invalid("0 -1 0 0")||!invalid("0 3 0 0")||!invalid("0 0 -1 0")||
                 !invalid("0 0 6 0")||!invalid("0 0 0 -2")||!invalid("0 0 0 3")||
                 (room==L::Maze&&!invalid("0 0 0 1")))return false;
        auto copy=loadGame(saved);
        if(!copy)return false;
        for(int t=0;t<=period*cycle;++t){
            auto& after=copy->landing.lights;
            if(room==L::Shore){
                if(g->cablePalette.colorTime!=copy->cablePalette.colorTime)return false;
                g->cablePalette.step();copy->cablePalette.step();
            }else{
                if(after.cursor!=lights.cursor||after.phase!=lights.phase||after.slow!=lights.slow||
                   after.fast!=lights.fast||after.previous!=lights.previous)return false;
                after.step(room,640);lights.step(room,640);
            }
        }
    }
    auto other=create(destinations[LookoutStart]);
    return !loadGame(saveGame(*other)+" @CYCLE 0\n");
}
static bool lucesDeCalle(){
    using namespace lookout;
    using namespace lookout::debug;
    for(auto destination:{StreetStart,WeddingStreet,WeddingDock,LookoutStart}){
        auto game=create(destinations[destination]);
        if(!game)return false;
        auto& street=game->town;
        auto old=saveGame(*game);
        if(old.empty()||old.find("@WINDOWS")!=std::string::npos)return false;
        auto legacy=loadGame(old);
        if(!legacy||legacy->town.lightsWait!=300||legacy->town.lights!=street.lights)return false;
        for(int delay:{1,42,450}){
            street.lights.fill(false);
            street.lights[6]=street.lights[7]=true;
            street.lightsWait=delay;
            auto saved=saveGame(*game);
            auto copy=loadGame(saved);
            if(!copy||copy->town.lights!=street.lights||copy->town.lightsWait!=delay)return false;
            if(delay==1){
                std::string mark="@WINDOWS 192 1";
                auto pos=saved.find(mark);
                if(pos==std::string::npos)return false;
                for(auto bad:{"-1 1","1024 1","192 0","192 -1","192 451","192 x","192 1 @WINDOWS 0 1"}){
                    auto changed=saved;
                    changed.replace(pos,mark.size(),std::string("@WINDOWS ")+bad);
                    if(loadGame(changed))return false;
                }
                auto exact=saved;
                exact.replace(pos,mark.size(),"@WINDOWS 1023 450");
                if(!loadGame(exact))return false;
            }
            if(destination==WeddingStreet){
                game->draw();copy->draw();
                if(game->screen.pixels!=copy->screen.pixels)return false;
                legacy->draw();
                if(game->screen.pixels==legacy->screen.pixels)return false;
            }
            // El reloj solo se consume en la primera calle baja.
            if(destination!=StreetStart)for(int i=0;i<20;++i)copy->town.tick(game->location);
            if(copy->town.lights!=street.lights||copy->town.lightsWait!=delay)return false;
            for(int i=1;i<=delay;++i){
                copy->town.tick(Location::Street);
                if((copy->town.lights!=street.lights)!=(i==delay))return false;
            }
            for(int i=1;i<=delay;++i)street.tick(Location::Street);
            if(copy->town.lights!=street.lights||copy->town.lightsWait!=street.lightsWait)return false;
        }
    }
    return true;
}
static bool altarGobernadora(bool trace){
    using namespace lookout::debug;
    using namespace lookout::departure;
    constexpr int starts[]={0,39,81,120,159,195,231,234};
    {
        auto game=create(destinations[WeddingDock]);
        if(!game)return false;
        auto& wedding=game->landing.atlas.wedding;
        auto& text=game->landing.text;
        auto& screen=game->screen;
        auto& hero=game->hero;
        game->draw();
        game->click({3,92});
        for(int i=1;i<=55;++i){
            game->step();
            if(i<55&&!text.empty())return false;
            if(i==40&&hero.pos.x!=-25)return false;
        }
        if(hero.pos!=isla::Point{16,121}||hero.facing!=isla::Right)return false;
        if(wedding.pending!=863||text.empty()||text.current().duration!=69||
           text.current().text!=lines.at("left000D").front())return false;
        screen.palette=lookout::pier::scene.colors;
        screen.pixels.fill(0);
        wedding.drawSpeech(screen,hero,game->location,text);
        auto layer=std::make_unique<isla::Screen>(screen);
        layer->pixels.fill(0);
        layer->fixedSpeech(text.current().text,130,50,15);
        if(screen.pixels!=layer->pixels||std::count_if(screen.pixels.begin(),screen.pixels.end(),
            [](auto pixel){return pixel!=0;})!=1031)return false;
        game->location=lookout::Location::ReturnHigh;
        for(int id:{441,442,443,445,446}){
            text.clear();
            hero.path.clear();
            hero.pos={544,101};
            wedding.pending=id;
            wedding.step(hero,game->location,text);
            auto key=id==441?"alley0030":id==443||id==446?"wrong0064":"away002C";
            if(wedding.pending!=447||text.empty()||text.current().text!=lines.at(key).front())return false;
        }
    }
    for(std::string route:{"3","12","22","111","211"}){
        auto game=create(destinations[WeddingVows]);
        if(!game)return false;
        auto& wedding=game->landing.atlas.wedding;
        auto& text=game->landing.text;
        auto& screen=game->screen;
        auto sample=[&](int n,int duration){
            // Aislar el rótulo, incluso el negro que coincide con el fondo.
            game->draw();
            auto layer=std::make_unique<isla::Screen>(screen);
            layer->pixels.fill(0);
            wedding.drawSpeech(*layer,game->hero,game->location,text);
            std::printf("%d %d",n,duration);
            for(int i=0;i<320*144;++i)if(auto pixel=layer->pixels[i]){
                if(screen.pixels[i]!=pixel)return false;
                int ink=0;
                while(ink<16&&screen.inkColor(ink)!=pixel)++ink;
                if(ink==16)return false;
                std::printf(" %d",16*i+ink);
            }
            std::puts("");
            return true;
        };
        if(route=="3"){
            int id=-13;
            for(int duration:{93,36,99,87}){
                if(text.empty()||text.current().pose!=1||text.current().duration!=duration)return false;
                if(trace&&!sample(id,duration))return false;
                text.advance();
                ++id;
            }
            if(!text.empty())return false;
        }
        game->skip();game->key('1');
        if(route=="3"){
            text.advance();
            if(text.empty()||text.current().pose!=1||text.current().duration!=66)return false;
            if(trace&&!sample(-9,66))return false;
        }
        for(int i=0;i<620&&wedding.phase!=Wedding::Challenge;++i)game->step();
        if(wedding.phase!=Wedding::Challenge)return false;
        game->skip();game->key('1');
        if(route=="3"){
            // Dejar que termine la presentación de Elaine, sin pulsar Escape.
            constexpr int durations[]={51,51,51,48,66,135,69,132};
            int pages=0;
            for(int i=0;i<1600&&wedding.mutter.empty();++i){
                game->step();
                if(wedding.phase!=Wedding::Governor||text.empty())continue;
                auto& page=text.current();
                if(page.duration!=page.initial)continue;
                if(pages>=8||page.duration!=durations[pages])return false;
                if(trace&&!sample(pages-8,page.duration))return false;
                ++pages;
            }
            if(pages!=8)return false;
        }else game->skip();
        if(wedding.phase!=Wedding::Governor||!text.empty()||wedding.mutter.empty())return false;
        if(route=="3"){
            game->landing.selectedItem=783;
            game->click({315,166});game->key('4');
            int page=0;
            for(int t=0;t<=234;++t){
                if(t)game->step();
                if(page<7&&t==starts[page+1])++page;
                if(!text.empty()||wedding.mutter.empty()||wedding.options().size()!=3)return false;
                auto& line=wedding.mutter.current().text;
                if(page==6){if(!line.empty())return false;}
                else if(line!=lines.at("altar0573").at(page==7?0:page))return false;
                if(trace&&t==starts[page]&&!sample(t,wedding.mutter.current().duration))return false;
            }
        }
        for(size_t i=0;i<route.size();++i){
            char key=route[i];
            auto choices=wedding.choices(screen);
            if(choices.size()!=3u-wedding.askedEscape-wedding.askedMarriage)return false;
            for(auto& c:choices)if(c.y!=145+8*c.index||c.rowHeight!=8)return false;
            auto& target=choices.at(key-'1');
            if(route=="3")game->click({8,target.y+4});else game->key(key);
            if(!wedding.mutter.empty()||text.empty()||text.current().text!=target.rows.front())return false;
            if((wedding.phase==Wedding::Dress)!=(i+1==route.size()))return false;
            if(wedding.phase==Wedding::Dress)break;
            game->skip();game->step();
            if(!text.empty()||!wedding.mutter.empty()||wedding.phase!=Wedding::Governor)return false;
        }
        if(wedding.phase!=Wedding::Dress)return false;
        for(int i=0;i<2400&&!wedding.finale.active();++i)game->step();
        if(!wedding.finale.active())return false;
    }
    return true;
}
static int primerPlano(){
    using namespace lookout;
    auto game=std::make_unique<Coast>();
    auto& h=game->house;
    h.phase=hook::House::Phase::Scream;
    for(int t=0;t<200;++t){
        h.step(game->hero,game->screen,false);
        if(h.phase==hook::House::Phase::Bird)return 0;
        std::printf("%d %d %d\n",t,h.reactionFrame(),int(h.cageSound));
    }
    return 1;
}
static bool incorporacion(lookout::Coast& game,bool trace){
    using Landing=lookout::departure::Landing;
    auto& landing=game.landing;
    if(landing.stage!=Landing::Buried)return false;
    auto cells=[&]{
        auto actor=landing.sandActor(game.hero.pos);
        auto layer=actor.sampleLayers(actor.costume);
        if(trace)std::printf("%d %d %d %d\n",landing.tick,actor.pose,layer[0],layer[1]);
        return layer;
    };
    if(trace)for(int tick=0;tick<60;++tick){cells();game.step();}
    game.click({160,100});
    // LS 201 y CO 72, capas 0 y 1 medidas en research/ritmo_playa.py.
    constexpr int body[]={0,1,1,0,0,0,1,1,1,2,2,2,3,3,4,4,4,5,5,5};
    constexpr int feet[]={6,7,7,8,9,6,7,8,10,8,10,10,8,-1,-1,-1,-1,-1,-1,-1};
    for(int tick=0;tick<60;++tick){
        if(landing.stage!=Landing::Rise||landing.tick!=tick||!landing.busy()||!lookout::saveGame(game).empty())return false;
        auto layers=cells();
        if(layers[0]!=body[tick/3]||layers[1]!=feet[tick/3])return false;
        game.step();
    }
    return landing.stage==Landing::Free&&!landing.busy();
}
#include "literas.hpp"
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--charca"){
        auto atlas=std::make_unique<lookout::departure::Atlas>();
        lookout::departure::CrackPuzzle ropes;
        for(int phase=0;phase<3;++phase)for(bool read:{false,true}){
            atlas->water.flowing=phase!=0;
            atlas->notes=read?4:0;
            ropes.held=phase==2;
            for(int y=0;y<144;++y){
                for(int x=0;x<320;++x){
                    auto obj=atlas->hit(lookout::Location::Pond,{x,y},ropes);
                    std::printf("%d ",obj?obj->id:0);
                }
                std::putchar('\n');
            }
        }
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--literas")return !(literas(false)&&literas(true));
    if(argc==1&&!literas(false)){std::fputs("LS 201: pies y botella de las literas\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--ritmo-playa"){
        using namespace lookout::debug;
        auto game=create(destinations[PartThree]);
        if(!game)return 1;
        for(int i=0;i<4;++i)game->skip();
        return !incorporacion(*game,true);
    }
    if(argc==1&&!barridoDeLaGuia()){std::fputs("LS 202, giro y recorte durante el barrido\n",stderr);return 1;}
    if(argc==1&&!giroDeLaGuia()){std::fputs("SC 109, giro al detenerse y al cargar\n",stderr);return 1;}
    if(argc==1&&!ciclosDeColor()){std::fputs("CC, guardar y reanudar las rotaciones VGA\n",stderr);return 1;}
    if(argc==1&&!lucesDeCalle()){std::fputs("LS 209, guardar luces de la calle baja\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--balbuceo")return !altarGobernadora(true);
    if(argc==1&&!altarGobernadora(false)){std::fputs("LS 200: preguntas y balbuceo del altar\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--primer-plano")return primerPlano();
    if(argc==2&&std::string_view(argv[1])=="--desvio-cuevas")return desvioCuevas(false);
    if(argc==2&&std::string_view(argv[1])=="--desvio-guardado")return desvioCuevas(true);
    if(argc==1&&!salidaAnticipada()){std::fputs("LS 205: salida durante la búsqueda\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--interrumpir-cuevas")return interrumpirCuevas();
    if(argc==2&&std::string_view(argv[1])=="--verbos-cuevas")return verbosCuevas(true);
    if(argc==1&&verbosCuevas(false)){std::fputs("Verbos de las cuevas\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--serie-entradas")return serieEntradas(false);
    if(argc==2&&std::string_view(argv[1])=="--serie-guardados")return serieEntradas(true);
    if(argc==2&&std::string_view(argv[1])=="--entrada-cuevas")return entradaCuevas();
    if(argc==2&&std::string_view(argv[1])=="--intercalado-cuevas")return intercaladoCuevas();
    if(argc==2&&std::string_view(argv[1])=="--relevo-cuevas")return marchaCuevas(true,true,true);
    if(argc==2&&std::string_view(argv[1])=="--vuelta-cuevas")return marchaCuevas(true,true);
    if(argc==2&&std::string_view(argv[1])=="--cruce-guybrush")return marchaCuevas(true);
    if(argc==2&&std::string_view(argv[1])=="--marcha-cuevas")return marchaCuevas();
    if(argc==2&&std::string_view(argv[1])=="--marcha-navegante")return marchaNavegante(true);
    if(argc==1&&marchaNavegante(false)){std::fputs("SC 109: capas de marcha\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--ritmo-navegante")return ritmoNavegante(true);
    if(argc==1&&ritmoNavegante(false)){std::fputs("SC 109: cadencia del navegante\n",stderr);return 1;}
    if(argc==2&&std::string_view(argv[1])=="--perfiles-cuevas")return perfilesCuevas(true);
    if(argc==1&&perfilesCuevas(false))return 1;
    if(argc==2&&std::string_view(argv[1])=="--reorientar-cuevas")return reorientarCuevas();
    if(argc==2&&std::string_view(argv[1])=="--rumbo-cuevas")return rumboCuevas();
    if(argc==2&&std::string_view(argv[1])=="--sonda-cuevas")return sondaCuevas();
    bool exits=argc==2&&std::string_view(argv[1])=="--alcance-cuevas";
    bool routes=argc==2&&std::string_view(argv[1])=="--rutas-cuevas";
    if(!alcanceCuevas(exits,routes))return 1;
    if(exits||routes)return 0;
    bool trace=argc==2&&std::string_view(argv[1])=="--sorteos-cuevas";
    if(!sorteosCuevas(trace))return 1;
    if(trace)return 0;
    {
        auto g=std::make_unique<lookout::Coast>();
        lookout::debug::Navigator nav;
        nav.inspect(*g);
        g->stew.added.set(0);
        if(nav.inspector->pages[2].fields[0].value!=U"No")return 245;
        nav.inspect(*g);
        nav.inspect(*g);
        if(nav.inspector->pages[2].fields[0].value!=U"Sí"||
           nav.inspector->pages[2].fields[8].value!=U"1 / 8")return 246;
    }
    if(!coloresActores())return 765;
    if(!prologoModo4())return 764;
    if(!coloresSala())return 763;
    if(!capasDeTraje()){std::fputs("Capas de traje desplazadas\n",stderr);return 1;}
    if(!indicaciones()){std::fputs("LS 207: dirección del navegante\n",stderr);return 1;}
    using namespace lookout::debug;
    {
        using namespace lookout;
        for(bool fromBar:{false,true})for(bool open:{false,true}){
            auto run=create(destinations[DockStart]);
            if(!run||!run->canPreviewDock()||grants(*run).size()!=7)return 762;
            run->doorOpen=open;
            const auto before=saveGame(*run);
            int camera=run->screen.camera;
            if(before.empty())return 763;
            run->previewDock(fromBar);
            auto& walker=run->dockPasser;
            int counts[6]={};
            for(int i=0;i<200&&walker.active();++i){
                ++counts[walker.phase];
                const bool changing=walker.phase!=DockPasser::Walking;
                if(run->screen.camera!=688||run->doorOpen!=(open||changing)
                    ||!saveGame(*run).empty()||!grants(*run)[6].owned)return 764;
                grant(*run,6);
                run->click({70,110});
                run->draw();
                run->step();
            }
            if(walker.active()||counts[DockPasser::Walking]<70||run->screen.camera!=camera||
                run->doorOpen!=open||saveGame(*run)!=before)return 765;
            if(counts[DockPasser::Opening]!=(!open&&fromBar?3:0)
                ||counts[DockPasser::Emerging]!=(!open&&fromBar?6:0)
                ||counts[DockPasser::Entering]!=(!open&&!fromBar?6:0)
                ||counts[DockPasser::Closing]!=(!open&&!fromBar?3:0))return 766;
        }
    }
    {
        using namespace lookout;
        auto scene=create(destinations[MouthStart]);
        if(!scene||grants(*scene).size()!=7||!grants(*scene)[6].preview)return 757;
        auto& gate=scene->landing.atlas.gate;
        const auto saved=saveGame(*scene);
        if(saved.empty()||gate.mouthTile()!=156)return 758;
        grant(*scene,6);
        for(int tile:{155,154,153,152,151,150,151,152,153,154,155,156}){
            for(int step=0;step<3;++step){
                grant(*scene,6);
                if(!gate.busy()||!gate.opened||gate.mouthTile()!=tile||!saveGame(*scene).empty())return 759;
                scene->draw();
                scene->step();
            }
        }
        if(gate.busy()||gate.mouthTile()!=156||!gate.opened||!loadGame(saveGame(*scene)))return 760;
        auto closed=create(destinations[EarStart]);
        if(!closed||grants(*closed).size()>6)return 761;
    }
    {
        using namespace lookout;
        using Visit=duel::carla::Visit;
        auto scene=create(destinations[debug::Carla]);
        if(!scene||grants(*scene).size()!=7)return 756;
        auto& visit=scene->carla;
        auto& screen=scene->screen;
        auto& record=scene->training.record;
        auto& memory=scene->barTalk.memory;
        auto click=[&]{visit.click({12,12},screen,record,memory);};
        auto step=[&]{visit.step(record,memory,scene->effects);};
        auto matches=[&](bool eyesOpen,bool text){
            auto original=screen.palette;
            screen.camera=144;
            visit.draw(screen,{},record);
            if(screen.camera!=144||screen.palette!=original)return false;
            const auto& base=duel::carla::portrait;
            const auto& patch=duel::carla::eyes;
            auto expected=std::make_unique<Screen>(screen);
            expected->palette=duel::carla::closeColors;
            for(int y=0;y<144;++y)for(int x=0;x<320;++x){
                int index=base.pixels[y*320+x];
                if(eyesOpen&&x>=184&&x<272&&y>=40&&y<120)
                    index=patch.pixels[(y-40)*88+x-184];
                if(visit.portraitMode4){
                    switch(index){
                        case 8:index=4;break;
                        case 6:index=5;break;
                        case 2:index=3;break;
                        case 10:index=15;break;
                    }
                }
                expected->pixels[y*320+x]=duel::carla::closeColors[index];
            }
            if(text)expected->fixedSpeech(visit.pages.current().text,240,8,10);
            return expected->pixels==screen.pixels;
        };
        visit.met=false;
        int greeting=0;
        for(bool proof:{false,false,true}){
            visit.attempts=0;
            visit.begin(true,true,proof,true);
            const int duration=visit.pages.current().duration;
            if(TextSpeed::level()==6&&duration!=std::array{105,90,63}[greeting])return 757;
            for(int i=0;i<18;++i){
                click();
                if(!matches(false,false)||visit.pages.current().duration!=duration)return 757;
                step();
            }
            if(!matches(false,true))return 758;
            click();
            if(!matches(true,true))return 759;
            if(TextSpeed::level()==6&&visit.pages.current().duration!=std::array{69,63,63}[greeting])return 759;
            ++greeting;
            click();
            for(int i=0;i<6;++i){
                if(!matches(true,false)||!visit.options().empty())return 760;
                click();step();
            }
            if(proof)for(int i=0;i<3;++i){
                visit.draw(screen,{},record);
                if(screen.camera!=0||!visit.options().empty())return 761;
                click();step();
            }
            if(visit.phase!=(proof?Visit::Phase::After:Visit::Phase::Decide))return 761;
            if(!visit.portraitMode4)grant(*scene,6);
            if(!visit.portraitMode4)return 762;
        }
        // SC 58, 0742. No confundir la advertencia con la despedida de SC 121.
        Visit novice;
        novice.begin(true,false,false);
        novice.pages.clear();novice.phase=Visit::Phase::Decide;
        novice.choose(1,record);
        for(auto key:{"name","truth","score","uh","really","agree","defend","well","see","ethics"}){
            for(const auto& text:duel::road::lines.at(key)){
                if(novice.pages.empty()||novice.pages.current().text!=text)return 764;
                novice.pages.advance();
            }
        }
        if(!novice.pages.empty()||!novice.warned)return 764;
        // SC 113 no vuelve a colocar a los duelistas para entregar la camiseta.
        for(int shift:{0,32,64}){
            visit.begin(true,true,false,true);
            visit.pages.clear();
            visit.phase=Visit::Phase::Duel;
            visit.battle.shift=shift;
            visit.battle.fight.player=5;
            visit.advance(record,memory);
            if(visit.phase!=Visit::Phase::Reward||visit.pages.empty())return 763;
            if(visit.duellist(Voice::Player)!=Point{134+shift,123})return 763;
            visit.draw(screen,{},record);
            auto before=screen.pixels;
            auto& line=visit.pages.current();
            int center=std::min(184+shift,240);
            screen.fixedSpeech(line.text,center,43,10);
            if(screen.pixels!=before||line.characters()!=Screen::speechCharacters(
                    prologue::smallFont,line.text,Screen::fixedSpeechWidth(center)))return 763;
        }
    }
    {
        using namespace lookout;
        auto scene=create(destinations[debug::Tavern]);
        if(!scene||grants(*scene).size()!=7)return 749;
        auto& session=scene->barTalk;
        auto& screen=scene->screen;
        grant(*scene,6);
        if(!session.vendorMode4)return 750;
        session.begin(tavern::Guest::Vendor,scene->town);
        session.drawPortrait(screen);
        const auto& room=tavern::vendor::scene;
        if(screen.palette!=room.colors||session.vendorFrame())return 751;
        for(int i=0;i<320*144;++i){
            int index=room.background.pixels[i];
            switch(index){
                case 1:case 7:index=3;break;
                case 6:index=5;break;
                case 8:index=2;break;
                case 9:index=4;break;
            }
            if(screen.pixels[i]!=room.colors[index])return 752;
        }
        grant(*scene,6);
        for(int t=0;t<24;++t){
            if(session.vendorFrame()!=(t/6%2?854:857))return 753;
            session.drawPortrait(screen);
            for(int y=120;y<144;++y)for(int x=200;x<248;++x)
                if(screen.pixels[y*320+x]!=room.colors[0])return 754;
            session.step();
        }
        session.close();
        if(session.vendorFrame()||session.vendorLoopStart>=0)return 755;
    }
    {
        using namespace lookout;
        auto scene=create(destinations[debug::Map]);
        if(!scene||grants(*scene).size()!=7)return 739;
        scene->spadeSelected=scene->usingSpade=true;
        scene->food.usingItem=scene->food.selected=Kitchen::Fish;
        scene->pendingAction=scene->actions.selected=Verb::Use;
        grant(*scene,6);
        if(scene->previousRoom!=Location::Island||scene->entryObject||scene->pending||
           scene->pendingAction!=Verb::Walk||scene->actions.selected!=Verb::Walk||
           scene->spadeSelected||scene->usingSpade||scene->food.usingItem!=-1||scene->food.selected!=-1)return 748;
        if(scene->location!=Location::GymInside||scene->training.doorOpen||!scene->toll.paid)return 740;
        auto door=[&](bool secondary=false){
            scene->draw();
            scene->click({40,86},secondary);
            for(int i=0;i<120&&(scene->pending||!scene->hero.path.empty());++i)scene->step();
        };
        door();
        if(scene->location!=Location::GymInside||scene->suggestedVerb(713)!=Verb::Open)return 741;
        door(true);
        if(!scene->training.doorOpen||scene->suggestedVerb(713)||!scene->effects.playing(sounds::effect0002))return 742;
        auto record=saveGame(*scene);
        scene=loadGame(record);
        if(!scene||!scene->training.doorOpen||saveGame(*scene)!=record)return 743;
        scene->key('c');door();
        if(scene->training.doorOpen||!scene->effects.playing(sounds::effect0003))return 744;
        scene->key('o');door();door();
        if(scene->location!=Location::Gym||scene->hero.pos!=gym::approach592||!scene->training.doorOpen)return 745;
        if(scene->suggestedVerb(592)!=Verb::Close||!loadGame(saveGame(*scene)))return 746;
        for(bool secondary:{true,false}){
            if(!secondary)scene->key('c');
            scene->click({135,73},secondary);
            for(int i=0;i<120&&(scene->pending||!scene->hero.path.empty());++i)scene->step();
            if(scene->talk.pages.empty()||scene->talk.pages.current().text!=U"Eso no parece funcionar."||
               !scene->training.doorOpen||scene->training.active())return 746;
            scene->skip();
        }
        scene->click({95,139});
        for(int i=0;i<300&&scene->location==Location::Gym;++i)scene->step();
        if(scene->location!=Location::Island||scene->training.doorOpen)return 747;
    }
    // Sala 48. La puerta y el fondo VGA no usan los índices de LS 200.
    {
        using namespace isla;
        auto scene=create(destinations[LookoutStart]);
        if(!scene)return 701;
        auto& g=*scene;
        g.location=lookout::Location::Shore;
        g.hero.pos={22,134};g.hero.path.clear();g.screen.camera=0;
        g.draw();
        auto original=lookout::shore::palette;
        if(g.screen.palette[163]!=original[164]||g.screen.palette[164]!=original[163]||
           grants(g).size()!=7||grants(g)[6].owned)return 702;
        grant(g,6);
        if(!grants(g)[6].owned||g.cablePalette.highlight()!=12)return 703;
        constexpr Byte sample[]={13,10,12,14};
        for(int t=0;t<24;++t){
            g.draw();g.draw();
            g.screen.tile({4,1,sample},{g.screen.camera,0},0);
            auto& pixels=g.screen.pixels;
            if(pixels[0]!=original[t%12<6?14:12]||pixels[1]!=original[t%12<6?12:14]||
               pixels[2]!=original[12]||pixels[3]!=original[14]||
               g.screen.palette[163]!=original[t%6<3?164:163])return 704;
            g.step();
        }
        grant(g,6);g.draw();
        if(g.cablePalette.highlight()!=13||g.screen.palette[13]!=original[13]||
           g.screen.palette[163]!=original[164])return 705;
        grant(g,6);
        g.click({6,130});
        for(int i=0;i<180&&g.location==lookout::Location::Shore;++i)g.step();
        g.draw();
        if(g.location!=lookout::Location::Island||g.cablePalette.active()||
           g.screen.palette!=lookout::island::palette)return 706;
    }
    // La variante del claro usa dos entradas de la paleta VGA.
    {
        auto scene=create(destinations[LookoutStart]);
        if(!scene)return 720;
        scene->location=lookout::Location(215);
        scene->hero.pos={160,106};
        scene->draw();
        if(scene->screen.palette[196]!=lookout::woods::palette[176]||
            scene->screen.palette[197]!=lookout::woods::palette[177])return 724;
    }
    // Sala 59. F8 activa LS 202 sin consumir el azar de las banderas de LS 205.
    {
        auto scene=create(destinations[Stan]);
        if(!scene||scene->location!=lookout::Location::Shipyard||!scene->yard.busy())return 634;
        auto& yard=scene->yard;
        auto& lights=yard.lights;
        auto flags=yard.flagDraw;
        auto herman=scene->landing.atlas.home.withHerman;
        if(grants(*scene).size()<=6||grants(*scene)[6].owned||lights.active()||lights.remaining)return 635;
        grant(*scene,6);
        if(!grants(*scene)[6].owned||!lights.active())return 636;
        unsigned images=0,delays=0;
        for(int i=0;i<64;++i){
            bool open=i%2==0;
            int image=lights.image,delay=lights.remaining,first=open?687:684;
            if(image<first||image>first+2||(delay!=6&&delay!=9&&delay!=12))return 637;
            images|=1u<<(image-684);
            delays|=1u<<(delay/3-2);
            // Cambiar la puerta durante la espera solo afecta al próximo sorteo.
            for(int t=1;t<delay;++t){
                lights.step(!open);
                if(lights.image!=image||lights.remaining!=delay-t)return 638;
            }
            lights.step(!open);
        }
        if(images!=63||delays!=7||yard.flagDraw!=flags)return 639;
        grant(*scene,6);
        lights.step(true);
        if(grants(*scene)[6].owned||lights.active()||lights.remaining)return 640;
        grant(*scene,6);
        if(!lights.active()||yard.flagDraw!=flags||scene->landing.atlas.home.withHerman!=herman)return 641;
        yard.leave(scene->hero);
        for(int t=0;t<500&&scene->location==lookout::Location::Shipyard;++t){
            yard.pages.clear();
            scene->step();
        }
        if(scene->location!=lookout::Location::Island||lights.active()||lights.remaining)return 642;
    }
    {
        struct Command {
            int start,row,item,target;
            char verb;
            isla::Point world;
            const char32_t *hover,*prefix;
        };
        constexpr Command commands[]={
            {FeatherStart,1,780,764,'u',{135,55},U"Mirar pluma fantasma",U"Usar pluma fantasma con"},
            {EarStart,3,277,744,'u',{366,58},U"Mirar llave de Cabeza de Mono",U"Usar llave de Cabeza de Mono en"},
            {HermanStart,1,321,7,'g',{521,115},U"Mirar recoge-plátanos",U"Dar recoge-plátanos a"},
        };
        for(auto test:commands){
            auto island=create(destinations[test.start]);
            if(!island)return 416;
            island->draw();
            auto& cursor=island->actions.cursor;
            cursor={165,156+test.row*9};
            island->key('l');
            if(island->islandActions().title(nullptr)!=test.hover)return 417;
            island->key(test.verb);
            island->click(cursor);
            cursor={0,0};
            if(island->landing.selectedItem!=test.item||island->islandActions().title(nullptr)!=test.prefix)return 418;
            auto& atlas=island->landing.atlas;
            cursor={test.world.x-island->screen.camera,test.world.y};
            auto room=island->location;
            auto target=test.start==FeatherStart?atlas.cargo.hit(room,test.world):
                        test.start==EarStart?atlas.gate.hit(room,test.world,atlas.tribe):atlas.tribe.hit(room,test.world);
            if(!target||target->id!=test.target||target->name.empty())return 419;
            if(island->islandActions().title(target)!=std::u32string(test.prefix)+U" "+target->name)return 420;
            island->key('l');
            if(island->landing.selectedItem||island->islandActions().title(target)!=U"Mirar "+target->name)return 421;
        }
    }
    {
        // Huellas de los planos VGA, en orden de filas y con un byte 0/1 por píxel.
        struct Sample {int room;unsigned masks[2];};
        constexpr Sample cases[]={
            {7,{139828372u,2066034117u}},
            {8,{1465406515u,4019640223u}},
            {30,{2858278252u,265520167u}},
            {59,{545181707u,2789175755u}},
            {69,{411714186u,640844277u}},
            {70,{3826925483u,2521822000u}},
        };
        std::array<isla::Byte,320> row;
        row.fill(1);
        for(auto test:cases){
            auto room=lookout::findRoom(test.room);
            if(!room||!room->mask.nextPlane)return 4;
            auto canvas=std::make_unique<isla::Screen>(room->colors,room->mask,lookout::font);
            for(int depth=0;depth<=2;++depth){
                unsigned hash=2166136261u;
                for(int y=0;y<room->mask.height;++y){
                    for(int x=0;x<room->mask.width;x+=320){
                        int width=std::min(320,room->mask.width-x);
                        canvas->camera=x;
                        auto dest=canvas->pixels.begin()+320*y;
                        std::fill_n(dest,width,0);
                        canvas->draw({320,1,row.data()},{0,0,width,1,0,0},{x,y},false,255,0,depth);
                        for(int i=0;i<width;++i){
                            if(!depth&&dest[i]!=room->colors[1])return 5;
                            hash=(hash^unsigned(dest[i]==0))*16777619u;
                        }
                    }
                }
                if(depth&&hash!=test.masks[depth-1]){
                    std::printf("Mask mismatch room %d depth %d\n",test.room,depth);
                    return 6;
                }
            }
        }
    }
    {
        // Referencias de research/planos_laberinto.py, orden de filas, FNV-1a sobre bits 0/1.
        using namespace lookout::departure;
        struct Pair {int left,right;unsigned hash;};
        constexpr Pair cases[]={
            {1,11,2001004548u},
            {1,12,276696964u},
            {2,11,758396485u},
            {2,12,1694243645u},
            {3,11,4290528169u},
            {3,12,3356885641u},
            {4,13,896548406u},
            {4,14,2829573886u},
            {4,15,344442312u},
            {4,16,3110711060u},
            {5,13,3901139514u},
            {5,14,1441577002u},
            {5,15,1830419384u},
            {5,16,1753407332u},
            {6,13,2069866603u},
            {6,14,2590056475u},
            {6,15,800373317u},
            {6,16,1967491229u},
            {7,13,2272811919u},
            {7,14,3422103731u},
            {7,15,695297741u},
            {7,16,773334301u},
            {8,13,1839289993u},
            {8,14,2476273529u},
            {8,15,971919283u},
            {8,16,197297947u},
            {9,17,4146482971u},
            {9,18,3762590167u},
            {10,17,770965350u},
            {10,18,2111898986u},
        };
        auto& room=maze::scene;
        auto canvas=std::make_unique<isla::Screen>(room.colors,room.mask,lookout::font);
        std::array<isla::Byte,320> row;
        row.fill(1);
        for(auto test:cases){
            Catacombs cave;
            cave.left=test.left;cave.right=test.right;cave.rebuild();
            canvas->camera=0;
            canvas->background(room.background,0);
            if(canvas->plane(1)!=room.mask.pixels)return 7;
            cave.drawPieces(*canvas);
            unsigned hash=2166136261u;
            for(int y=0;y<room.mask.height;++y){
                for(int offset:{0,160,320}){
                    canvas->camera=offset;
                    auto dest=canvas->pixels.begin()+320*y;
                    std::fill_n(dest,320,0);
                    canvas->draw({320,1,row.data()},{0,0,320,1,0,0},{offset,y},false,255,0,1);
                    for(int i=0;i<320;++i){
                        bool hidden=dest[i]==0;
                        if(hidden!=bool(canvas->plane(1)[y*room.mask.width+offset+i]))return 8;
                        if(offset!=160)hash=(hash^unsigned(hidden))*16777619u;
                    }
                }
            }
            if(hash!=test.hash||canvas->plane(0)){
                std::printf("Maze mask mismatch %d-%d\n",test.left,test.right);
                return 9;
            }
        }
    }
    {
        using namespace lookout::departure;
        struct State {const isla::Room* room;isla::Bitmap tile;isla::Point at;unsigned hashes[2];};
        const State states[]={
            {&cabin::scene,cabin::img83,{144,112},{2301356842u,4227562587u}},
            {&cabin::scene,cabin::img84,{144,112},{1816405536u,3742611281u}},
            {&hold::scene,hold::img96,{272,112},{102298484u,2173994672u}},
            {&fort::scene,fort::img842,{136,120},{3651227877u}},
        };
        for(auto& state:states){
            const auto& room=*state.room;
            auto canvas=std::make_unique<isla::Screen>(room.colors,room.mask,lookout::font);
            canvas->background(room.background,0);
            canvas->tile(state.tile,state.at,0);
            for(int i=0;i<2&&state.hashes[i];++i){
                auto plane=canvas->plane(i+1);
                unsigned hash=2166136261u;
                for(int p=0;p<room.mask.width*room.mask.height;++p)
                    hash=(hash^unsigned(plane[p]!=0))*16777619u;
                if(hash!=state.hashes[i]){
                    std::printf("Object mask mismatch at %d,%d depth %d\n",state.at.x,state.at.y,i+1);
                    return 10;
                }
            }
        }
    }
    // Sala 15, LS 200. La lente se coloca veinte píxeles a la izquierda de Guybrush.
    for(int x:{79,80}){
        using Water=lookout::departure::RiverState;
        Water water;
        isla::Actor hero{lookout::guybrush,{x,120},isla::Right,{}};
        isla::Dialogue text;
        water.focus(hero);
        const int duration=x<80?6:45;
        for(int tick=0;tick<duration;++tick){
            if(water.phase!=Water::Focus||water.elapsed!=tick||!text.empty()||hero.pose!=10)return 625;
            water.step(hero,text);
        }
        if(water.busy()||hero.pose||!water.noticedSun)return 626;
        if(x<80){
            if(text.remainingPages()!=1||text.current().text!=lookout::departure::lines.at("focusShade").front())return 627;
        }else if(!text.empty())return 628;
    }
    // OC 191 y 192 son dos zonas de la misma presa. La lente se usa con el sol (194).
    for(int id:{191,192}){
        using Atlas=lookout::departure::Atlas;
        auto scene=create(destinations[RiverStart]);
        if(!scene||scene->location!=lookout::Location::River)return 520;
        auto old=saveGame(*scene);
        if(old.empty()||old.find(" POWDER ")!=old.npos||!lookout::loadGame(old))return 521;
        scene->landing.atlas.optic=Atlas::Lens;
        scene->landing.atlas.powder=scene->landing.atlas.cannonball=true;
        if(lookout::loadGame(saveGame(*scene)))return 522;
        scene->landing.atlas.visitor.fortReady=true;
        auto reload=[&](const char* suffix){
            auto saved=saveGame(*scene);
            if(saved.empty()||saved.find(suffix)==saved.npos)return false;
            scene=lookout::loadGame(saved);
            return scene&&saveGame(*scene)==saved&&scene->landing.atlas.visitor.fortReady
                &&scene->landing.atlas.optic==Atlas::Lens&&scene->landing.atlas.cannonball;
        };
        auto select=[&](int row,int item){
            for(int n=0;n<7&&scene->cabin.page!=6;++n)scene->click({85,193});
            if(scene->cabin.page!=6)return false;
            scene->draw();
            scene->key('u');
            scene->click({170,156+9*row});
            return scene->landing.selectedItem==item;
        };
        auto target=[&](isla::Point p,int expected){
            auto& state=scene->landing;
            auto hit=state.atlas.hit(scene->location,p,state.gap);
            if(!hit||hit->id!=expected)return false;
            scene->click({p.x-scene->screen.camera,p.y});
            return true;
        };
        if(!reload(" POWDER 1 1 0")||!scene->landing.atlas.powder)return 523;
        if(!select(2,0)||scene->landing.text.empty()||
           scene->landing.text.current().text!=lookout::replies::lines.at("other").front())return 524;
        scene->skip();
        scene->click({85,193});
        if(scene->landing.selectedItem||!select(1,845))return 525;
        if(!target(id==191?isla::Point{200,114}:isla::Point{252,100},id))return 526;
        for(int i=0;i<180&&!scene->landing.atlas.water.primed;++i)scene->step();
        if(!scene->landing.atlas.water.primed||scene->landing.atlas.powder||scene->landing.atlas.water.flowing)return 527;
        if(!reload(" POWDER 0 1 1")||!scene->landing.atlas.water.primed||scene->landing.atlas.powder)return 528;
        if(!select(0,843)||!target({273,18},194))return 529;
        using Water=lookout::departure::RiverState;
        auto& water=scene->landing.atlas.water;
        for(int t=0;t<120&&!water.busy();++t)scene->step();
        if(!water.onDam||!saveGame(*scene).empty())return 530;
        auto actual=std::make_unique<isla::Screen>(scene->screen);
        auto expected=std::make_unique<isla::Screen>(*actual);
        for(int tick=0;tick<45;++tick){
            if(water.phase!=Water::Focus||water.elapsed!=tick)return 629;
            actual->pixels.fill(0);expected->pixels.fill(0);
            water.drawFocus(*actual,scene->hero);
            scene->hero.render(*expected,0,255,false);
            if(tick>=6){
                isla::Actor spot{lookout::departure::sunFocus,{232,115},isla::Front,{},5*((tick-6)/3),6};
                spot.render(*expected,0,255,false);
            }
            if(actual->pixels!=expected->pixels)return 633;
            scene->draw();
            scene->step();
        }
        if(water.phase!=Water::Blast||water.elapsed!=0)return 630;
        for(int i=0;i<300&&scene->location==lookout::Location::River;++i){
            scene->draw();
            scene->step();
        }
        if(scene->location!=lookout::Location::Center||scene->hero.pos!=isla::Point{147,151})return 531;
        if(scene->landing.atlas.water.busy()||scene->landing.atlas.water.primed||!scene->landing.atlas.water.flowing)return 532;
        if(!reload(" POWDER 0 1 0")||!scene->landing.atlas.water.flowing||scene->landing.atlas.water.primed)return 533;
        scene->landing.atlas.water.primed=true;
        if(lookout::loadGame(saveGame(*scene)))return 534;
    }
    // OC 892 sigue en el inventario después de dejar la mansión, incluso antes de visitar el fuerte.
    for(bool aboard:{false,true}){
        using namespace lookout;
        auto scene=create(destinations[aboard?Hold:RiverStart]);
        if(!scene||!scene->estateState.raided||scene->landing.atlas.hasFortItems()||scene->forest.petal)return 549;
        scene=loadGame(saveGame(*scene));
        if(!scene||!scene->estateState.raided||scene->landing.atlas.hasFortItems())return 550;
        const int page=aboard?2:6;
        for(int i=0;i<7&&scene->cabin.page!=page;++i)scene->click({85,193});
        scene->step();scene->draw();
        if(scene->cabin.page!=page)return 551;
        auto& cursor=scene->actions.cursor;
        cursor={170,aboard?174:183};
        scene->key('l');
        if(aboard){
            if(scene->commandTitle()!=U"Mirar quita grapas")return 552;
        }else{
            auto panel=scene->islandActions();
            if(panel.inventoryId!=892||panel.title(nullptr)!=U"Mirar quita grapas")return 553;
        }
        for(bool use:{false,true}){
            scene->key(use?'u':'l');
            scene->click(cursor);
            auto& pages=aboard?scene->talk.pages:scene->landing.text;
            for(auto& line:estate::foyer::script.at(use?"toolUse":"toolLook")){
                if(pages.empty()||pages.current().text!=line||pages.current().voice!=isla::Voice::Player)return 554;
                pages.advance();
            }
            if(!pages.empty()||scene->landing.selectedItem)return 555;
        }
        if(aboard){
            scene->forest.petal=true;
            scene->key('l');
            if(scene->commandTitle()!=U"Mirar pétalo")return 556;
            for(int i=0;i<6&&scene->cabin.page!=5;++i)scene->click({85,193});
            cursor={170,156};
            scene->key('l');
            if(scene->cabin.page!=5||scene->commandTitle()!=U"Mirar quita grapas")return 557;
        }
    }
    {
        auto ship=create(destinations[Recipe]);
        if(!ship||!ship->supplies.paper||ship->stew.complete()||ship->stew.toolDiscarded)return 558;
        auto toolPage=[&](){
            for(int i=0;i<5&&ship->cabin.page!=2;++i)ship->click({85,193});
            ship->draw();
            return ship->cabin.page==2;
        };
        auto ingredients=ship->stew.added;
        ship->draw();
        ship->key('u');ship->click({196,94});
        if(ship->food.selected!=176||!toolPage()||ship->food.selected!=176)return 559;
        ship->click({170,174});
        for(int i=0;i<200&&!ship->stew.toolDiscarded;++i)ship->step();
        if(!ship->stew.toolDiscarded||ship->stew.added!=ingredients||!ship->talk.pages.empty())return 560;
        ship=lookout::loadGame(saveGame(*ship));
        if(!ship||!ship->stew.toolDiscarded||ship->stew.added!=ingredients||!toolPage())return 561;
        ship->actions.cursor={170,174};
        ship->key('l');
        if(ship->commandTitle()==U"Mirar quita grapas")return 562;
    }
    // Salas 50, 63 y 84. El plano sustituye los píxeles, no la cámara,
    // la paleta ni los planos de oclusión de la escena interrumpida.
    {
        using namespace lookout;
        auto scene=create(destinations[Recipe]);
        if(!scene)return 710;
        auto& g=*scene;
        g.draw();
        auto& s=g.screen;
        auto colors=s.palette;
        auto mask=s.mask.pixels;
        s.camera=37;
        s.composed={{1,2,3}};
        auto restored=[&]{
            return s.camera==37&&s.palette==colors&&s.mask.pixels==mask&&
                   s.composed.size()==1&&s.composed[0]==std::vector<isla::Byte>{1,2,3};
        };
        for(bool recipe:{false,true}){
            g.supplies.reading=recipe;g.vendor.viewing=!recipe;
            g.cargoList=true;g.cargoScroll=1;
            auto verb=g.actions.selected;
            g.draw();
            if(!restored())return 711;
            g.key('q');g.key('1');g.step();g.draw();
            if(!restored()||g.vendor.viewing==recipe||g.supplies.reading!=recipe||
               g.cargoScroll!=1||g.actions.selected!=verb)return 712;
            g.click({170,155});
            if(g.readingDocument()||g.cargoScroll!=1||g.actions.selected!=verb)return 713;
            g.supplies.reading=recipe;g.vendor.viewing=!recipe;
            g.skip();
            if(g.readingDocument())return 714;
        }
        using Phase=hook::House::Phase;
        auto& h=g.house;
        h.phase=Phase::Scream;h.seen=false;h.host.path.clear();
        h.step(g.hero,s,false);
        for(int t=0;t<141;++t){
            int frame=t<15?0:t<21?607:t<27?608:t<33?609:t<39?610:t<78?611:612;
            if(h.cageSound!=(t%3==0))return 719;
            if(h.phase!=Phase::CloseUp||h.reactionFrame()!=frame)return 715;
            h.closeUp(s);
            if(!restored())return 716;
            h.step(g.hero,s,false);
        }
        if(h.phase!=Phase::Bird||s.camera!=160)return 717;
        if(h.cageSound)return 720;
        for(int t=0;t<141;++t){
            h.phase=Phase::CloseUp;h.tick=t;h.skip();h.step(g.hero,s,false);
            if(h.phase!=Phase::Bird||s.camera!=160||h.cageSound)return 718;
        }
        h.phase=Phase::Scream;h.seen=false;h.say("scream");h.skip();h.step(g.hero,s,false);
        if(!h.seen||h.phase!=Phase::Bird||h.speaking()||h.cageSound)return 721;
        h.phase=Phase::Scream;h.say("shriek");h.skip();h.step(g.hero,s,false);
        if(!h.speaking()||h.phase!=Phase::Scream)return 722;
    }
    // A bordo, «Usar» solo pide un segundo objeto para estas cuatro piezas en la cocina.
    for(bool kitchen:{false,true}){
        using namespace lookout;
        auto ship=create(destinations[kitchen?Recipe:Hold]);
        if(!ship)return 653;
        auto use=[&](int page,int row){
            for(int i=0;i<6&&ship->cabin.page!=page;++i)ship->click({85,193});
            if(ship->cabin.page!=page)return false;
            ship->draw();
            ship->actions.cursor={170,156+9*row};
            ship->key('u');
            ship->click(ship->actions.cursor);
            return true;
        };
        auto says=[&](const auto& lines){
            auto& pages=ship->talk.pages;
            for(const auto& line:lines){
                if(pages.empty()||pages.current().text!=line)return false;
                pages.advance();
            }
            return pages.empty();
        };
        if(!kitchen){
            if(!use(3,4)||!says(store::lines.at(store::Cue::refreshing)))return 654;
            if(!use(2,1)||!says(duel::carla::lines.at("care")))return 655;
            if(!use(5,2)||!says(dig::lines.at(dig::Cue::tooSmall)))return 656;
            if(!use(1,4)||!ship->vendor.mapMoving()||!ship->talk.pages.empty())return 657;
            for(int t=0;t<66;++t)ship->step();
            if(!ship->vendor.viewing||ship->vendor.black)return 657;
            ship->click({123,123});
            for(int t=0;t<15;++t)ship->step();
            if(ship->readingDocument()||ship->vendor.holdingMap)return 657;
            continue;
        }
        auto select=[&](int page,int row,int id){
            return use(page,row)&&ship->food.selected==id&&ship->talk.pages.empty()&&
                   !ship->vendor.viewing&&ship->commandTitle().ends_with(id==683?U" en":U" con");
        };
        auto apply=[&](int x,int y){
            ship->click({x-ship->screen.camera,y});
            for(int i=0;i<200&&(ship->pending||!ship->hero.path.empty());++i)ship->step();
            return !ship->pending&&ship->hero.path.empty();
        };
        if(!select(3,4,409))return 658;
        if(!select(1,3,683))return 659;
        const auto ingredients=ship->stew.added;
        for(int id:{721,729}){
            int page=id==721?2:5,row=id==721?1:2;
            if(!select(page,row,id)||!apply(196,94)||!ship->stew.discarded(id))return 660;
            if(ship->stew.added!=ingredients||!ship->talk.pages.empty())return 661;
            ship=loadGame(saveGame(*ship));
            if(!ship||!ship->stew.discarded(721)||ship->stew.discarded(729)!=(id==729)||
               ship->stew.added!=ingredients||!ship->excavation.complete||
               !ship->carla.hasShirt(ship->barTalk.memory))return 662;
            if(use(page,row)&&ship->food.selected==id)return 663;
        }
        if(!select(1,4,449)||!apply(196,94)||!ship->stew.keptMap||
           !says(departure::lines.at("keepMap")))return 664;
        ship=loadGame(saveGame(*ship));
        if(!ship||!ship->stew.keptMap||ship->stew.added!=ingredients||!select(1,4,449))return 665;
        if(!apply(192,116)||!ship->supplies.flame||!says(departure::lines.at("burnMap")))return 666;
        // El fuego vuelve a habilitar la página 5 aunque ya no quede la camiseta del tesoro.
        for(int page:{5,2}){
            if(!use(page,page==5?2:1)||ship->food.selected>0)return 668;
            ship->key('l');
            if(ship->commandTitle().find(U"camiseta")!=std::u32string::npos)return 669;
        }
        ship->forest.petal=true;
        if(!select(2,2,670))return 667;
    }
    // OC 163. La piedra de mechero requiere metal y proximidad a la presa.
    {
        using Atlas=lookout::departure::Atlas;
        using L=lookout::Location;
        auto scene=create(destinations[RiverStart]);
        if(!scene)return 535;
        const auto start=scene->hero.pos;
        scene->landing.atlas.notes|=16;
        scene->landing.atlas.visitor.fortReady=true;
        scene->landing.atlas.powder=scene->landing.atlas.cannonball=true;
        auto page=[&](int number){
            for(int i=0;i<7&&scene->cabin.page!=number;++i)scene->click({85,193});
            scene->draw();
            return scene->cabin.page==number;
        };
        if(!page(6))return 536;
        scene->key('u');scene->click({170,165});
        if(scene->landing.selectedItem!=845)return 537;
        scene->click({200-scene->screen.camera,114});
        for(int i=0;i<180&&!scene->landing.atlas.water.primed;++i)scene->step();
        if(!scene->landing.atlas.water.primed||scene->landing.atlas.powder)return 538;
        auto primed=saveGame(*scene);
        struct Strike {int metalPage,row;bool reverse,far;Atlas::Optic optic=Atlas::Absent;};
        constexpr Strike cases[]={{6,2,false,false},{6,2,true,false},{6,2,false,true},
                                  {0,1,false,false},{0,1,true,false},{6,3,false,false},
                                  {6,0,false,false,Atlas::Spyglass},{6,0,false,false,Atlas::Lens}};
        for(auto test:cases){
            scene=lookout::loadGame(primed);
            if(!scene||!(scene->landing.atlas.notes&16)||!scene->landing.atlas.cannonball)return 539;
            if(test.far)scene->hero.pos=start;
            if(test.metalPage==0)scene->yard.compass=true;
            scene->landing.atlas.optic=test.optic;
            if(!page(test.reverse?test.metalPage:2))return 540;
            scene->key('u');
            scene->click({170,156+9*(test.reverse?test.row:4)});
            if(test.reverse&&test.metalPage==6){
                if(scene->landing.selectedItem||scene->actions.selected!=isla::Verb::Walk||
                   scene->landing.text.empty()||scene->landing.text.current().text!=lookout::replies::lines.at("other").front()||
                   !scene->landing.atlas.water.primed||scene->landing.atlas.water.busy())return 541;
                continue;
            }
            int selected=!test.reverse?163:800;
            if(scene->landing.selectedItem!=selected)return 541;
            if(!page(test.reverse?2:test.metalPage)||scene->landing.selectedItem!=selected)return 542;
            scene->click({170,156+9*(test.reverse?4:test.row)});
            auto& atlas=scene->landing.atlas;
            if(test.optic==Atlas::Lens){
                if(atlas.water.busy()||atlas.water.flowing||!atlas.water.primed||scene->landing.text.empty())return 548;
                continue;
            }
            if(!atlas.water.busy()||!saveGame(*scene).empty())return 543;
            for(int tick=0;tick<15;++tick){
                if(atlas.water.phase!=decltype(atlas.water)::Strike||scene->hero.pose!=(tick<6?0:tick<9?10:13))return 544;
                scene->draw();scene->step();
            }
            if(test.far){
                if(atlas.water.busy()||atlas.water.flowing||!atlas.water.primed
                   ||scene->location!=L::River||scene->hero.pos!=start)return 545;
                continue;
            }
            for(int tick=0;tick<300&&atlas.water.busy();++tick)scene->step();
            if(atlas.water.busy()||atlas.water.primed||!atlas.water.flowing
               ||scene->location!=L::Center||scene->hero.pos!=isla::Point{147,151})return 546;
            if(!atlas.cannonball||!(atlas.notes&16))return 547;
        }
    }
    int failed=0;
    for(auto& d:destinations){
        auto scene=create(d);
        if(!scene||scene->location!=d.room){std::printf("Invalid stop %d\n",int(d.stop));++failed;continue;}
        if(d.stop==RiverStart||d.stop==CaptainStart){
            auto& g=*scene;
            auto& state=g.landing;
            const auto start=g.hero.pos;
            auto remote=[&](isla::Point p,isla::Verb verb,const char* key,int line,bool right=false){
                g.draw();
                g.actions.selected=verb;
                g.click({p.x-g.screen.camera,p.y},right);
                for(int i=0;i<6&&state.text.empty();++i)g.step();
                bool ok=!state.text.empty()&&state.text.current().text==lookout::departure::lines.at(key)[line]
                    &&g.hero.pos==start&&g.hero.path.empty()&&!state.atlas.magnet.busy();
                if(!ok)std::printf("Remote action failed %s %d\n",key,line);
                state.text.clear();
                return ok;
            };
            if(d.stop==CaptainStart){
                if(!remote({120,58},isla::Verb::Walk,"captainRoom301",0,true))return 141;
                if(!remote({120,58},isla::Verb::Open,"captainRoom301",1))return 142;
            }else{
                auto old=saveGame(g);
                if(old.empty()||old.find(" SUN")!=old.npos||!lookout::loadGame(old))return 143;
                if(!remote({273,18},isla::Verb::Look,"sunGlare",0))return 144;
                if(!remote({273,18},isla::Verb::Walk,"sunWalk",0))return 145;
                auto record=saveGame(g);
                auto restored=lookout::loadGame(record);
                if(!restored||!restored->landing.atlas.water.noticedSun)return 146;
                auto pos=record.find(" SUN");
                if(pos==record.npos||lookout::loadGame(record.insert(pos," SUN")))return 147;
            }
        }
        if(d.stop==Hold){
            using isla::Verb;
            using namespace lookout;
            auto& g=*scene;
            auto& pages=g.talk.pages;
            // LS 200 de la sala 8 en research/reloj_sonidos.py, con semilla de inicio.
            auto hold=g.supplies;
            hold.holdRandom={};hold.holdTick=0;
            for(int id:{65,64,64,65,63,63,64,64,64,63,65,64,64,63,65,64,65,63,64,63}){
                isla::audio::Effects fx;
                hold.stepHold(fx);
                if(!fx.playing(id==65?sounds::effect0065:id==64?sounds::effect0064:sounds::effect0063))return 112;
                fx.stop(sounds::effect0063);fx.stop(sounds::effect0064);fx.stop(sounds::effect0065);
                hold.stepHold(fx);hold.stepHold(fx);
                if(fx.active())return 112;
            }
            auto random=g.supplies.holdRandom;
            for(int tick=0;tick<18;++tick){
                g.step();
                if(tick%3==0)random(3);
                if(g.supplies.holdFrame()!=tick/3%3||g.supplies.holdRandom!=random||!pages.empty())return 111;
                if(!g.effects.playing(sounds::effect0063)&&!g.effects.playing(sounds::effect0064)
                    &&!g.effects.playing(sounds::effect0065))return 112;
            }
            // La entrada opcional de F8 se prueba aparte de la visita ordinaria.
            auto session=create(destinations[Hold]);
            if(!session||grants(*session).size()<=6||session->supplies.holdSmell||session->supplies.smellDelay)return 643;
            auto& speech=session->talk.pages;
            const auto& smell=departure::lines.at("holdSmell");
            const auto herman=session->landing.atlas.home.withHerman;
            if(smell.size()!=4)return 644;
            for(int repeat=0;repeat<3;++repeat){
                if(repeat==2)session->supplies.enterHold();
                else grant(*session,6);
                if(!speech.empty()||session->landing.atlas.home.withHerman!=herman||!grants(*session)[6].owned
                   ||!session->supplies.holdSmell||session->supplies.smellDelay!=3||session->supplies.holdTick)return 645;
                if(!repeat){
                    auto copy=loadGame(saveGame(*session));
                    if(!copy||copy->supplies.holdSmell||copy->supplies.smellDelay||grants(*copy)[6].owned)return 651;
                    for(int t=0;t<4;++t)copy->step();
                    if(!copy->talk.pages.empty())return 652;
                }
                for(int t=1;t<=3;++t){
                    session->step();
                    if(t<3&&!speech.empty())return 646;
                }
                if(speech.remainingPages()!=4)return 647;
                grant(*session,6);
                for(int t=0;t<3;++t)session->step();
                if(speech.remainingPages()!=4||session->landing.atlas.home.withHerman!=herman)return 648;
                for(const auto& line:smell){
                    if(speech.empty()||speech.current().text!=line)return 649;
                    speech.advance();
                }
                for(int t=0;t<4;++t)session->step();
                if(!speech.empty()||grants(*session)[6].owned)return 650;
            }
            auto reply=[&](isla::Point p,Verb verb,const char* key,bool secondary=false){
                g.draw();
                g.actions.selected=verb;
                g.click(p,secondary);
                for(int tick=0;tick<300&&pages.empty();++tick)g.step();
                for(auto& line:departure::lines.at(key)){
                    if(pages.empty()||pages.current().text!=line){
                        std::printf("Missing hold response %s\n",key);
                        return false;
                    }
                    pages.advance();
                }
                return pages.empty();
            };
            if(!reply({280,101},Verb::Open,"emptyBarrelsOpen"))return 113;
            if(!reply({280,101},Verb::Walk,"emptyBarrelsLook",true))return 114;
            if(!reply({177,101},Verb::Open,"rustedChestsOpen"))return 115;
            if(!reply({177,101},Verb::Look,"rustedChestsLook"))return 116;
            g.supplies.wine=true;
            g.cabin.page=4;
            if(!reply({170,175},Verb::Open,"wineOpen"))return 117;
            if(!reply({170,175},Verb::Close,"wineClose"))return 118;
            if(!reply({170,175},Verb::Walk,"wineLook",true))return 119;
            if(!g.supplies.wine)return 120;
            auto inspectRope=[&](isla::Point p){
                g.draw();
                g.click(p,true);
                for(int tick=0;tick<300&&pages.empty();++tick)g.step();
                if(pages.empty()||pages.current().text!=U"Es un enorme trozo de cuerda.")return false;
                pages.advance();
                return pages.empty();
            };
            const isla::Point rope{216,132};
            if(!inspectRope(rope)||g.supplies.holdRope)return 148;
            auto old=saveGame(g);
            auto earlier=loadGame(old);
            if(!earlier||earlier->supplies.holdRope)return 149;
            g.draw();
            g.actions.selected=Verb::Take;
            g.click(rope,false);
            for(int tick=0;tick<300&&!g.supplies.holdRope;++tick)g.step();
            if(!g.supplies.holdRope||g.cabin.page!=4||!inspectRope({170,193}))return 150;
            auto restored=loadGame(saveGame(g));
            if(!restored||!restored->supplies.holdRope)return 151;
            auto hit=restored->supplies.hit(departure::hold::scene,rope,false,false);
            if(hit&&hit->id==95)return 152;
        }
        if(d.stop==LookoutStart||d.stop==Cabin||d.stop==BeachStart){
            for(int i=0;i<int(grants(*scene).size());++i){
                grant(*scene,i);
                if(i&&!grants(*scene)[i].owned)return 74;
                if(!lookout::loadGame(saveGame(*scene)))return 75;
            }
        }
        scene->draw();
        scene->step();
        scene->draw();
    }
    {
        using L=lookout::Location;
        using Lights=lookout::departure::CaveLighting;
        Lights lights;
        auto colors=[](const Lights& state){
            auto palette=std::to_array(lookout::departure::hall::palette);
            state.apply(palette.data());
            return palette;
        };
        const auto& base=lookout::departure::hall::palette;
        auto advanceLights=[&](int center){
            for(int i=0;i<3;++i)lights.step(L::HellHall,center);
        };
        lights.step(L::HellHall,64);
        auto first=colors(lights);
        if(first[1]!=base[4]||first[2]!=base[12]||first[10]!=base[6])return 31;
        lights.step(L::HellHall,305);
        lights.step(L::HellHall,305);
        if(colors(lights)!=first)return 32;
        lights.step(L::HellHall,303);
        auto stopped=colors(lights);
        if(stopped[1]!=base[1]||stopped[2]!=base[12]||stopped[10]!=base[6])return 32;
        advanceLights(305);
        auto next=colors(lights);
        if(next[3]!=base[6]||next[1]!=base[4]||next[11]!=base[12])return 33;
        advanceLights(304);
        if(colors(lights)[1]!=base[12])return 34;
        advanceLights(305);
        if(colors(lights)[9]!=base[12]||colors(lights)[2]!=base[6])return 35;
        advanceLights(303);
        if(colors(lights)[11]!=base[11]||colors(lights)[9]!=base[9])return 36;
        lights.step(L::Maze,32);
        if(colors(lights)[11]!=base[12])return 37;
        auto hall=create(destinations[MazeStart]);
        hall->step();hall->draw();
        if(hall->screen.palette!=base)return 38;
        auto verbInk=[&](isla::Color ink){
            auto& pixels=hall->screen.pixels;
            for(int y=153;y<189;++y)
                for(int x=0;x<147;++x)if(pixels[y*320+x]==ink)return true;
            return false;
        };
        if(!verbInk(base[4])||verbInk(base[2]))return 39;
        hall->click({304,85},true);
        for(int i=0;i<100&&hall->location==L::HellHall;++i)hall->step();
        if(hall->location!=L::Maze||hall->music()!=&lookout::mysteryMusic)return 40;
        hall->step();hall->draw();
        if(!verbInk(base[4])||hall->screen.palette!=lookout::departure::maze::palette)return 41;
        hall=create(destinations[MazeStart]);
        hall->landing.atlas.home.bottle=true;
        hall->draw();hall->click({304,85},true);
        for(int i=0;i<100&&hall->location==L::HellHall;++i)hall->step();
        if(hall->location!=L::Cliff||hall->music()||!hall->landing.atlas.home.active())return 42;
        hall=create(destinations[HallStart]);
        hall->draw();hall->click({64,20},true);
        for(int i=0;i<150&&hall->location==L::HellHall;++i)hall->step();
        hall->step();hall->draw();
        if(hall->location!=L::Plaza||hall->music()!=&lookout::jungleMusic||!verbInk(base[2])||verbInk(base[4]))return 43;
    }
    Navigator selector;
    if(selector.hit({290,30})!=14||selector.hit({258,30})!=13||selector.hit({226,30})!=12||selector.hit({194,30})!=11||selector.hit({160,30})!=10||selector.hit({130,30})!=9||selector.hit({142,180})!=16)return 136;
    auto scene=std::make_unique<lookout::Coast>();
    auto* intro=scene.get();
    bool door=false;
    using namespace lookout::sounds;
    scene->setDoor(door,true);
    if(!scene->effects.playing(effect0002))return 58;
    scene->effects.stop(effect0002);
    scene->setDoor(door,true);
    if(scene->effects.active())return 59;
    scene->setDoor(door,false);
    if(!scene->effects.playing(effect0003))return 60;
    Navigator menu;
    bool paused=true;
    for(int i=0;i<int(std::size(destinations));++i){
        menu.open=true;
        menu.draw(*scene);
        if(!menu.jump(scene,paused,i)||menu.open||paused||menu.original.get()!=intro)return 30+i;
        if(!checkInspector(menu,*scene))return 247;
        menu.draw(*scene);
        if(i==Recipe&&(!scene->stew.portion||!scene->supplies.paper))return 50;
        if(i==Boarding&&!scene->voyage.active())return 51;
        if(i==Land&&(!scene->stew.seen||scene->music()))return 52;
        if(i==Fortune){
            for(int t=0;t<39;++t){
                if(scene->music())return 54;
                scene->step();
            }
            if(scene->music()!=&lookout::mysteryMusic)return 55;
        }
        if(i==Map){
            if(scene->music()!=&lookout::islandMusic)return 56;
            for(int room=201;room<=220;++room){
                scene->location=lookout::Location(room);
                if(scene->music()!=&lookout::forestMusic)return 57;
            }
        }
    }
    menu.slot="test";
    menu.resume(scene,paused);
    if(!paused||scene.get()!=intro||menu.active()||!menu.slot.empty())return 53;
    using Landing=lookout::departure::Landing;
    auto island=create(destinations[PartThree]);
    if(!island||island->landing.stage!=Landing::Flight||island->music())return 389;
    island->skip();
    if(island->landing.stage!=Landing::Title||island->music()!=&lookout::landingMusic)return 390;
    island=create(destinations[PartThree]);
    constexpr int altitude[]={95,95,95,94,93,91,89,86,83,79,75,70,65,59,53,46,39,31,23,14};
    constexpr int sizeAt[]={4,8,13,19,26,34,43,53,64,76,89,103,118,134,151,169,188,208,229,251};
    for(int tick=0;tick<60;++tick){
        int frame=tick/3;
        auto& state=island->landing;
        if(state.stage!=Landing::Flight||state.flight.y!=altitude[frame]||state.flight.scale!=sizeAt[frame]
           ||!saveGame(*island).empty()||island->music())return 391;
        island->draw();
        if(island->screen.camera)return 392;
        island->step();
    }
    if(island->landing.stage!=Landing::Title||island->music()!=&lookout::landingMusic||!saveGame(*island).empty())return 61;
    island->skip();
    if(island->landing.stage!=Landing::Approach||island->music())return 62;
    island->skip();
    if(island->landing.stage!=Landing::Arrival)return 63;
    island->skip();
    if(island->landing.stage!=Landing::Buried)return 64;
    island->click({160,100});
    if(island->landing.stage!=Landing::Rise)return 900;
    island->skip();
    if(island->landing.stage!=Landing::Rise)return 901;
    for(int t=0;t<60;++t)island->step();
    if(island->landing.busy())return 901;
    island=create(destinations[PartThree]);
    for(int t=0;t<4000&&island->landing.stage!=Landing::Approach;++t)island->step();
    // LF 20, LS 202. La primera marcha se ve ya en el ciclo de entrada.
    for(int tick=0;tick<416*3;++tick){
        auto& l=island->landing;
        if(l.stage==Landing::Buried||l.stage==Landing::Free)return 65;
        if(!tick&&(l.stage!=Landing::Approach||l.animal.pos!=isla::Point{96,90}))return 65;
        if(tick==26*3&&l.animal.pos!=isla::Point{294,106})return 65;
        if(tick==33*3&&l.animal.pos!=isla::Point{234,100})return 65;
        if(tick==57*3&&l.stage!=Landing::Calls)return 65;
        if(tick==103*3&&(l.stage!=Landing::Arrival||l.guest.pos!=isla::Point{96,90}))return 65;
        if(tick==151*3){
            if(l.text.empty()||l.guest.pose!=4)return 65;
            auto greeting=l.text.current().text;
            island->click({124,67});
            island->click({124,67},true);
            if(l.text.empty()||l.text.current().text!=greeting)return 65;
        }
        if(tick==209*3&&l.guest.pose!=6)return 65;
        if(tick==314*3&&l.guest.pose!=8)return 65;
        if(tick==330*3&&l.guest.pose!=7)return 65;
        if(tick==390*3&&(l.stage!=Landing::Exit||l.guest.pos!=isla::Point{300,104}))return 65;
        island->step();
        if(tick%10==0)island->draw();
    }
    if(island->landing.stage!=Landing::Buried||island->landing.speech!=4)return 65;
    if(!incorporacion(*island,false))return 66;
    island->draw();
    auto run=[&](int n){while(n-->0)island->step();island->draw();};
    auto inventoryPage=[&](int target){
        for(int i=0;i<8&&island->cabin.page!=target;++i)island->click({85,193});
        return island->cabin.page==target;
    };
    {
        auto restored=lookout::loadGame(saveGame(*island));
        if(!restored||restored->location!=lookout::Location::Beach||restored->hero.pos!=lookout::Point{344,105}
           ||restored->landing.stage!=Landing::Free||restored->music())return 393;
        for(int page:{0,1}){
            island->cabin.page=restored->cabin.page=page;
            island->draw();restored->draw();
            for(int y=153;y<198;++y)for(int x=157;x<320;++x)
                if(island->screen.pixels[y*320+x]!=restored->screen.pixels[y*320+x])return 394;
            for(int row:{page?3:1,page?4:2}){
                restored->click({165,156+row*9},true);
                if(restored->landing.text.empty())return 395;
                restored->skip();
            }
        }
        island->cabin.page=0;
    }
    island->click({165,165});
    if(island->landing.text.empty())return 76;
    island->skip();
    if(!inventoryPage(1))return 563;
    island->click({165,181});
    if(island->landing.text.empty())return 77;
    island->skip();
    if(!inventoryPage(0))return 564;
    auto sand=[&](int x,int y){return island->screen.pixels.at(y*320+x-island->screen.camera);};
    auto beforeFruit=saveGame(*island);
    {
        auto check=lookout::loadGame(beforeFruit);
        if(!check)return 412;
        check->draw();
        auto x=236-check->screen.camera;
        auto bunch=check->landing.hit({x,14},check->screen.camera);
        if(!bunch||bunch->id!=272)return 413;
        check->key('p');
        check->click({x,14});
        for(int i=0;i<180&&check->landing.text.empty();++i)check->step();
        auto& text=check->landing.text;
        if(text.empty()||text.current().text!=U"No llego desde aquí."||check->landing.fruit()!=0)return 414;
        int remaining=text.current().duration;
        if(!saveGame(*check).empty())return 414;
        check->key('o');
        if(check->actions.selected!=isla::Verb::Open||text.empty()||text.current().duration!=remaining)return 414;
        check->draw();
        check->click({104,165});
        if(check->actions.selected!=isla::Verb::Look||text.empty()||text.current().duration!=remaining)return 414;
        check->click({236-check->screen.camera,14});
        for(int i=0;i<180&&check->landing.pending;++i)check->step();
        if(text.remainingPages()!=1||!text.blocksInput()||check->landing.fruit()!=0)return 415;
        if(text.empty()||text.current().text!=lookout::departure::lines.at("beach272").front())return 415;
    }
    for(bool single:{false,true}){
        using Bunch=Landing::Bunch;
        if(single){
            island->key('p');island->click({208-island->screen.camera,92});run(90);
            if(island->landing.fruit()!=1)return 242;
        }
        island->landing.dropFruit();
        island=lookout::loadGame(saveGame(*island));
        if(!island||island->landing.bunch!=Bunch::OnSand)return 243;
        run(1);
        auto bunch=island->landing.hit({208,92},0);
        if(!bunch||bunch->id!=278)return 244;
        island->key('p');island->click({208-island->screen.camera,92});run(90);
        if(island->landing.fruit()!=3||island->landing.bunch!=Bunch::Taken)return 245;
        island=lookout::loadGame(saveGame(*island));
        if(!island)return 246;
        island->landing.dropFruit();
        if(island->landing.bunch!=Bunch::Taken||island->landing.fruit()!=3)return 247;
        auto& state=island->landing;
        auto village=lookout::Location::Village;
        state.atlas.tribe.interact(309,isla::Verb::Take,island->hero,village,state.text,state.visit);
        if(state.fruit()!=5)return 248;
        island=lookout::loadGame(beforeFruit);
        if(!island)return 249;
        run(1);
    }
    auto pixel=sand(208,91);
    island->key('p');island->click({208-island->screen.camera,92});
    run(90);
    if(!island->landing.banana)return 67;
    island->click({300-island->screen.camera,120});
    run(60);
    if(sand(208,91)==pixel)return 73;
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.banana)return 68;
    island->click({263-island->screen.camera,69},true);
    run(30);
    if(island->landing.text.empty()||!saveGame(*island).empty())return 69;
    island->skip();
    island->click({300-island->screen.camera,50});
    run(90);
    if(island->music()!=&lookout::jungleMusic)return 70;
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.banana)return 71;
    island->click({153,148});
    run(130);
    if(island->location!=lookout::Location::Beach||!island->landing.banana)return 72;
    auto old=saveGame(*island);
    // Antes de MONO, las partidas terminaban justo tras el primer plátano.
    // Una extensión nueva sin el estado de la isla es un guardado truncado.
    const auto history=old.find(" @ISLANDORDER 1 273 MONO ");
    if(history==old.npos||lookout::loadGame(old.substr(0,old.find(" MONO "))))return 78;
    old.resize(history);
    if(!lookout::loadGame(old)||lookout::loadGame(old+" MONO 0 2 151 126 0 214 106 141 128"))return 78;
    {
        using L=lookout::Location;
        island=create(destinations[JungleStart]);
        if(!island)return 478;
        auto& hero=island->hero;
        auto& land=island->landing;
        auto& atlas=land.atlas;
        auto label=[&](isla::Point cursor,L room=L::Jungle){
            return atlas.mapLabel(room,cursor,hero,land.gap,land.visit);
        };
        // El rótulo automático sigue al actor, pero cede el sitio al destino bajo el cursor.
        for(int tick=1;tick<=122;++tick){
            island->step();
            auto automatic=label({95,80});
            if(tick==1||tick==122){
                if(!automatic.text.empty())return 479;
            }else if(tick<=61){
                if(automatic.text!=U"Guybrush"||automatic.at!=hero.pos)return 480;
            }else if(automatic.text!=U"mono"||automatic.at!=land.visit.tiny.pos)return 481;
            if(label({135,96}).text!=U"grieta"||label({151,148}).text!=U"playa")return 482;
        }
        if(label(hero.pos).text!=U"Guybrush"||label(land.visit.tiny.pos).text!=U"mono")return 483;
        for(int x:{25,290}){
            hero.pos={x,100};
            auto actor=label(hero.pos);
            if(actor.text!=U"Guybrush"||actor.at!=isla::Point{std::clamp(x,40,280),100})return 484;
        }
        const isla::Point river{180,146};
        atlas.sector=atlas.Foot;
        if(label(river,L::Center).text!=U"cauce seco de río")return 485;
        atlas.water.flowing=true;
        if(label(river,L::Center).text!=U"río")return 486;
        atlas.sector=atlas.Upper;
        if(!label(river,L::Center).text.empty())return 487;
    }
    {
        using L=lookout::Location;
        auto map=create(destinations[JungleStart]);
        if(!map)return 601;
        for(int i=0;i<70;++i)map->step();
        auto pendingFlight=saveGame(*map);
        auto tag=pendingFlight.find(" VULTURES2 ");
        if(tag==std::string::npos)return 602;
        auto legacy=pendingFlight;
        legacy.erase(tag+9,1);
        auto oldFlight=lookout::loadGame(legacy);
        if(!oldFlight||!oldFlight->landing.atlas.vultures.legacy||saveGame(*oldFlight)!=legacy)return 603;
        legacy.erase(tag,legacy.find(" RIVER ",tag)-tag);
        if(!lookout::loadGame(legacy))return 603;
        auto invalid=pendingFlight;
        invalid[tag+11]='9';
        if(lookout::loadGame(invalid))return 604;
        auto restored=lookout::loadGame(pendingFlight);
        if(!restored||saveGame(*restored)!=pendingFlight)return 605;
        for(int i=0;i<240;++i)restored->step();
        if(restored->landing.atlas.vultures.stage!=1)return 606;
        restored->click({26,28});
        for(int i=0;i<500&&restored->location==L::Jungle;++i)restored->step();
        if(restored->location!=L::West)return 607;
        for(int tick=0;tick<=550;++tick){
            if(tick==40||tick==365||tick==550){
                auto data=saveGame(*restored);
                auto copy=lookout::loadGame(data);
                if(!copy||saveGame(*copy)!=data)return 608;
                auto& bird=restored->landing.atlas.vultures.birds[0];
                if(!bird.visible||bird.pos!=copy->landing.atlas.vultures.birds[0].pos)return 609;
                if(tick==550){
                    auto& atlas=restored->landing.atlas;
                    if(!overVulture(atlas.vultures,bird.pos)||atlas.vultures.stage!=2)return 610;
                    if(atlas.mapLabel(L::West,bird.pos,restored->hero,restored->landing.gap,
                                      restored->landing.visit).text!=U"buitre")return 611;
                }
                restored=std::move(copy);
            }
            restored->step();
        }
    }
    {
        auto shore=create(destinations[KeyBeach]);
        if(!shore)return 617;
        for(int tick=0;tick<17;++tick)shore->step();
        auto data=saveGame(*shore);
        auto at=data.find(" BIRDS ");
        if(at==std::string::npos)return 618;
        auto end=data.find(" RIVER ",at);
        auto wings=data.find(" WINGS ",at);
        if(end==std::string::npos||wings==std::string::npos||wings>end)return 619;
        if(!lookout::loadGame(data.substr(0,wings)+data.substr(end))
           ||lookout::loadGame(data.substr(0,wings)+" WINGS 0 0 999 0 0 3"+data.substr(end)))return 619;
        auto legacy=data;
        legacy.erase(at,end-at);
        if(!lookout::loadGame(legacy))return 620;
        auto corrupt=data;
        corrupt.replace(at,end-at," BIRDS 1 1 1 0 321 0 1 320 0 10 5 1 11 5");
        if(lookout::loadGame(corrupt))return 621;
        auto copy=lookout::loadGame(data);
        if(!copy||saveGame(*copy)!=data)return 622;
        for(int tick=0;tick<240;++tick){
            auto& first=shore->landing.atlas.sky;
            auto& second=copy->landing.atlas.sky;
            if(first.clock!=second.clock||first.random!=second.random)return 623;
            for(int i:{0,1}){
                const auto& a=first.birds[i];
                const auto& b=second.birds[i];
                if(a.pos!=b.pos||a.facing!=b.facing||a.path!=b.path)return 624;
            }
            shore->step();copy->step();
        }
    }
    island=create(destinations[JungleStart]);
    if(!island)return 79;
    grant(*island,1);
    auto start=island->landing.visit.tiny.pos;
    run(10);
    if(island->landing.visit.tiny.pos==start)return 80;
    // LS 203 solo deriva a la sala 21 una vez que LS 202 haya cedido a LS 200.
    if(island->landing.visit.onMap(island->landing.visit.tiny.pos,island->hero))return 80;
    run(30);
    island->click(island->landing.visit.tiny.pos);
    run(28);
    if(island->location!=lookout::Location::Grove)return 81;
    auto target=[&](){
        auto& m=island->landing.visit;
        return lookout::Point{m.ape.pos.x,m.ape.pos.y-9-m.elevation()};
    };
    auto look=[&](const char* key){
        island->key('l');island->click(target());
        auto& text=island->landing.text;
        if(text.empty()||text.current().text!=lookout::departure::lines.at(key).front())return false;
        island->skip();
        return true;
    };
    auto offer=[&](int row){
        island->key('g');
        island->click({166,156+row*9});
        island->click(target());
        for(int ticks=0;ticks<180&&island->landing.visit.locked();++ticks)run(1);
    };
    auto& m=island->landing.visit;
    using Visit=lookout::departure::GroveVisit;
    if(!look("monkeyHungry"))return 82;
    for(int i=0;i<Visit::climbTicks&&m.motion==Visit::Climb;++i)run(1);
    offer(1);
    if(island->landing.text.empty()||island->landing.fruit()!=1||
        island->landing.text.current().text!=lookout::departure::lines.at("monkeyRefuse").front())return 83;
    island->skip();
    for(int i=0;i<2000&&(m.motion!=Visit::Climb||m.frame!=0);++i)run(1);
    if(m.motion!=Visit::Climb)return 84;
    run(39);
    if(m.elevation()!=28)return 85;
    island->key('g');island->click({166,156});island->click(target());
    if(island->landing.text.empty()||m.fed||
        island->landing.text.current().text!=lookout::departure::lines.at("monkeyWait").front())return 86;
    island->skip();run(Visit::climbTicks-39);
    offer(0);
    if(island->landing.fruit()||m.fed!=1)return 87;
    auto entry=m.entrance;
    island->click({304,98});
    for(int t=0;t<150&&island->location==lookout::Location::Grove;++t)run(1);
    if(island->location!=lookout::Location::Jungle||island->hero.pos!=entry)return 88;
    island=lookout::loadGame(saveGame(*island));
    if(!island||island->landing.visit.fed!=1||island->landing.fruit())return 89;
    {
        if(!island->landing.visit.following)return 228;
        auto temporary=lookout::loadGame(saveGame(*island));
        if(!temporary||!temporary->landing.visit.following)return 229;
        temporary->click({105,101});
        bool moved=false,returned=false;
        for(int i=0;i<420&&!returned;++i){
            temporary->step();
            auto& v=temporary->landing.visit;
            if(v.following&&Visit::distance(v.trailStart(),v.tiny.pos)>10)moved=true;
            if(!v.following&&Visit::distance(v.tiny.pos,{151,126})<4)returned=true;
        }
        if(!moved||!returned||temporary->landing.visit.fed!=1)return 230;
    }
    for(int t=0;t<60&&!island->landing.visit.onMap(island->landing.visit.tiny.pos,island->hero);++t)run(1);
    island->click(island->landing.visit.tiny.pos);
    for(int t=0;t<30&&island->location==lookout::Location::Jungle;++t)run(1);
    if(island->location!=lookout::Location::Grove)return 90;
    grant(*island,2);
    island->click({166,156});
    if(island->cabin.page!=7||island->landing.heldFruit()!=30)return 383;
    for(int i=2;i<=5;++i){
        // Elegir primero la última fruta de la aldea. La primera ya se entregó.
        int row=i==5?0:6-i;
        island->click({166,156+row*9},true);
        if(island->landing.text.empty()||island->landing.text.current().text!=lookout::departure::lines.at("beach273").front())return 384;
        island->skip();
        offer(row);
        if(i==2){
            auto record=saveGame(*island);
            auto at=record.find(" GIVEN 17 ");
            if(at==record.npos)return 385;
            auto copy=lookout::loadGame(record);
            if(!copy||copy->landing.heldFruit()!=14)return 386;
            auto old=record;
            old.erase(at,9);
            auto legacy=lookout::loadGame(old);
            if(!legacy||legacy->landing.heldFruit()!=28)return 387;
            for(auto invalid:{" GIVEN 0 "," GIVEN 1 "," GIVEN 32 "}){
                auto bad=record;
                bad.replace(at,10,invalid);
                if(lookout::loadGame(bad))return 388;
            }
        }
        if(island->landing.visit.fed!=i||island->landing.fruit()!=5-i)return 91;
        if(!look(i<5?"monkeyMore":"monkeyHappy"))return 92;
    }
    island=lookout::loadGame(saveGame(*island));
    if(!island||island->landing.visit.fed!=5)return 93;
    island->click({25,94});
    for(int t=0;t<150&&island->location==lookout::Location::Grove;++t)run(1);
    if(island->location!=lookout::Location::Jungle)return 94;
    island->click({105,101});run(95);
    if(Visit::distance(island->hero.pos,island->landing.visit.tiny.pos)>4)return 95;
    island=create(destinations[JungleStart]);
    island->click({148,100});run(150);
    if(island->location!=lookout::Location::Crack||island->music())return 96;
    auto arrival=island->landing.gap.entrance;
    island->key('p');island->click({180,54});run(34);
    if(island->landing.gap.oars||island->landing.gap.level||island->landing.text.empty())return 97;
    island->skip();
    grant(*island,3);
    auto tie=[&](int row,int x,int y){
        island->key('u');island->click({170,157+row*9});island->click({x,y});
    };
    tie(1,106,100);
    run(15);
    if(!saveGame(*island).empty())return 98;
    run(135);
    if(island->landing.gap.first!=2||island->landing.gap.held!=1)return 99;
    island->click({132,85});run(125);
    if(island->landing.gap.level!=1)return 100;
    auto mid=saveGame(*island);
    island=lookout::loadGame(mid);
    if(!island||island->landing.gap.level!=1)return 101;
    auto bad=mid;
    bad.replace(bad.find(" GAP "),std::string::npos," GAP 3 2 0 0 0 0 148 100");
    if(lookout::loadGame(bad))return 102;
    if(!inventoryPage(2))return 565;
    tie(0,139,71);run(150);
    if(island->landing.gap.second!=1||island->landing.gap.held)return 103;
    grant(*island,3);
    if(island->landing.gap.held)return 104;
    island->key('p');island->click({180,54});run(150);
    if(island->landing.gap.level!=2||!island->landing.gap.oars)return 105;
    island=lookout::loadGame(saveGame(*island));
    if(!island||island->landing.gap.level!=2)return 106;
    island->click({16,137});run(320);
    if(island->location!=lookout::Location::Jungle||island->hero.pos!=arrival)return 107;
    island->click({151,148});run(150);
    if(island->location!=lookout::Location::Beach)return 108;
    island->key('u');island->click({145-island->screen.camera,116});
    for(int t=0;t<240&&!island->landing.gap.rowing;++t)run(1);
    if(!island->landing.gap.rowing||island->landing.gap.oars||island->hero.pos!=lookout::Point{156,168})return 109;
    {
        using L=lookout::Location;
        using lookout::departure::BoatWake;
        auto active=[](const BoatWake& wake){
            return std::count_if(wake.marks.begin(),wake.marks.end(),[](const auto& m){return m.age!=-1;});
        };
        // SC 35/36. Cada marca conserva la posición y el rumbo del paso en que nació.
        BoatWake wake{};
        auto boat=island->hero;
        boat.path={{180,168}};
        for(int tick=1;tick<=51;++tick){
            if(tick==28)boat.path.clear();
            boat.pos={156+std::min(tick,27),168};
            boat.facing=tick<=9?isla::Right:tick<=18?isla::Back:isla::Left;
            wake.step(L::Jungle,true,boat);
            int count=0;
            for(int born:{9,18,27}){
                int age=tick-born;
                if(age<0||age>=24)continue;
                ++count;
                auto facing=born==9?isla::Right:born==18?isla::Back:isla::Left;
                if(std::none_of(wake.marks.begin(),wake.marks.end(),[&](const auto& m){
                    return m.age==age&&m.pos==isla::Point{156+born,168}&&m.facing==facing;
                }))return 465;
            }
            if(active(wake)!=count)return 466;
        }
        boat.path={{120,168}};
        for(int t=0;t<9;++t)wake.step(L::Jungle,true,boat);
        if(active(wake)!=1)return 467;
        for(int t=0;t<8;++t){
            wake.step(L::West,true,boat);
            if(active(wake))return 468;
        }
        wake.step(L::West,true,boat);
        if(active(wake)!=1)return 469;
        wake.step(L::West,false,boat);
        if(active(wake))return 470;

        island->click({212,173});run(18);
        if(active(island->landing.atlas.wake)!=2)return 471;
        run(159); // 59 ciclos del giro inicial al último paso.
        if(island->hero.pos!=lookout::Point{212,173}||!active(island->landing.atlas.wake))return 472;
        run(24); // La última estela también debe desaparecer.
        if(active(island->landing.atlas.wake))return 472;
    }
    if(island->hero.pos!=lookout::Point{212,173})return 110;
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.gap.rowing)return 111;
    auto travel=[&](int x,int y,int room,bool right=false,int limit=2000){
        island->click({x,y},right);
        for(int t=0;t<limit;++t){
            island->step();
            if(!island->landing.busy()&&island->hero.path.empty()&&
               !(island->followsIsland()&&island->followCamera.moved))break;
        }
        island->draw();
        auto copy=lookout::loadGame(saveGame(*island));
        if(int(island->location)!=room||!copy||copy->location!=island->location){
            std::printf("travel %d,%d expected %d got %d at %d,%d save %d\\n",x,y,room,int(island->location),island->hero.pos.x,island->hero.pos.y,int(bool(copy)));
            return false;
        }
        island=std::move(copy);return true;
    };
    auto interact=[&](char verb,int x,int y,int room){
        island->key(verb);
        return travel(x,y,room);
    };
    // Las imágenes de los objetos 842 y 780 borran la cuerda y la pluma del fondo.
    for(bool rope:{true,false}){
        auto room=create(destinations[rope?FortStart:HullStart]);
        if(!room)return 823;
        auto pixel=[&](){
            room->draw();
            int x=(rope?146:204)-room->screen.camera;
            if(x<0||x>=320)return -1;
            return int(room->screen.pixels[(rope?128:121)*320+x]);
        };
        auto& data=*lookout::findRoom(int(room->location));
        if(pixel()!=int(data.colors[rope?0:83]))return 824;
        if(rope)room->landing.gap.held|=2;
        else room->landing.atlas.cargo.feather=true;
        room=lookout::loadGame(saveGame(*room));
        if(!room)return 825;
        int empty=rope?lookout::departure::fort::img842.pixels[8*32+10]:0;
        if(pixel()!=int(data.colors[empty]))return 826;
    }
    // SC 33/114/115. Cuatro unidades por ciclo al pulsar una salida.
    // Una nueva orden libre cambia el rumbo y la velocidad a una unidad.
    {
        auto state=saveGame(*island);
        island->click({3,83});
        if(!island->landing.pending||island->hero.path.empty())return 473;
        run(2);
        if(island->hero.pos!=lookout::Point{212,173})return 474;
        run(1);
        if(island->hero.pos!=lookout::Point{208,173}||island->hero.facing!=isla::Front)return 474;
        run(12);
        if(island->hero.pos!=lookout::Point{192,173}||island->hero.facing!=isla::Left)return 474;
        island->click({250,168});
        if(island->landing.pending||island->hero.path.empty())return 475;
        run(3);
        if(island->hero.pos!=lookout::Point{192,172}||island->hero.facing!=isla::Front)return 476;
        run(3);
        if(island->hero.pos!=lookout::Point{193,172}||island->hero.facing!=isla::Right)return 476;
        island=lookout::loadGame(state);
        if(!island)return 477;
    }
    if(!travel(3,83,3)||!travel(106,174,130))return 116;
    island->click({289,118},true);
    for(int t=0;t<2000&&!island->landing.atlas.visitor.talk.active;++t)island->step();
    if(island->landing.atlas.notes!=1||island->landing.text.empty()||
       island->landing.text.current().text!=lookout::departure::lines.at("herman025B").front())return 371;
    island->skip();island->key('3');island->skip();
    {
        auto& guest=island->landing.atlas.visitor;
        for(int t=0;t<180&&guest.busy();++t)run(1);
        if(guest.busy()||!guest.departing())return 372;
        auto state=saveGame(*island);
        auto at=state.find(" WALK94 ");
        if(at==state.npos)return 372;
        auto copy=lookout::loadGame(state);
        if(!copy||saveGame(*copy)!=state)return 372;
        if(lookout::loadGame(std::string(state).replace(at+8,state.find(" VILLAGE ",at)-at-8,"241 73 9 3")))return 372;
        auto start=copy->hero.pos;
        copy->draw();copy->click({194,121});
        for(int i=0;i<180;++i){
            copy->step();island->step();
            const auto& other=copy->landing.atlas.visitor;
            if(i==6&&(copy->hero.pos==start||!other.departing()))return 372;
            if(guest.pos!=other.pos||guest.phase!=other.phase||guest.facing!=other.facing||
               guest.walkFrame!=other.walkFrame)return 372;
        }
        if(guest.departing())return 372;
    }
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.atlas.visitor.beachSeen||island->landing.atlas.visitor.talk.encounters!=1)return 372;
    island->draw();
    if(!travel(100,111,3,true)||!travel(218,196,2))return 116;
    if(!travel(302,2,5)||!travel(128,117,131)||!travel(69,106,131,true)||island->landing.atlas.notes!=9)return 117;
    // travel restaura desde el guardado. La botella vacía dura hasta salir de la playa.
    auto bottle=[&]{
        auto& state=island->landing;
        auto hit=state.atlas.hit(lookout::Location::EastBeach,{69,106},state.gap);
        return hit&&hit->id==293;
    };
    if(!bottle()||!travel(105,111,5,true)||bottle())return 822;
    if(!travel(61,3,6)
       ||!travel(266,157,132)||!travel(289,118,132,true)||island->landing.atlas.notes!=11||!travel(100,111,6,true)||!travel(300,196,5)||!travel(76,197,2))return 117;
    island->click({151,148});run(219);
    if(island->location!=lookout::Location::Jungle||island->hero.pos!=lookout::Point{151,166})return 112;
    run(3);
    if(island->location!=lookout::Location::Beach||island->landing.gap.rowing||!island->landing.gap.equipped)return 112;
    // La barca está equipada tras el recorrido anterior. Solo se prepara la caída de la fruta.
    island->landing.dropFruit();island->draw();
    if(!interact('p',208-island->screen.camera,92,20)||island->landing.fruit()!=3)return 250;
    island->draw();
    if(!interact('u',145-island->screen.camera,116,2)||!travel(302,2,5)||!travel(61,3,6)
       ||!travel(266,157,132)||!travel(100,40,6,true)||!travel(116,51,25))return 251;
    for(int n=0;n<4&&!island->landing.atlas.tribe.west;++n){
        island->draw();if(!travel(8,137,25))return 252;
    }
    island->draw();
    if(!interact('p',100,132,25)||island->landing.fruit()!=5||island->landing.heldFruit()!=31)return 253;
    island->draw();island->click({300,139});run(1300);
    island->key('3');run(900);
    if(!interact('p',95,128,27)||!interact('o',115,130,27)||!travel(115,130,6,true)
       ||!travel(266,157,132)||!travel(100,111,6,true)||!travel(300,196,5)||!travel(76,197,2)
       ||!travel(151,148,20))return 254;
    island->draw();
    if(!travel(300-island->screen.camera,50,2)||island->landing.fruit()!=5)return 255;
    run(60);island->click(island->landing.visit.tiny.pos);run(45);
    if(island->location!=lookout::Location::Grove)return 41;
    for(int i=1;i<=5;++i){
        auto& companion=island->landing.visit;
        for(int t=0;t<Visit::climbTicks&&companion.motion==Visit::Climb;++t)run(1);
        offer(0);
        if(companion.fed!=i||island->landing.fruit()!=5-i)return 42;
    }
    if(!travel(25,94,2)||!travel(124,3,4)||!travel(308,132,5)
       ||island->landing.atlas.monkeyRoom!=lookout::Location::East||!travel(231,96,12))return 43;
    island=create(destinations[CrackStart]);
    if(!island)return 113;
    tie(0,31,76);run(50);
    if(island->landing.text.empty())return 114;
    island->skip();run(100);
    if(island->landing.gap.first!=1||island->landing.gap.held!=2)return 115;
    {
        using Optics=lookout::departure::Atlas;
        using isla::Verb;
        constexpr isla::Point glass{238,124},item{170,156};
        auto visible=[&](){
            auto& state=island->landing;
            auto hit=state.atlas.hit(island->location,glass,state.gap);
            return hit&&hit->id==843;
        };
        auto inspect=[&](isla::Point point,Verb verb,const char* key){
            island->draw();
            island->actions.selected=verb;
            island->click(point);
            auto& pages=island->landing.text;
            for(int t=0;t<150&&pages.empty();++t)island->step();
            for(const auto& line:lookout::departure::lines.at(key)){
                if(pages.empty()||pages.current().text!=line||pages.current().voice!=isla::Voice::Player)return false;
                island->draw();
                island->click({10,10});
            }
            return pages.empty();
        };
        // LS 200 de la sala 3. La llegada por proximidad también acepta suelo libre.
        island=create(destinations[FortStart]);
        {
            auto& landing=island->landing;
            auto& atlas=landing.atlas;
            atlas.enter(island->hero,island->location,lookout::Location::West,Optics::Foot,{116,58},landing.visit);
            run(6);
            if(island->location!=lookout::Location::West||atlas.nearFort(island->location,island->hero.pos))return 301;
            island->hero.path.push_back({117,58});
            run(3);
            if(island->location!=lookout::Location::Fort||landing.pending||!island->hero.path.empty())return 301;
            for(int sector:{Optics::Upper,Optics::Sea}){
                atlas.sector=sector;
                if(atlas.nearFort(lookout::Location::West,{119,57}))return 301;
            }
        }
        island=create(destinations[FortStart]);
        if(!island||!visible()||island->landing.atlas.optic!=Optics::Absent)return 301;
        if(!inspect(glass,Verb::Look,"opticLook")||!visible())return 302;
        auto before=saveGame(*island);
        auto take=[&](Optics::Optic result){
            island->actions.selected=Verb::Take;
            island->click(glass);
            for(int t=0;t<150&&island->landing.atlas.optic!=result;++t)island->step();
            if(island->landing.atlas.optic!=result||visible()||island->cabin.page!=6)return false;
            island=lookout::loadGame(saveGame(*island));
            return island&&island->landing.atlas.optic==result&&!visible()&&island->cabin.page==6;
        };
        if(!take(Optics::Spyglass)||!inspect(item,Verb::Look,"opticLook"))return 303;
        if(!inspect(item,Verb::Open,"opticOpen")||island->landing.atlas.optic!=Optics::Lens)return 304;
        if(!inspect(item,Verb::Look,"lensLook"))return 305;
        if(!travel(315,120,3)||!travel(119,59,80)||visible()||island->landing.atlas.optic!=Optics::Lens)return 306;
        island=lookout::loadGame(before);
        if(!island||!inspect(glass,Verb::Open,"opticOpen")||!visible())return 307;
        island=lookout::loadGame(saveGame(*island));
        if(!island||island->landing.atlas.optic!=Optics::GroundLens||!inspect(glass,Verb::Look,"lensLook"))return 308;
        if(!take(Optics::Lens)||!inspect(item,Verb::Look,"lensLook"))return 309;
        // LS 202 se desbloquea con el cañón volcado y el catalejo en la mano,
        // en cualquier orden y sin conceder objetos al jugador.
        for(bool glassFirst:{false,true}){
            island=create(destinations[FortStart]);
            if(glassFirst&&!take(Optics::Spyglass))return 375;
            island->actions.selected=Verb::Push;island->click({202,109});
            auto& at=island->landing.atlas;
            for(int t=0;t<150&&!at.cannonTicks;++t)run(1);
            if(at.cannonTicks!=45||at.spilled())return 375;
            run(44);if(at.spilled()||at.visitor.fortReady)return 375;
            run(1);if(!at.spilled()||!at.visitor.fortReady)return 375;
            if(!glassFirst&&!take(Optics::Spyglass))return 375;
            for(int t=0;t<180&&island->landing.text.empty();++t)run(1);
            if(!island->landing.atlas.visitor.fortDone||island->landing.text.empty()
               ||island->landing.text.current().text!=lookout::departure::lines.at("hermanFort009F").front())return 375;
        }
        island=create(destinations[FortStart]);
        grant(*island,6);run(60);
        if(island->landing.atlas.visitor.delay!=-1)return 375;
        grant(*island,5);run(12);
        island=lookout::loadGame(saveGame(*island));
        if(!island||island->landing.atlas.visitor.delay!=22)return 376;
        run(90);
        if(island->landing.text.empty()||island->landing.text.current().text!=lookout::departure::lines.at("hermanFort009F").front())return 377;
        island->skip();run(24);island->skip();run(2);
        if(island->landing.atlas.visitor.talk.topics()!=std::vector<std::string>{"0486","04EF","0727"})return 378;
        island->key('3');island->skip();run(100);
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.visitor.fortDone||island->landing.atlas.visitor.talk.encounters!=1)return 379;
        if(!travel(315,120,3)||!travel(119,59,80))return 380;
        run(95);
        if(island->landing.text.empty()||island->landing.text.current().text!=lookout::departure::lines.at("hermanFort0244").front())return 381;
        island->skip();run(2);
        if(island->landing.atlas.visitor.talk.topics()!=std::vector<std::string>{"052F","0592","0727"})return 382;
        // SC 154. Cada cuadro dura tres pasos. Las esperas de 60 y 30 duran 33 y 18 pasos.
        using Scope=lookout::departure::Telescope;
        auto scopePhase=[&](Scope::Stage stage,int duration){
            auto& view=island->landing.atlas.telescope;
            auto image=std::make_unique<isla::Screen>(island->screen);
            auto first=std::make_unique<isla::Screen>(*image);
            for(int t=0;t<duration;++t){
                if(view.stage!=stage||view.tick!=t||!island->landing.text.empty())return false;
                island->draw();
                // Aislar el traje 100 para que las aves de fondo no alteren la comparación.
                image->camera=island->screen.camera;
                image->pixels.fill(0);
                view.draw(*image,island->hero);
                if(t%3==0)first->pixels=image->pixels;
                else if(first->pixels!=image->pixels)return false;
                island->step();
            }
            return view.stage!=stage;
        };
        auto aim=[&](bool tilt){
            auto& view=island->landing.atlas.telescope;
            for(int t=0;t<240&&view.stage==Scope::Approach;++t)island->step();
            return scopePhase(Scope::Raise,12*3+33)&&(!tilt||scopePhase(Scope::Tilt,5*3+18))
                &&view.stage==Scope::Observe&&!island->landing.text.empty();
        };
        auto lower=[&](bool tilt){
            island->step();
            return (!tilt||scopePhase(Scope::Level,5*3))&&scopePhase(Scope::Lower,11*3)
                &&!island->landing.atlas.telescope.busy();
        };
        for(auto place:{TerraceStart,SummitStart})for(bool sunk:{false,true}){
            island=create(destinations[place]);
            if(!island)return 310;
            grant(*island,5);
            if(sunk){
                grant(*island,6);
                island=lookout::loadGame(saveGame(*island));
                if(!island||!island->landing.atlas.home.withHerman)return 373;
                if(!inventoryPage(6))return 566;
            }
            auto& view=island->landing.atlas.telescope;
            if(island->cabin.page!=6||island->landing.atlas.optic!=Optics::Spyglass)return 311;
            island->actions.selected=Verb::Use;
            island->click(item);
            if(!view.busy()||!saveGame(*island).empty())return 312;
            auto& pages=island->landing.text;
            if(!aim(place==SummitStart))return 631;
            for(auto& line:lookout::departure::lines.at(sunk?"scopeDebris":"scopeShip")){
                if(pages.empty()||pages.current().text!=line)return 313;
                island->click({40,35});
            }
            if(!lower(place==SummitStart)||!pages.empty()||saveGame(*island).empty())return 314;
            island->click(item,true);
            if(!view.busy())return 315;
            island->skip();
            if(view.busy()||!pages.empty()||!island->hero.path.empty())return 316;
        }
        island=create(destinations[TerraceStart]);
        if(!island||island->landing.atlas.art.angle!=2||island->landing.atlas.art.last!=0)return 317;
        // OC 248 y 249 comparten el punto de llegada, pero invierten Empujar y Tirar.
        constexpr isla::Point leftArt{232,92},rightArt{275,92};
        auto readPages=[&](const char* key){
            auto& text=island->landing.text;
            for(const auto& line:lookout::departure::lines.at(key)){
                if(text.empty()||text.current().text!=line||text.current().voice!=isla::Voice::Player)return false;
                island->draw();
                island->click({10,10});
            }
            return true;
        };
        auto turn=[&](isla::Point side,Verb verb,int angle,int last,const char* reply=nullptr){
            auto& state=island->landing;
            island->draw();
            island->actions.selected=verb;
            island->click(side,verb==Verb::Walk);
            bool moving=false;
            for(int t=0;t<180;++t){
                island->step();
                if(state.atlas.art.busy()){
                    moving=true;
                    if(!saveGame(*island).empty())return false;
                    island->draw();
                }
                if(!state.text.empty()||(!state.busy()&&island->hero.path.empty()))break;
            }
            if(last&&!reply&&!moving)return false;
            if(reply&&!readPages(reply))return false;
            run(20);
            if(state.busy()||state.atlas.art.angle!=angle||state.atlas.art.last!=last)return false;
            island=lookout::loadGame(saveGame(*island));
            return island&&island->landing.atlas.art.angle==angle&&island->landing.atlas.art.last==last;
        };
        if(!turn(leftArt,Verb::Walk,2,0,"terraceArt"))return 318;
        if(!turn(rightArt,Verb::Push,1,-1)||!turn(leftArt,Verb::Walk,1,-1,"terraceLimit"))return 319;
        auto record=saveGame(*island);
        auto marker=record.find(" ART 1 -1");
        if(marker==record.npos)return 329;
        for(auto bad:{" ART 0 -1"," ART 8 1"," ART 1 1"," ART 7 -1"," ART 4 0"," ART 4 2"," ART 1 -1 ART 2 1"}){
            auto malformed=record;
            malformed.replace(marker,9,bad);
            if(lookout::loadGame(malformed))return 330;
        }
        grant(*island,5);
        for(int angle=1;angle<=7;++angle){
            if(angle>1){
                // Tras el primer giro positivo, repetirlo desde la mitad contraria con el secundario.
                if(!turn(angle%2?leftArt:rightArt,angle==2?Verb::Pull:Verb::Walk,angle,1))return 320;
                if(!inventoryPage(6))return 567;
            }
            if(island->cabin.page!=6)return 321;
            auto intact=saveGame(*island);
            for(bool sunk:{false,true}){
                if(sunk)grant(*island,6);
                island->click(item,true);
                auto& state=island->landing;
                if(!state.atlas.telescope.busy()||state.atlas.telescope.angle!=angle)return 322;
                const bool tilt=angle>=3&&angle<=5;
                if(!aim(tilt))return 632;
                constexpr const char* descriptions[]={"scopeOcean","scopeShip","scopeShipLeft","scopeTree",
                                                      "scopeJungleTree","scopeJungle","scopeLookout"};
                if(!readPages(sunk&&angle==2?"scopeDebris":sunk&&angle==3?"scopeDebrisLeft":descriptions[angle-1]))return 323;
                if(angle==1&&!readPages(sunk?"scopeDebrisRight":"scopeShipRight"))return 324;
                if(angle==3&&!readPages("scopeTreeRight"))return 325;
                if(!state.text.empty())return 326;
                if(!lower(tilt)||state.busy()||state.atlas.art.angle!=angle)return 327;
            }
            island=lookout::loadGame(intact);
            if(!island)return 374;
        }
        if(!turn(leftArt,Verb::Push,7,1,"terraceLimit")||!turn(leftArt,Verb::Pull,6,-1)
           ||!turn(rightArt,Verb::Walk,5,-1))return 328;
    }
    island=create(destinations[JungleStart]);
    if(!travel(28,27,3)||!travel(119,59,80)||!interact('p',146,127,80)
       ||island->landing.gap.held!=2||!travel(315,120,3)||!travel(316,161,2))return 118;
    if(!travel(124,3,4)||!travel(221,157,40))return 119;
    island->click({81,132},true);
    for(int t=0;t<2000&&!island->landing.atlas.visitor.talk.active;++t)island->step();
    if(island->landing.atlas.notes!=4||island->landing.text.empty()||
       island->landing.text.current().text!=lookout::departure::lines.at("herman00D7").front())return 365;
    island->skip();island->key('1');island->skip();run(150);
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.atlas.visitor.pondSeen||island->landing.atlas.visitor.talk.encounters!=1)return 366;
    if(!travel(156,139,4)||!travel(308,132,5)
       ||!travel(14,167,4)||!travel(132,196,2))return 119;
    if(!travel(121,3,4)||!travel(116,131,15)||!travel(116,124,15,true)
       ||!island->landing.atlas.water.identified||!travel(117,131,15,true)
       ||island->landing.atlas.notes!=20||!travel(162,139,4)||!travel(221,157,40))return 120;
    // LF 40. OC 583 llama a SC 3 sin la orden 79 del cadáver 572.
    // La cuerda alta acepta la marcha a (198,121), pero no se recoge.
    {
        auto feet=island->hero.pos;
        for(char key:{'t','g'}){
            island->key(key);island->click({207,45});run(3);
            auto panel=island->islandActions();
            auto& pond=island->landing;
            auto rope=pond.atlas.hit(island->location,{207,45},pond.gap);
            if(!rope||rope->id!=583||pond.busy()||island->hero.pos!=feet||!island->hero.path.empty())return 121;
            if(panel.title(rope)!=(key=='t'?U"Hablar a":U"Dar cuerda a"))return 121;
        }
        island->click({192,24});
        if(island->landing.selectedItem!=583||island->landing.pending)return 121;
        island->key('l');
        if(island->actions.selected!=isla::Verb::Look||island->landing.selectedItem)return 121;
    }
    struct RopeOrder {char key;const char* reply;int steps;};
    for(auto [key,reply,steps]:{RopeOrder{'p',"other",66},{'l',"look",78},{'o',"open",63},
                               {'s',"move",57},{'y',"move",57},{'c',"other",66},{'u',"other",66},
                               {'n',"other",66},{'f',"other",66},{'w',"",0}}){
        island->key(key);island->click({207,45});
        auto& pond=island->landing;
        if(pond.pending!=583)return 121;
        for(int t=0;t<200&&pond.pending;++t)island->step();
        if(pond.controlsBusy()||island->hero.pos!=isla::Point{198,121}||pond.gap.held!=2)return 121;
        if(*reply){
            if(pond.text.remainingPages()!=1||pond.text.current().voice!=isla::Voice::Player||
               pond.text.current().text!=lookout::replies::lines.at(reply).front()||
               pond.text.current().duration!=steps)return 121;
            run(steps);
        }
        if(!pond.text.empty())return 121;
    }
    island=lookout::loadGame(saveGame(*island));
    if(!island||island->landing.gap.held!=2||island->hero.pos!=isla::Point{198,121})return 121;
    {
        auto offer=lookout::loadGame(saveGame(*island));
        if(!offer)return 121;
        auto& pond=offer->landing;
        auto& visitor=pond.atlas.visitor;
        visitor.phase=lookout::departure::HermanVisit::Remain;
        visitor.pos={150,130};visitor.delay=visitor.stayDelay;
        offer->key('g');offer->click({207,45});offer->click({150,102});
        if(pond.pending!=583||pond.order!=isla::Verb::Take||pond.selectedItem||pond.hermanItem)return 121;
        for(int i=0;i<100&&pond.pending;++i)offer->step();
        if(pond.text.empty()||pond.text.current().text!=lookout::replies::lines.at("other").front()||
           pond.gap.held!=2||pond.giftTicks||pond.controlsBusy())return 121;
    }
    island->key('t');
    if(!travel(192,24,40)||island->landing.atlas.water.talks!=1)return 122;
    grant(*island,4);
    if(!island->landing.atlas.water.flowing||island->landing.gap.held!=2)return 123;
    auto wet=saveGame(*island);
    if(!lookout::loadGame(wet)||lookout::loadGame(wet+" extra"))return 124;
    auto legacy=wet.substr(0,wet.find(" RIVER "));
    if(lookout::loadGame(legacy))return 125;
    if(!interact('p',178,132,40)||island->landing.gap.held!=3)return 126;
    if(!travel(110,139,4)||!travel(116,131,15)||!travel(164,139,4)
        ||!travel(221,157,40)||!island->landing.atlas.water.flowing)return 127;
    auto remaining=island->landing.atlas.hit(island->location,{178,132},island->landing.gap);
    if(!remaining||remaining->id!=575)return 128;
    remaining=island->landing.atlas.hit(island->location,{178,127},island->landing.gap);
    if(!remaining||remaining->id!=584)return 128;
    // Cima, LS 200 y 203. El ángulo del artefacto decide dónde cae la roca.
    for(int angle:{2,4}){
        using Bunch=lookout::departure::Landing::Bunch;
        auto summit=create(destinations[SummitStart]);
        if(!summit)return 576;
        summit->landing.atlas.visitor.summitSeen=true;
        if(angle==4&&!summit->landing.atlas.art.restore(4,1))return 577;
        if(angle==2)summit->landing.atlas.notes=lookout::departure::Atlas::firstMemo;
        auto reload=[&](){
            auto saved=saveGame(*summit);
            summit=lookout::loadGame(saved);
            return summit&&summit->location==lookout::Location::Summit&&saveGame(*summit)==saved
                &&summit->landing.atlas.art.angle==angle&&!summit->landing.atlas.shot.busy();
        };
        auto act=[&](int id,isla::Verb verb,const char* key){
            auto& state=summit->landing;
            auto& atlas=state.atlas;
            isla::Point point=id==123?isla::Point{210,98}:isla::Point{277,105};
            auto hit=atlas.hit(summit->location,point,state.gap);
            if(!hit||hit->id!=id)return false;
            summit->draw();
            summit->actions.selected=verb;
            summit->click({point.x-summit->screen.camera,point.y});
            bool animated=false;
            size_t line=0;
            const auto& expected=lookout::departure::lines.at(key);
            for(int i=0;i<1200;++i){
                summit->step();
                if(atlas.visitor.busy())return false;
                if(atlas.shot.busy()&&!animated){
                    if(!saveGame(*summit).empty())return false;
                    animated=true;
                }
                if(i%5==0)summit->draw();
                if(!state.text.empty()){
                    if(line>=expected.size()||state.text.current().text!=expected[line])return false;
                    ++line;
                    state.text.advance();
                }else if(animated&&!atlas.shot.busy()&&line==expected.size())return true;
            }
            return false;
        };
        auto result=[&](){
            return summit->landing.atlas.home.withHerman==(angle==2)
                &&summit->landing.bunch==(angle==4?Bunch::OnSand:Bunch::OnPalm)
                &&summit->landing.fruit()==0;
        };
        if(!reload()||summit->landing.atlas.shot.used||summit->landing.atlas.shot.placed
           ||summit->landing.atlas.shot.rock!=123)return 578;
        if(!act(123,isla::Verb::Push,angle==2?"shotShip":"shotTree"))return 579;
        if(!result()||!reload()||!result()||!summit->landing.atlas.shot.used
           ||summit->landing.atlas.shot.placed||summit->landing.atlas.shot.rock)return 580;
        auto empty=summit->landing.atlas.hit(summit->location,{210,98},summit->landing.gap);
        if(empty&&empty->id==123)return 585;
        auto record=saveGame(*summit);
        auto marker=record.find(" SHOT 1 0 0");
        if(marker==record.npos)return 586;
        for(auto invalid:{" SHOT 0 1 123"," SHOT 0 0 0"," SHOT 1 0 124"," SHOT 1 1 126"}){
            auto bad=record;
            bad.replace(marker,11,invalid);
            if(lookout::loadGame(bad))return 587;
        }
        if(!act(127,isla::Verb::Take,"shotPlace"))return 581;
        int rock=summit->landing.atlas.shot.rock;
        if(rock<123||rock>125||!reload()||!result()||!summit->landing.atlas.shot.used
           ||!summit->landing.atlas.shot.placed||summit->landing.atlas.shot.rock!=rock)return 582;
        if(angle==4){
            if(!act(123,isla::Verb::Push,"shotAgain"))return 583;
            if(!result()||!reload()||!result()||!summit->landing.atlas.shot.used
               ||!summit->landing.atlas.shot.placed||summit->landing.atlas.shot.rock)return 584;
        }
        // EN y LS 202 de la terraza cambian el memo tras el disparo.
        auto& landing=summit->landing;
        auto& atlas=landing.atlas;
        atlas.enter(summit->hero,summit->location,lookout::Location::Terrace,atlas.Foot,{220,124},landing.visit);
        auto note=[&](){
            auto hit=atlas.hit(summit->location,{225,114},landing.gap);
            return hit&&hit->id==291;
        };
        auto& pages=landing.text;
        const auto& warning=lookout::departure::lines.at("memo1");
        using Reader=lookout::departure::Atlas::ReadMemo;
        auto verify=[&](isla::Dialogue& text){
            for(int i:{0,1,angle==2?2:3,4}){
                if(!Reader::active(text)||text.current().text!=warning.at(i)||
                   Reader::actor(text,{}).pose!=4||Reader::face(text)!=lookout::Right)return false;
                text.advance();
            }
            if(!Reader::active(text)||Reader::actor(text,{}).pose!=7||text.current().duration!=33)return false;
            text.advance();
            return text.empty();
        };
        if(!note())return 584;
        landing.order=isla::Verb::Look;landing.pending=291;landing.finish(summit->hero,summit->location);
        if(angle==4){
            if(pages.empty()||pages.current().text!=lookout::departure::lines.at("memoFirst").front())return 584;
            pages.advance();
        }
        if(!verify(pages)||note()||atlas.title()!=(angle==2?U"memos":U"memo"))return 584;
        summit->step();
        auto readAgain=lookout::loadGame(saveGame(*summit));
        if(!readAgain||readAgain->landing.atlas.memoOnTerrace())return 584;
        // Leer cuando aún no había fruta fija el bit 538 incluso si cae más tarde.
        readAgain->landing.dropFruit();
        auto& after=readAgain->landing;
        after.atlas.reread(after.text);
        if(!Reader::active(after.text)||Reader::actor(after.text,{}).pose!=6||after.text.current().duration!=33)return 584;
        after.text.advance();
        if(angle==2)for(const auto& line:lookout::departure::lines.at("memo0")){
            if(after.text.empty()||after.text.current().text!=line)return 584;
            after.text.advance();
        }
        if(!verify(after.text))return 584;
        after.atlas.notes=127|atlas.secondMemo;
        if(after.atlas.title()!=U"demasiados memos")return 584;
    }
    island=create(destinations[JungleStart]);
    if(!travel(121,3,4)||!travel(116,131,15))return 129;
    island->draw();island->key('u');
    if(!travel(125-island->screen.camera,40,16)||!travel(225,114,16,true)
        ||island->landing.atlas.notes!=32||!travel(269,45,11))return 130;
    island->draw();
    island->click({292,135});
    auto& visitor=island->landing.atlas.visitor;
    for(int t=0;t<350&&!visitor.talk.active;++t)run(1);
    if(!visitor.summitSeen||!visitor.talk.active||!saveGame(*island).empty())return 361;
    island->skip();
    if(visitor.talk.options().size()!=3)return 362;
    island->key('3');island->skip();
    for(int t=0;t<300&&visitor.busy();++t)run(1);
    if(visitor.busy()||visitor.talk.encounters!=1)return 363;
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.atlas.visitor.summitSeen)return 364;
    island->draw();
    island->click({344-island->screen.camera,121});
    bool sawWindow=false,sawFall=false;
    for(int t=0;t<560;++t){
        island->step();
        auto& peak=island->landing.atlas.peak;
        if(peak.frame==109){
            island->draw();
            sawWindow=true;
            if(!saveGame(*island).empty())return 131;
            island->click({80,100});
        }
        if(peak.frame==108)sawFall=peak.position(island->hero.pos).y==241;
    }
    auto summitSave=saveGame(*island);
    if(summitSave.empty()||lookout::loadGame(summitSave.substr(0,summitSave.find(" PEAK "))))return 135;
    if(!sawWindow||!sawFall||!island->landing.atlas.peak.broken||island->hero.pos!=lookout::Point{313,121})return 132;
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.atlas.peak.broken)return 133;
    island->draw();island->click({15,132});run(180);
    if(!travel(90-island->screen.camera,140,16)||!travel(260,138,15))return 134;
    using Tribe=lookout::departure::VillageVisit;
    // LF 27, LS 200. La devolución precede al gesto de atravesar el agujero.
    {
        using namespace lookout::departure;
        using L=lookout::Location;
        const auto stand=nearest(hut::scene.map,hut::approach321).point;
        const auto opening=nearest(hut::scene.map,hut::approach316).point;
        auto prompt=[&](isla::Point point,const char* key,int line){
            island->draw();
            island->click(point);
            auto& text=island->landing.text;
            for(int t=0;t<150&&text.empty();++t)island->step();
            return text.remainingPages()==1&&text.current().text==lines.at(key).at(line)
                &&text.current().voice==isla::Voice::Player&&saveGame(*island).empty();
        };
        auto locked=[&]{
            auto path=island->hero.path;
            island->key('l');
            island->click({230,110});
            return island->location==L::Hut&&island->hero.path==path&&!island->landing.pending
                &&island->actions.selected==isla::Verb::Walk&&saveGame(*island).empty();
        };
        for(bool skip:{false,true}){
            island=create(destinations[EscapeStart]);
            if(!island)return 719;
            island->landing.atlas.tribe.escaped=skip;
            island->key('l');
            if(!prompt({185,110},"hutBones",0))return 720;
            island->click({20,20});
            island->key('p');
            if(!travel(130,105,27)||!island->landing.atlas.tribe.picker)return 721;
            auto& tribe=island->landing.atlas.tribe;
            if(!prompt({115,130},"hutTooBig",0)||!tribe.picker||island->hero.pos!=opening)return 722;
            if(skip){
                island->skip();
                if(tribe.picker||island->location!=L::Hut||!island->landing.text.empty())return 723;
            }else{
                island->click({20,20});
                for(int t=0;t<100&&island->hero.pos!=stand;++t){
                    if(!tribe.picker||!locked())return 724;
                    island->step();
                }
                if(island->hero.pos!=stand||island->hero.facing!=isla::Back)return 725;
                for(int t=0;t<3;++t){
                    if(!tribe.picker||island->hero.pos!=stand||!locked())return 726;
                    island->step();
                }
                if(tribe.picker)return 727;
            }
            for(int t=0;t<100&&island->hero.pose!=11;++t){
                if(tribe.picker||!locked())return 728;
                island->step();
            }
            for(int t=0;t<6;++t){
                if(island->hero.pose!=11||island->hero.pos!=opening||!locked())return 729;
                island->step();
            }
            if(island->location!=(skip?L::North:L::Village)||tribe.picker||!tribe.escaped)return 730;
            if(!skip&&(tribe.phase!=Tribe::Escape||!saveGame(*island).empty()))return 731;
            for(int t=0;t<700&&tribe.busy();++t)island->step();
            if(island->location!=L::North||!lookout::loadGame(saveGame(*island)))return 732;
        }
        island=create(destinations[PickerStart]);
        if(!island)return 733;
        island->key('l');
        if(!prompt({185,110},"hutBones",1))return 733;
        island->click({20,20});
        island->key('p');
        if(!travel(130,105,27)||!island->landing.atlas.tribe.picker)return 734;
        for(bool closed:{false,true}){
            if(closed&&!travel(230,110,27,true))return 735;
            if(!prompt({115,130},"hutBoard",4))return 736;
            island->click({20,20});
            run(20);
            auto& tribe=island->landing.atlas.tribe;
            if(island->location!=L::Hut||tribe.hutClosed!=closed||!tribe.picker||tribe.busy())return 737;
            if(!lookout::loadGame(saveGame(*island)))return 738;
        }
    }
    {
        Tribe village;
        isla::Dialogue speech;
        village.intro(speech);
        // LS 202, 0094–0219. El octavo turno deja dos ciclos en silencio.
        int line=0;
        constexpr int durations[]={135,147,57,45,114,63,84,117,6,93};
        for(int speaker:{5,4,0,5,5,4,4,5,-1,5}){
            if(speech.empty())return 238;
            if(speaker<0){
                if(!speech.current().text.empty())return 238;
            }else if(speech.current().pose!=speaker||
                speech.current().voice!=(speaker?isla::Voice::Other:isla::Voice::Player))return 238;
            int ticks=durations[line++];
            if(speech.current().duration!=ticks)return 239;
            for(int t=0;t<ticks;++t)speech.step();
        }
        if(!speech.empty())return 240;
        village.exchange(speech);
        if(speech.empty()||speech.current().pose!=7)return 241;
    }
    {
        island=create(destinations[VillageStart]);
        auto inspect=[&](int x,int y,bool look,const std::string& phrase){
            island->draw();
            if(look)island->key('l');
            island->click({x-island->screen.camera,y});
            auto& d=island->landing.text;
            for(int t=0;t<200&&d.empty();++t)run(1);
            if(d.empty()||d.current().text!=lookout::departure::lines.at(phrase).front())return false;
            if(!saveGame(*island).empty())return false;
            d.advance();return true;
        };
        if(!inspect(390,40,true,"hutDistant")||!island->landing.text.empty())return 44;
        if(!inspect(486,90,true,"hutEmpty1")||!inspect(486,90,true,"hutAgain")
           ||!inspect(486,90,false,"hutKnown")||!inspect(450,93,false,"hutEmpty2"))return 45;
        auto saved=saveGame(*island);
        auto at=saved.find(" HUTS 24 ");
        if(at==std::string::npos||lookout::loadGame(std::string(saved).replace(at,8," HUTS 32")))return 46;
        auto oldHuts=lookout::loadGame(std::string(saved).erase(at,8));
        if(!oldHuts||oldHuts->landing.atlas.tribe.inspected.any())return 47;
        island=lookout::loadGame(saved);
        if(!island||!inspect(486,90,true,"hutAgain")||!inspect(390,40,true,"hutDistant"))return 48;
        auto& d=island->landing.text;
        if(d.empty()||d.current().text!=lookout::departure::lines.at("hutProbably").front()||
           island->hero.facing!=lookout::Back)return 49;
        run(1);if(island->hero.facing!=lookout::Left)return 49;
        run(2);if(island->hero.facing!=lookout::Front)return 49;
        d.advance();
        if(!inspect(370,93,true,"hutEmpty3")||!inspect(344,93,true,"hutEmpty4")
           ||!inspect(279,93,true,"hutEmpty5")||!island->landing.atlas.tribe.inspected.all())return 50;
        island=create(destinations[HermanStart]);island->key('l');
        if(!inspect(520,115,false,"hermanMuttering")||island->landing.atlas.tribe.busy())return 51;
        island=create(destinations[BowlStart]);
        auto& t=island->landing.atlas.tribe;
        t.encounters=3;
        if(t.reinforced())return 52;
        t.encounters=4;
        if(!t.reinforced()||Tribe::doorFrame(32)!=964||Tribe::doorFrame(33)!=965||Tribe::doorFrame(66)!=964)return 53;
        auto frame=[&](int tick){
            t.doorTicks=tick;island->draw();
            std::vector<unsigned> pixels;
            for(int y=96;y<112;++y)for(int x=160;x<192;++x)pixels.push_back(island->screen.pixels[y*320+x]);
            return pixels;
        };
        if(frame(0)==frame(33)||frame(0)!=frame(66))return 54;
        // La cuarta captura exige haber cogido las dos piezas del cuenco.
        t.picked=true;island->landing.visit.extra=2;
        t.doorTicks=65;
        auto clockData=saveGame(*island);
        auto stamp=clockData.find(" DOORCLOCK 65");
        auto loadedDoor=lookout::loadGame(clockData);
        if(!loadedDoor||stamp==std::string::npos||loadedDoor->landing.atlas.tribe.doorTicks!=65)return 54;
        loadedDoor->step();
        if(loadedDoor->landing.atlas.tribe.doorTicks!=0||
           lookout::loadGame(std::string(clockData).replace(stamp,13," DOORCLOCK 66")))return 54;
        auto oldDoor=lookout::loadGame(std::string(clockData).erase(stamp,13));
        if(!oldDoor||oldDoor->landing.atlas.tribe.doorTicks!=0)return 54;
        t.accepted=true;
        if(t.reinforced()||frame(0)!=frame(33))return 55;
    }
    {
        using L=lookout::Location;
        using isla::Verb;
        auto door=[&](int id,Verb verb){
            auto& state=island->landing;
            state.atlas.tribe.interact(id,verb,island->hero,island->location,state.text,state.visit);
            state.text.clear();
        };
        island=create(destinations[BowlStart]);
        for(auto verb:{Verb::Open,Verb::Use,Verb::Walk}){
            door(303,verb);
            if(island->location!=L::Village||island->landing.atlas.tribe.accepted)return 399;
        }
        island=create(destinations[PickerStart]);
        if(island->location!=L::Hut||!island->landing.atlas.tribe.accepted||island->landing.atlas.tribe.hutClosed)return 400;
        // Las dos caras de la puerta comparten el estado incluso tras cargar.
        for(int id:{314,303}){
            auto from=id==314?L::Hut:L::Village;
            auto to=id==314?L::Village:L::Hut;
            if(island->landing.atlas.tribe.prefer(id)!=Verb::Close)return 408;
            door(id,Verb::Push);
            if(island->landing.atlas.tribe.hutClosed!=(id==303))return 410;
            door(id,Verb::Pull);
            if(island->landing.atlas.tribe.hutClosed)return 411;
            door(id,Verb::Use);
            if(island->landing.atlas.tribe.prefer(id)!=Verb::Open)return 409;
            if(island->location!=from||!island->landing.atlas.tribe.hutClosed)return 401;
            door(id,Verb::Walk);
            if(island->location!=from||!island->landing.atlas.tribe.hutClosed)return 402;
            island=lookout::loadGame(saveGame(*island));
            if(!island||island->location!=from||!island->landing.atlas.tribe.hutClosed)return 403;
            door(id,Verb::Use);
            if(island->location!=from||island->landing.atlas.tribe.hutClosed)return 404;
            door(id,Verb::Close);
            if(island->location!=from||!island->landing.atlas.tribe.hutClosed)return 405;
            door(id,Verb::Open);
            if(island->location!=from||island->landing.atlas.tribe.hutClosed)return 406;
            door(id,Verb::Walk);
            if(island->location!=to||island->landing.atlas.tribe.hutClosed)return 407;
        }
    }
    island=create(destinations[NorthStart]);
    if(!travel(116,51,25))return 137;
    island=create(destinations[BowlStart]);
    island->draw();
    if(!interact('p',100,132,25)||island->landing.fruit()!=3||!island->landing.atlas.tribe.picked)return 138;
    island->draw();island->click({300,139});run(1200);
    if(island->landing.atlas.tribe.phase!=Tribe::Choose||!saveGame(*island).empty())return 139;
    island->key('3');run(900);
    if(island->location!=lookout::Location::Hut||island->landing.fruit()!=3)return 140;
    if(!interact('p',95,128,27)||!island->landing.atlas.tribe.skull)return 141;
    island->key('p');
    if(!travel(130,105,27)||!island->landing.atlas.tribe.picker)return 142;
    if(!interact('o',115,130,27)||!island->landing.atlas.tribe.hole)return 143;
    if(!travel(115,130,6,true)||!island->landing.atlas.tribe.escaped
        ||island->landing.atlas.tribe.picker||island->landing.fruit()!=3)return 144;
    for(char digit:{'1','2','4'}){
        island=create(destinations[CaughtStart]);run(1300);
        if(island->landing.atlas.tribe.phase!=Tribe::Choose)return 145;
        island->key(digit);run(3000);
        if(digit=='4'){
            auto& stage=island->landing.atlas.tribe;
            if(stage.phase!=Tribe::Choose||!stage.visitorActive()||stage.options().size()!=4)return 146;
            island->key('4');run(3000);
            if(stage.visitorActive()||stage.canDistract())return 146;
        }
        if(island->location!=lookout::Location::Hut)return 146;
    }
    island=create(destinations[CaughtStart]);
    grant(*island,5);
    run(1300);island->key('1');
    for(int i=0;i<2000&&!island->landing.atlas.tribe.offering();++i)run(1);
    auto& gift=island->landing.atlas.tribe;
    if(!gift.offering()||!gift.idol||island->cabin.page!=3)return 147;
    if(!inventoryPage(0))return 568;
    island->key('g');island->click({165,156});island->draw();
    island->click({445-island->screen.camera,116});
    if(island->landing.text.empty()||island->landing.fruit()!=3||gift.accepted)return 148;
    while(!island->landing.text.empty())island->step();
    if(!inventoryPage(3))return 569;
    island->key('g');island->click({165,174});island->draw();
    island->click({445-island->screen.camera,116});run(1800);
    if(!gift.accepted||gift.idol||gift.busy()||island->location!=lookout::Location::Village)return 149;
    auto restoredGift=lookout::loadGame(saveGame(*island));
    if(!restoredGift||!restoredGift->landing.atlas.tribe.accepted)return 150;
    island->click({1,135});run(150);
    if(!travel(181-island->screen.camera,110,27))return 151;
    island->key('p');
    if(!travel(130,105,27)||!island->landing.atlas.tribe.picker||!travel(230,110,25)||!island->landing.atlas.tribe.picker)return 152;
    auto outside=lookout::loadGame(saveGame(*island));
    if(!outside||!outside->landing.atlas.tribe.picker)return 153;
    island=create(destinations[AloneStart]);island->draw();
    run(2);
    auto beforeHead=saveGame(*island);
    island=lookout::loadGame(beforeHead);
    if(!island||!island->landing.atlas.visitor.nearHead)return 367;
    // LS 209 espera al centro de cámara, aunque el protagonista ya haya pasado de x=684.
    island->draw();island->click({230,134});run(110);
    if(island->hero.pos.x<684||island->screen.camera!=464||island->landing.atlas.visitor.plazaSeen)return 368;
    island->draw();island->click({315,129});run(110);
    if(!island->landing.atlas.visitor.talk.active||!saveGame(*island).empty())return 368;
    island->skip();island->key('3');island->skip();run(120);
    island=lookout::loadGame(saveGame(*island));
    if(!island||!island->landing.atlas.visitor.plazaSeen||island->landing.atlas.visitor.talk.encounters!=1)return 369;
    run(60);if(island->landing.atlas.visitor.busy())return 370;
    island=create(destinations[AloneStart]);island->draw();
    if(!interact('y',660-island->screen.camera,55,12)||!island->landing.atlas.gate.held
       ||island->hero.pos!=isla::Point{676,111})return 154;
    if(!travel(204,132,12)||island->landing.atlas.gate.held||island->landing.atlas.gate.latched)return 155;
    island=create(destinations[EastStart]);island->draw();
    if(!travel(231,96,12)||island->screen.camera!=0)return 156;
    {
        auto& gate=island->landing.atlas.gate;
        // Al terminar los siete ciclos de marcha queda un ciclo para el mono.
        if(gate.arrival!=3||!island->landing.atlas.visitor.plazaSeen)return 231;
        auto original=gate.ape.pos;
        run(1);
        auto saved=saveGame(*island);
        auto copy=lookout::loadGame(saved);
        if(!copy||copy->landing.atlas.gate.arrival!=2||copy->landing.atlas.gate.ape.pos!=original)return 232;
        auto at=saved.find(" COMPANION 2 ");
        if(at==std::string::npos||lookout::loadGame(std::string(saved).replace(at+11,1,"25")))return 233;
        run(2);
        if(gate.arrival||gate.ape.pos!=original)return 234;
    }
    for(int n=0;n<5&&island->hero.pos.x<550;++n){
        island->draw();if(!travel(315,129,12))return 157;
    }
    island->draw();
    if(!interact('y',660-island->screen.camera,55,12)||!island->landing.atlas.gate.held)return 158;
    if(!travel(204,132,12)||!island->landing.atlas.gate.latched)return 159;
    island->draw();
    for(int n=0;n<6&&island->screen.camera+319<810;++n){
        if(!travel(315,129,12))return 160;
        island->draw();
    }
    if(island->screen.camera+319<810||!travel(810-island->screen.camera,52,69)
       ||island->hero.facing!=isla::Right||island->music()!=&lookout::jungleMusic)return 160;
    island->draw();
    if(!interact('p',216-island->screen.camera,112,69)||!island->landing.atlas.tribe.idol)return 161;
    island->draw();
    if(!travel(1,134,69))return 162;
    island->draw();
    if(!travel(6,130,12))return 163;
    for(int n=0;n<6&&island->location==lookout::Location::Plaza;++n){
        island->draw();int room=island->screen.camera<175?5:12;
        if(!travel(2,129,room))return 164;
    }
    if(island->location!=lookout::Location::East||!island->landing.atlas.tribe.idol)return 165;
    // Sin saltar ni añadir objetos desde la recogida, volver en barca al poblado.
    if(!travel(128,117,131)||!travel(111,115,5,true)||!island->landing.gap.rowing
       ||!travel(61,3,6)||!travel(266,157,132)||!travel(100,40,6,true)||island->landing.gap.rowing
       ||!travel(116,51,25))return 166;
    for(int n=0;n<3&&!island->landing.atlas.tribe.west;++n){
        island->draw();if(!travel(8,137,25))return 167;
    }
    island->draw();island->click({301,139});run(1300);
    if(island->landing.atlas.tribe.phase!=Tribe::Choose)return 168;
    island->key('1');
    for(int i=0;i<2000&&!island->landing.atlas.tribe.offering();++i)island->step();
    if(!island->landing.atlas.tribe.offering())return 169;
    if(!inventoryPage(3))return 570;
    island->key('g');island->click({165,174});island->draw();
    island->click({445-island->screen.camera,116});run(1800);
    if(!island->landing.atlas.tribe.accepted||island->landing.atlas.tribe.idol)return 170;
    island->click({1,135});run(150);
    if(!travel(181-island->screen.camera,110,27))return 171;
    island->key('p');
    if(!travel(130,105,27)||!travel(230,110,25))return 172;
    island->draw();island->click({307,136});run(90);
    island->click({310,135});run(90);
    island->click({521-island->screen.camera,119},true);run(100);
    if(island->landing.atlas.tribe.phase!=Tribe::HermanTalk)return 173;
    island->key('2');run(200);
    if(!island->landing.atlas.tribe.picker)return 174;
    island->key('g');
    if(!inventoryPage(3))return 571;
    island->click({166,165});
    if(!travel(521-island->screen.camera,110,25)||!island->landing.atlas.tribe.key||island->landing.atlas.tribe.picker)return 175;
    island=create(destinations[HermanStart]);island->draw();
    island->click({521-island->screen.camera,115});run(120);
    island->key('1');run(1100);
    if(!island->landing.atlas.tribe.key||island->landing.atlas.tribe.picker)return 176;
    // LF 25. La posición de Herman es fija pero la cámara depende de la
    // marcha anterior. Dar conserva la franja, incluso durante su salida.
    for(int camera:{280,288,312}){
        island=create(destinations[HermanStart]);
        island->hero.pos={camera+163,136};
        island->hero.facing=isla::Right;
        island->screen.camera=camera;
        island->draw();
        if(!inventoryPage(3))return 571;
        island->key('g');
        island->click({166,165});
        if(island->landing.selectedItem!=321)return 272;
        island->click({521-camera,110});
        auto& tribe=island->landing.atlas.tribe;
        for(int i=0;i<1800&&(!tribe.key||tribe.busy());i+=3){
            run(3);
            if(island->screen.camera!=camera)return 273;
        }
        if(!tribe.key||tribe.picker||tribe.busy()||
           island->hero.pos!=isla::Point{477,140}||island->hero.facing!=isla::Right)return 274;
    }
    island=create(destinations[EarStart]);island->draw();
    island->key('u');island->click({165,182});
    if(island->landing.selectedItem!=277)return 177;
    {
        using namespace lookout::departure;
        auto& gate=island->landing.atlas.gate;
        island->click({366-island->screen.camera,58});
        for(int i=0;i<200&&gate.phase!=PlazaGate::Ear;++i)island->step();
        // Pistas frontales 26, 30, 34, 38, 42 y 46 del traje 78.
        constexpr int lift[]={0,1,2,3,4,4,5,6,6,7,7,8,9,9,10,11,12,12,13,14,15,15,16,17,18,19,
                              19,20,21,22,22,23,23,23,24,25,25,26,27};
        constexpr int turn[]={28,28,29,29,27,27};
        auto model=std::make_unique<isla::Screen>(island->screen);
        for(int t=0;t<261;++t){
            if(!gate.busy()||gate.opened||!island->landing.atlas.tribe.key)return 612;
            island->draw();
            if(t<225){
                if(gate.phase!=PlazaGate::Ear||island->hero.facing!=isla::Front)return 613;
                int cycle=t/3;
                int body=cycle<39?lift[cycle]:cycle<60?turn[(cycle-39)%6]:cycle<63?27:30;
                int head=cycle<63?-1:std::clamp(31+cycle-64,31,35);
                auto& room=sanctuary::scene;
                model->camera=88;model->palette=room.colors;model->mask=room.mask;
                model->background(room.background,0);
                for(int cell:{body,head})if(cell>=0)
                    model->draw(earKey.atlas,earKey.cells.at(cell),island->hero.pos,false,255,0,1);
                for(int y=44;y<105;++y)for(int x=232;x<310;++x)
                    if(model->pixels[y*320+x]!=island->screen.pixels[y*320+x]){
                        std::printf("Oreja paso %d en %d,%d\n",t,x,y);return 614;
                    }
            }else{
                if(gate.phase!=PlazaGate::Mouth||island->location!=lookout::Location::Plaza||
                   island->hero.facing!=isla::Left||gate.mouthTile()!=(t<243?0:151+(t-243)/3))return 615;
            }
            island->step();
        }
        if(gate.busy()||!gate.opened||gate.mouthTile()!=156)return 616;
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.gate.opened)return 178;
    }
    island->draw();
    if(!travel(810-island->screen.camera,51,65)||island->music()!=&lookout::mysteryMusic)return 179;
    island->draw();
    if(island->hero.pos!=isla::Point{67,97}||island->hero.facing!=isla::Front)return 179;
    if(!travel(310,118,65)||!island->landing.atlas.gate.mushrooms||island->screen.camera!=136||
       island->hero.pos!=isla::Point{300,120}||island->hero.facing!=isla::Front)return 180;
    island->draw();
    if(!travel(1,100,65))return 181;
    // La cámara continúa tras los pies. Solo entonces X=64 es la escalera.
    for(int i=0;i<300&&island->screen.camera;++i)island->step();
    if(island->screen.camera)return 181;
    island->draw();
    if(!travel(64,20,12)||!island->landing.atlas.gate.opened||island->music()!=&lookout::jungleMusic)return 182;
    using Favor=lookout::departure::VillageFavor;
    for(int path=0;path<4;++path){
        island=create(destinations[GuideStart]);
        island->landing.atlas.home.withHerman=path%2;
        grant(*island,5);run(65);
        auto& t=island->landing.atlas.tribe;
        auto& d=island->landing.text;
        if(t.choosing()||!d.empty())return 821;
        run(1);
        if(!t.choosing()||d.empty())return 211;
        island->key('1');
        if(t.favor.topic!=Favor::Opening)return 212;
        auto answer=[&](int n){
            d.clear();island->step();island->draw();
            if(n<1||n>int(t.options().size()))return false;
            island->key('0'+n);
            return !d.empty();
        };
        if(!answer(1)||t.options().size()!=4||t.favor.shipLost!=bool(path%2))return 213;
        if(!answer(2)||!answer(2)||t.options().size()!=2)return 214;
        if(path==0){
            if(!answer(2))return 215;
            d.clear();run(2);
            if(t.phase!=Tribe::Withdraw||!saveGame(*island).empty())return 215;
            auto middle=t.hostPosition(1);
            run(25);
            if(t.phase!=Tribe::Withdraw||t.hostPosition(1).x>=middle.x)return 215;
            while(t.clock<74&&t.phase==Tribe::Withdraw)run(1);
            if(t.phase!=Tribe::Withdraw)return 215;
            run(1);
            if(t.busy()||t.hostsPresent()||island->hero.facing!=isla::Left)return 215;
            auto saved=saveGame(*island);
            auto copy=lookout::loadGame(saved);
            if(!copy||copy->landing.atlas.tribe.favor.facts!=3)return 216;
            auto at=saved.find(" FAVOR 3 ");
            if(at==std::string::npos||lookout::loadGame(std::string(saved).replace(at,8," FAVOR 32"))
               ||!lookout::loadGame(std::string(saved).erase(at,8)))return 217;
            if(copy->landing.atlas.tribe.hostsPresent())return 218;
            island->click({550-island->screen.camera,90});run(100);
            if(island->location!=lookout::Location::North)return 218;
            island->click({116,51});run(110);
            if(t.phase!=Tribe::Favor||t.favor.facts!=3)return 218;
            if(!answer(1)||t.options().size()!=2)return 218;
        }
        if(!answer(1)||!answer(path+1)||!answer(path+1))return 219;
        if(path==3){
            if(!answer(4)||!answer(2))return 220;
        }else if(!answer(1)||!answer(path+1))return 221;
        if(!t.favor.ready()||t.options().size()!=3||!answer(1)||!answer(1)||!answer(1))return 222;
        if(t.favor.topic!=Favor::Secret||!answer(path+1))return 223;
        d.clear();run(18);
        if(!t.busy()||t.gesturing!=2)return 224;
        run(1);
        if(t.guide||t.busy()||!t.favor.knows(Favor::Promise))return 224;
        for(int repeat=0;repeat<2;++repeat){
            island->draw();island->click({355-island->screen.camera,116},true);run(20);
            if(d.empty()||!t.favor.knows(Favor::Repeated))return 225;
            d.advance();
            if(d.empty()||d.current().text!=lookout::departure::lines.at(repeat?"favorAgain0102":"favorAgain0033")[0])return 226;
            d.clear();run(6);
            if(!t.busy()||t.gesturing!=-1)return 226;
            run(2);
            if(t.busy()||t.gesturing!=2)return 226;
        }
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.tribe.favor.knows(Favor::Repeated))return 227;
    }
    // OC 859–861. El clic secundario lee incluso con Dar y un folleto ya elegido.
    auto readLeaflets=[](auto& g,bool aboard,bool delivered){
        using isla::Verb;
        const char* titles[]={"leaflet1","leaflet2","leaflet3"};
        auto& dialog=aboard?g.talk.pages:g.landing.text;
        g.cabin.page=aboard?0:1;
        for(int row=0;row<3;++row){
            if(!dialog.empty())return false;
            g.draw();
            if(delivered&&row==1){
                g.click({166,165},true);
                if(!dialog.empty()||g.landing.selectedItem)return false;
                continue;
            }
            g.key('g');
            if(g.actions.selected!=Verb::Give)return false;
            if(!aboard&&!delivered){
                g.click({166,165});
                if(g.landing.selectedItem!=860||!dialog.empty())return false;
            }
            g.click({166,156+9*row},true);
            if(g.actions.selected!=Verb::Walk||g.landing.selectedItem)return false;
            for(const auto& line:lookout::departure::lines.at(titles[row])){
                if(dialog.empty()||dialog.current().voice!=isla::Voice::Player||dialog.current().text!=line)return false;
                dialog.advance();
            }
            if(!dialog.empty())return false;
        }
        return true;
    };
    {
        auto ship=create(destinations[Cabin]);
        if(!ship||!readLeaflets(*ship,true,false))return 396;
    }
    using Delivery=lookout::departure::GuideDelivery;
    for(int variant=0;variant<5;++variant){
        island=create(destinations[GuideStart]);
        auto& atlas=island->landing.atlas;
        atlas.gate.mushrooms=false;
        atlas.tribe.visitedHall=variant==2;
        if(!variant){
            atlas.tribe.key=false;
            atlas.gate.opened=false;
        }
        if(variant==1)atlas.tribe.favor.facts|=Favor::Entrance;
        auto record=saveGame(*island);
        if((record.find(" HALL ")!=std::string::npos)!=(variant==2))return 228;
        island=lookout::loadGame(record);
        if(!island||island->landing.atlas.tribe.visitedHall!=(variant==2))return 228;
        auto& t=island->landing.atlas.tribe;
        if(!variant&&(!readLeaflets(*island,false,false)||t.guide||t.busy()))return 397;
        island->cabin.page=1;island->draw();
        island->key('g');island->click({166,165});island->click({355-island->screen.camera,116});
        int pages=0,skips=0;bool closeUp=false;
        for(int frame=0;frame<700&&!t.guide;++frame){
            island->step();
            if(t.phase!=Tribe::GivingGuide)continue;
            if(!saveGame(*island).empty()||t.guide||t.hostsPresent())return 229;
            auto& dialog=island->landing.text;
            auto stage=t.delivery.stage;
            if(variant==3&&stage==Delivery::Offer){
                island->skip();island->skip();++skips;
                if(t.delivery.stage!=Delivery::Approach||!dialog.empty()||t.guide)return 232;
                continue;
            }
            if(t.delivery.closeUp()){
                island->draw();closeUp=true;
                if((variant==2&&stage==Delivery::Necklace)||(variant==3&&stage==Delivery::Portrait)){
                    island->skip();++skips;
                    if(t.delivery.stage!=Delivery::Return||!dialog.empty()||t.guide)return 233;
                    continue;
                }
            }
            if((variant==3&&stage==Delivery::Advice)||(variant==4&&stage==Delivery::Directions)){
                island->skip();island->skip();++skips;
                if(t.delivery.stage!=Delivery::Farewell||!dialog.empty()||t.guide)return 234;
                continue;
            }
            if(variant==2&&stage==Delivery::Advice&&pages==6){
                if(dialog.empty()||dialog.current().text!=lookout::departure::lines.at("villageGuide")[9])return 235;
                pages=9;
            }
            if(!dialog.empty()){
                if(dialog.current().text!=lookout::departure::lines.at("villageGuide").at(pages++))return 230;
                dialog.advance();
            }
        }
        if(!closeUp||!t.guide||t.busy()||island->cabin.page!=3||
           pages!=(variant==0?21:variant==3?0:15)||skips!=(variant==3?3:variant>=2?1:0)||
           !lookout::loadGame(saveGame(*island)))return 231;
        if(!variant){
            if(!readLeaflets(*island,false,true))return 398;
            auto beforeKey=lookout::loadGame(saveGame(*island));
            if(!beforeKey||!beforeKey->landing.atlas.tribe.guide||beforeKey->landing.atlas.tribe.key||
               beforeKey->landing.atlas.gate.opened)return 588;
        }
    }
    island=create(destinations[OfferingStart]);
    if(!island||island->landing.atlas.dock!=lookout::Location::NorthBeach)return 589;
    island=create(destinations[GuideStart]);island->draw();
    island->key('g');island->click({166,165});
    if(!travel(355-island->screen.camera,116,25,false,2600)||!island->landing.atlas.tribe.guide)return 183;
    {
        auto afterGuide=saveGame(*island);
        if(!travel(550-island->screen.camera,90,6)||!travel(266,157,132)||
           !travel(100,111,6,true)||!island->landing.gap.rowing)return 590;
        island=lookout::loadGame(afterGuide);
        if(!island)return 591;
        island->draw();
    }
    {
        auto useHead=[&](char verb){
            island->cabin.page=3;
            island->key(verb);island->click({166,193});
        };
        useHead('l');
        int changes=0;
        for(int i=0;i<120;++i){
            auto& view=island->landing.atlas.navigatorTalk;
            int previous=view.gaze;
            island->step();
            if(std::abs(previous-view.gaze)>1)return 9;
            changes+=previous!=view.gaze;
        }
        if(changes<2)return 10;
        island->draw();
        if(!island->landing.atlas.navigatorTalk.examining||!saveGame(*island).empty())return 11;
        island->click({120,70});
        if(island->landing.atlas.navigatorTalk.portrait||island->landing.atlas.navigatorTalk.memory)return 12;
        useHead('u');
        run(island->landing.atlas.caves.turnTicks+74);
        if(!island->landing.text.empty()||island->landing.atlas.caves.emptySearchSeen)return 13;
        run(1);
        if(island->landing.text.empty()||!island->landing.atlas.caves.emptySearchSeen)return 13;
        int sounds=0;
        for(int i=0;i<600;++i){
            island->step();
            if(island->effects.playing(effect0022)){
                ++sounds;island->effects.stop(effect0022);
            }
        }
        if(sounds!=6)return 8;
        if(island->landing.atlas.caves.equipped||island->landing.busy())return 14;
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.caves.emptySearchSeen)return 15;
        useHead('u');run(island->landing.atlas.caves.turnTicks+75);
        if(!island->landing.text.empty()||!island->landing.atlas.caves.searchSound())return 16;
        island->skip();
        island=create(destinations[MazeStart]);island->draw();
        // Entrar por 510 para medir la espera sin consumir pasos en el paseo de 538.
        for(int i=0;i<6;++i)island->landing.atlas.caves.random(2);
        if(!travel(304,85,39))return 17;
        if(island->landing.atlas.caves.entry!=510)return 17;
        run(10);
        auto state=saveGame(*island);
        if(state.find(" NAVIGATOR 0 11 0 0")==std::string::npos)return 18;
        auto& pendingProbe=island->landing.atlas.caves;
        if(!pendingProbe.turn.first)return 236;
        pendingProbe.turn={true,17,2,false};
        auto paused=lookout::loadGame(saveGame(*island));
        pendingProbe.turn={true};
        if(!paused||paused->landing.atlas.caves.turn.wait!=2||
           paused->landing.atlas.caves.guidePose(paused->location,paused->hero)!=17)return 237;
        auto originalTicks=pendingProbe.probeTicks;
        pendingProbe.probeTicks=3;
        auto copy=lookout::loadGame(saveGame(*island));
        pendingProbe.probeTicks=originalTicks;
        if(!copy)return 218;
        auto& restored=copy->landing.atlas.caves;
        if(restored.probeTicks!=3||restored.probeFacing!=pendingProbe.probeFacing)return 219;
        auto invalid=saveGame(*copy);
        auto mark=invalid.find(" BEARING 3 1 ");
        if(mark==std::string::npos)return 234;
        invalid[mark+9]='4';
        if(lookout::loadGame(invalid))return 235;
        for(int i=3;i>0;--i){
            if(restored.guidePose(copy->location,copy->hero)!=12)return 220;
            copy->step();
        }
        if(restored.probeTicks||!restored.readingExit||restored.bearingTicks!=3)return 221;
        for(int i=0;i<3;++i)copy->step();
        if(restored.readingExit)return 229;
        if(restored.bearingTicks){
            auto turning=lookout::loadGame(saveGame(*copy));
            if(!turning||turning->landing.atlas.caves.bearingTicks!=restored.bearingTicks||
               turning->landing.atlas.caves.bearingFacing!=restored.bearingFacing)return 230;
        }
        while(restored.bearingTicks)copy->step();
        if(restored.guidePose(copy->location,copy->hero)==12)return 231;
        copy->landing.text.clear();
        restored.explained=false;
        for(int from=0;from<4;++from)for(int to=0;to<4;++to){
            int ticks=from==to?12:(from/2==to/2?18:15);
            if(restored.turnDelay(isla::Direction(from),isla::Direction(to))!=ticks)return 232;
        }
        // LS 212 sondea de tres en tres pasos, incluso si la respuesta
        // queda disponible entre dos ciclos del guion.
        for(int ready=0;ready<=36;++ready){
            auto sample=restored;
            sample.probeTicks=ready;
            sample.hintDelay=sample.firstHint;
            auto actor=copy->hero;
            auto text=copy->landing.text;
            const int due=std::max(21,3*((ready+2)/3));
            for(int step=1;step<=due;++step){
                sample.guideStep(copy->location,actor,text);
                if((step<due)!=text.empty())return 226;
            }
            if(!sample.explained||sample.hintDelay)return 227;
        }
        {
            auto early=restored;
            early.entry=early.target=510;
            early.probeTicks=1;
            auto actor=copy->hero;
            auto room=copy->location;
            auto text=copy->landing.text;
            early.finish(actor,room,510,isla::Verb::Walk,text,true);
            if(room!=lookout::Location::HellHall||early.progress)return 228;
        }
        {
            auto saved=restored;
            restored.bearingFixed=true;restored.bearingFacing=isla::Left;
            auto frozen=lookout::loadGame(saveGame(*copy));
            if(!frozen||!frozen->landing.atlas.caves.bearingFixed||
               frozen->landing.atlas.caves.indication(frozen->hero.pos)!=isla::Left)return 238;
            restored=saved;
        }
        restored.probeTicks=27;
        restored.hintDelay=restored.firstHint;
        copy->cabin.page=3;
        copy->key('l');copy->click({166,193});
        if(copy->landing.text.empty()||copy->landing.text.current().text!=
           lookout::departure::lines.at("mazeDirections")[4]||restored.explained)return 222;
        copy->landing.text.clear();
        for(int i=1;i<=27;++i){
            copy->step();
            if((i<27)!=copy->landing.text.empty())return 223;
        }
        if(!restored.explained||copy->landing.text.current().text!=
           lookout::departure::lines.at("mazeDirections")[restored.direction(copy->hero.pos)])return 224;
        island=lookout::loadGame(state);
        if(!island)return 19;
        auto& pending=island->landing.atlas.caves;
        auto intended=pending.door(pending.target);
        if(!intended||!pending.readingExit||pending.bearingTicks!=3)return 233;
        int readyAt=pending.probeTicks+3;
        if(!pending.mobile(pending.target)||
           pending.scriptDistance(island->hero.pos,pending.destination(*intended))>25){
            int dir=pending.direction(island->hero.pos);
            readyAt+=dir==isla::Front?12:dir==isla::Back?18:15;
        }
        int wait=11;
        while(wait<readyAt)wait+=3;
        run(wait-1);
        if(!island->landing.text.empty())return 20;
        run(1);
        auto& m=island->landing.atlas.caves;
        if(!m.explained||island->landing.text.empty()||
           island->landing.text.current().text!=lookout::departure::lines.at("mazeDirections")[m.direction(island->hero.pos)])return 21;
        island->skip();
        useHead('u');run(m.turnTicks+2);
        if(!m.equipped||!m.handlingGuide())return 22;
        run(1);
        if(m.equipped||m.handlingGuide())return 22;
        useHead('u');run(m.turnTicks+12);
        if(!m.equipped||!island->landing.text.empty())return 22;
        m.back(island->hero,island->location);
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.caves.watchHall)return 23;
        run(35);
        if(!island->landing.atlas.caves.equipped)return 24;
        island->click({200,136});
        for(int i=0;i<120&&!island->landing.atlas.caves.stowDelay;++i)island->step();
        if(!island->landing.atlas.caves.stowDelay||!saveGame(*island).empty())return 25;
        run(80);
        if(island->landing.atlas.caves.equipped||island->hero.pos.x>=900)return 26;
        island=create(destinations[CrossingStart]);
        useHead('u');run(island->landing.atlas.caves.turnTicks+12);
        useHead('l');run(island->landing.atlas.caves.turnTicks+12);
        if(!island->landing.atlas.caves.explained||island->landing.text.empty())return 27;
        island->skip();
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.caves.explained||!island->landing.atlas.caves.spoke)return 28;
    }
    island=create(destinations[LostStart]);island->draw();
    if(!travel(304,85,39))return 184;
    if(island->landing.atlas.caves.target||island->landing.atlas.caves.searching())return 184;
    auto mazeClick=[&](int id,int room){
        island->draw();
        auto& m=island->landing.atlas.caves;
        auto o=m.door(id);
        if(!o)return false;
        int x=m.crossing(id)?(m.side?3:316):o->origin.x+o->size.x/2-m.side*320;
        int y=m.crossing(id)?o->approach.y:o->origin.y+o->size.y/2;
        return travel(x,y,room);
    };
    if(!mazeClick(island->landing.atlas.caves.entry,65))return 185;
    island=create(destinations[CrossingStart]);
    {
        auto& m=island->landing.atlas.caves;
        auto initial=island->hero.pos;
        island->key('l');island->click({316,53});run(80);
        if(m.side||m.pan||island->landing.pending||island->hero.pos!=initial)return 191;
        island->click({316,53});
        for(int i=0;i<100&&!m.pan;++i)island->step();
        if(!m.pan||island->hero.pos.x<=304||island->hero.pos.x>=336||
           island->hero.path.empty()||!saveGame(*island).empty())return 191;
        int nextExit=0;
        for(int tick=0;tick<120;++tick){
            if(m.searchedDuringPan){
                if(!island->hero.path.empty()||!m.target||(nextExit&&nextExit!=m.target))return 239;
                nextExit=m.target;
            }
            if(m.pan!=120-tick||m.cameraLeft()!=8*(1+tick/3))return 191;
            run(1);
        }
        if(!nextExit||m.searchedDuringPan||m.target!=nextExit)return 240;
        if(m.pan||!m.side||!island->hero.path.empty()||island->hero.pos.x<336)return 191;
    }
    island=create(destinations[CrossingStart]);
    for(bool open:{false,true}){
        auto& m=island->landing.atlas.caves;
        m.left=7;m.right=open?13:15;m.side=open?0:1;
        m.clearSearch();m.entry=m.target=0;
        m.rebuild(open);
        island->hero.pos=walkTarget(m.map,{open?290:350,117}).point;
        auto saved=saveGame(*island);
        auto restored=lookout::loadGame(saved);
        auto offset=saved.find(" ZONE29 ");
        if(offset==std::string::npos||!restored||
           restored->landing.atlas.caves.map.areas.at(29).blocked()==open)return 191;
        saved[offset+8]=open?'0':'1';
        if(lookout::loadGame(saved))return 191;
    }
    island=create(destinations[CrossingStart]);
    // LS 206 agota los cinco candidatos en 15 sorteos y elige la franja inferior.
    {
        auto& m=island->landing.atlas.caves;
        if(m.legacySeed||m.random!=isla::ScriptRandom{3622033064u,2340757027u})return 191;
        auto saved=saveGame(*island);
        const std::string fields="RNG 3622033064 2340757027";
        const auto pos=saved.find(" MAZE 1 1 "+fields+" ");
        if(pos==std::string::npos)return 191;
        auto recovered=lookout::loadGame(saved);
        if(!recovered||recovered->landing.atlas.caves.legacySeed||
           recovered->landing.atlas.caves.random!=m.random)return 191;
        auto withState=[&](const std::string& state){
            return std::string(saved).replace(pos+std::string_view(" MAZE 1 1 ").size(),fields.size(),state);
        };
        for(auto bad:{"RNG 0 1","RNG 1 0","RNG 2147483648 1","RNG 1 2147483648"})
            if(lookout::loadGame(withState(bad)))return 191;
        auto old=lookout::loadGame(withState("7193"));
        if(!old||old->landing.atlas.caves.legacySeed!=7193||
           saveGame(*old).find(" MAZE 1 1 7193 ")==std::string::npos)return 191;
        auto& previous=old->landing.atlas.caves;
        previous.guide(old->hero.pos);
        if(previous.target!=906||previous.legacySeed!=2540484517u)return 191;
    }
    if(island->landing.atlas.caves.target!=906||!mazeClick(906,39)||island->landing.atlas.caves.side!=1)return 191;
    {
        auto& m=island->landing.atlas.caves;
        int original=m.returnEdge;
        m.returnEdge=326;
        auto saved=saveGame(*island);
        m.returnEdge=original;
        auto restored=lookout::loadGame(saved);
        auto edge=saved.find(" EDGE 326");
        if(edge==std::string::npos||!restored||restored->landing.atlas.caves.returnEdge!=326)return 191;
        for(auto invalid:{"315","337","-10"}){
            auto broken=saved;
            broken.replace(edge+6,3,invalid);
            if(lookout::loadGame(broken))return 191;
        }
    }
    island=create(destinations[CrossingStart]);
    {
        auto& m=island->landing.atlas.caves;
        // Once sorteos previos hacen que se elija la franja superior.
        m.random={};
        for(int i=0;i<11;++i)m.random(2);
        m.guide(island->hero.pos);
    }
    if(island->landing.atlas.caves.target!=905||!mazeClick(905,39)||island->landing.atlas.caves.side!=1)return 191;
    {
        using Caves=lookout::departure::Catacombs;
        auto& lines=lookout::departure::lines;
        const int hint=island->landing.atlas.caves.target;
        auto examine=[&](int x,int y,int step,bool right){
            if(!right)island->actions.selected=isla::Verb::Look;
            island->click({x,y},right);
            for(int t=0;t<200&&island->landing.text.empty();++t)island->step();
            auto& text=island->landing.text;
            auto& m=island->landing.atlas.caves;
            if(text.empty()||text.current().text!=lines.at("mazeReactions")[step-1]||
               m.reactions!=step||m.target!=hint||m.progress||m.side!=1)return false;
            if(step==18&&text.current().text!=U"Innecesario y morboso.")return false;
            if(step==22&&text.current().text!=U"Hmmm…  Sabes, me están cayendo simpáticas algunas de éstas cosas.")return false;
            text.clear();
            return true;
        };
        if(!examine(96,28,1,true))return 44;
        auto after=saveGame(*island);
        auto pos=after.find(" DETAILS 1 529");
        if(pos==std::string::npos||lookout::loadGame(after.substr(0,pos)+" DETAILS 27 529")||
           lookout::loadGame(after.substr(0,pos)+" DETAILS 1 509"))return 45;
        island=lookout::loadGame(after);
        if(!island||!examine(96,28,1,false)||!examine(164,124,2,true))return 46;
        for(int i=3;i<=27;++i)
            if(!examine(i%2?96:164,i%2?28:124,std::min(i,26),true))return 47;
        auto& m=island->landing.atlas.caves;
        m.enter(island->hero,island->location,true);
        if(m.lastDetail||m.reactions!=26)return 48;
        std::array<bool,547> observed{};
        int count=0;
        for(int west=1;west<=10;++west)for(int east=11;east<=18;++east){
            if(m.piece(west).group!=m.piece(east).group)continue;
            m.left=west;m.right=east;m.rebuild();
            for(auto& d:m.details){
                const auto& o=d.object;
                m.side=o.origin.x>=320;
                auto hit=m.hit(island->location,{o.origin.x+o.size.x/2,o.origin.y+o.size.y/2});
                if(!hit||hit->id!=o.id||m.door(o.id))return 49;
                if(!observed.at(o.id)){observed[o.id]=true;++count;}
                auto& text=island->landing.text;
                const auto floor=isla::nearest(m.map,o.approach).point;
                for(int dx:{-17,-16,0,16,17})for(int dy:{-17,-16,0,16,17}){
                    m.inspect(d,isla::Verb::Walk,{floor.x+dx,floor.y+dy},text);
                    bool rejected=!d.walkToCursor&&(std::abs(dx)>16||std::abs(dy)>16);
                    if(text.empty()==rejected||(!text.empty()&&text.current().text!=lines.at("mazeTooFar")[0]))return 149;
                    text.clear();
                }
                m.inspect(d,isla::Verb::Walk,floor,text);
                if(!text.empty())return 50;
                m.inspect(d,isla::Verb::Take,floor,text);
                if(text.empty()||text.current().text!=lines.at(m.mushroom(o.id)?"mazeLeaveMushroom":"mazeLeaveDetail")[0])return 51;
                text.clear();
                m.inspect(d,isla::Verb::Look,{0,0},text);
                if(text.empty()||((text.current().text==lines.at("mazeTooFar")[0])==d.walkToCursor))return 52;
                text.clear();
                int before=m.lastDetail;
                m.inspect(d,isla::Verb::Look,floor,text);
                if(text.empty())return 53;
                if(m.mushroom(o.id)&&(before!=m.lastDetail||text.current().text!=
                    lines.at(o.id==Caves::MushroomWest?"mazeMushroomWest":"mazeMushroomEast")[0]))return 54;
                text.clear();
            }
        }
        if(count!=15)return 55;
    }
    int pairs=0,starts=0;
    for(int a=1;a<=10;++a)for(int b=11;b<=18;++b){
        auto& m=island->landing.atlas.caves;
        if(m.piece(a).group!=m.piece(b).group)continue;
        m.left=a;m.right=b;m.rebuild();++pairs;
        if(m.doors.size()==3)continue;
        for(auto& o:m.doors){
            if(m.crossing(o.id))continue;
            ++starts;
            m.entry=o.id;m.side=o.approach.x>=320;
            auto p=lookout::nearest(m.map,o.id==538?lookout::Point{585,53}:o.approach).point;
            m.guide(p);
            if(!m.target||!m.reachable(p,o)){
                std::printf("bad pair %d %d entrance %d target %d at %d,%d\\n",a,b,o.id,m.target,p.x,p.y);return 192;
            }
        }
    }
    if(pairs!=30||starts<48)return 193;
    isla::ScriptRandom mazeSeries;
    for(int n=0;n<48;++n){
        island=create(destinations[MazeStart]);island->draw();
        island->landing.atlas.caves.random=mazeSeries;
        mazeSeries(2);
        if(!travel(304,85,39)||island->music()!=&lookout::mysteryMusic)return 186;
        for(int i=0;i<60&&island->location==lookout::Location::Maze;++i){
            auto& m=island->landing.atlas.caves;
            for(int t=0;t<4000&&(m.searching()||m.hintDelay||!island->landing.text.empty());++t)island->step();
            if(m.searching()||m.hintDelay||!island->landing.text.empty())return 225;
            int id=m.nextStep(island->hero.pos);
            if(!id||!m.door(id)||!m.reachable(island->hero.pos,*m.door(id))){
                std::printf("lost %d,%d at %d,%d entry %d target %d\n",m.left,m.right,island->hero.pos.x,island->hero.pos.y,m.entry,id);return 187;
            }
            int next=m.progress+int(!m.crossing(id));
            int side=m.side;
            if(!mazeClick(id,next==6?70:39)||island->landing.atlas.caves.progress!=next)return 188;
            if(island->music()!=(next==6?nullptr:&lookout::mysteryMusic))return 188;
            auto& after=island->landing.atlas.caves;
            if(after.crossing(id)&&after.side==side){
                std::printf("Blocked crossing %d seed %d pair %d,%d side %d at %d,%d\n",
                            id,n,after.left,after.right,side,island->hero.pos.x,island->hero.pos.y);
                return 189;
            }
        }
        if(island->location!=lookout::Location::Cliff||island->landing.atlas.caves.equipped)return 189;
        if(!travel(10,95,65)||island->music()!=&lookout::mysteryMusic)return 190;
    }
    // SC 107/108 y SC 137. Ver research/contraste_final_navegante.py.
    for(auto facing:{lookout::Left,lookout::Right,lookout::Front,lookout::Back}){
        island=create(destinations[CliffStart]);
        auto& m=island->landing.atlas.caves;
        auto& hero=island->hero;
        auto& text=island->landing.text;
        hero.facing=facing;
        int wait=facing==lookout::Left?0:facing==lookout::Right?3:6;
        m.useGuide(island->location,hero,text);
        if(m.turnTicks!=wait)return 902;
        run(wait+2);
        if(!m.equipped||!m.handlingGuide())return 903;
        run(1);
        if(m.equipped||m.handlingGuide())return 904;
        hero.facing=facing;
        m.collarWarning=true;
        m.useGuide(island->location,hero,text);
        if(wait)run(wait-1);
        if(wait&&!text.empty())return 905;
        if(wait)run(1);
        if(text.empty()||m.equipped||m.searchPose())return 906;
        text.clear();run(1);
        if(!m.equipped||m.searchPose()!=10)return 907;
        run(12);
        if(!m.equipped||m.handlingGuide())return 908;
    }
    for(bool equipped:{false,true})for(auto facing:{lookout::Left,lookout::Right,lookout::Front,lookout::Back}){
        island=create(destinations[CliffStart]);
        auto& nav=island->landing.atlas.navigatorTalk;
        auto& m=island->landing.atlas.caves;
        m.equipped=equipped;
        island->hero.facing=facing;
        nav.memory=nav.Met|nav.Asked;
        nav.pleas=4;nav.portrait=true;nav.handover=nav.classAt-1;
        run(1);
        int turn=facing==lookout::Left?0:!equipped||facing==lookout::Right?3:6;
        int wait=(equipped?57:60)+turn;
        if(nav.portrait||!nav.allowed()||!m.equipped||m.returnTicks!=wait||m.stowDelay!=45)return 909;
        run(11);
        if(m.freezesScripts())return 919;
        run(1);
        if(!m.freezesScripts())return 920;
        run(32+turn);
        if(!m.equipped||m.guidePose(island->location,island->hero)==10)return 912;
        run(1);
        if(m.searchPose()!=10||island->hero.facing!=(facing==lookout::Left?lookout::Left:lookout::Right))return 913;
        run(3);
        if(m.equipped||m.searchPose()||m.freezesScripts())return 914;
        run(wait-49-turn);
        if(!island->landing.controlsBusy()||!saveGame(*island).empty())return 910;
        run(1);
        if(island->landing.controlsBusy()||m.equipped||saveGame(*island).empty())return 911;
    }
    {
        const auto& map=lookout::departure::cliff::scene.map;
        auto at=[&](isla::Point p,int expected){
            auto projected=isla::scriptFloor(map,p);
            return projected.area==expected&&projected.point==p;
        };
        // Extremos, mitad y prolongación de la rampa 9. El extremo derecho
        // coincide con el inicio de la 12 y CAE2 recorre las áreas al revés.
        if(!at({130,125},9)||!at({143,119},9)||!at({156,113},12))return 922;
        if(isla::scriptFloor(map,{117,131}).area==9||isla::scriptFloor(map,{169,107}).area==9)return 923;
    }
    for(bool equipped:{false,true})for(auto point:{isla::Point{72,78},isla::Point{143,119},isla::Point{156,113}}){
        island=create(destinations[CliffStart]);
        auto& m=island->landing.atlas.caves;
        island->hero.pos=point;
        m.equipped=equipped;
        m.returnFromPortrait(island->hero);
        if(m.returnTicks!=(equipped?54:24)||m.stowDelay)return 915;
        run(12);
        if(m.freezesScripts()!=equipped)return 921;
        run(m.returnTicks);
        if(island->landing.controlsBusy()||m.equipped!=equipped)return 916;
    }
    // LS 204. Toda la franja de cada respuesta se puede pulsar, incluso en los extremos.
    for(bool last:{false,true}){
        island=create(destinations[CliffStart]);
        if(!island)return 425;
        auto& nav=island->landing.atlas.navigatorTalk;
        auto& text=island->landing.text;
        island->key('t');island->click({166,193});island->skip();island->draw();
        if(!nav.active||!nav.portrait||!text.empty())return 426;
        island->click({160,160});
        if(!text.empty()||nav.memory!=nav.Met||!nav.active)return 427;
        for(int row:{0,2,1,0,1,2,3}){
            auto options=nav.options();
            if(options.size()!=4||!text.empty())return 428;
            int y=last?std::min(199,170+10*row):161+10*row;
            int memory=nav.memory,pleas=nav.pleas,threats=nav.threats;
            island->click({last?319:0,y});
            if(text.empty()||text.current().voice!=isla::Voice::Player||text.current().text!=options[row])return 429;
            if(nav.memory!=memory||nav.pleas!=pleas||nav.threats!=threats)return 431;
            if(!last&&row==0){
                int duration=text.current().duration;
                for(int t=1;t<duration;++t)island->step();
                if(text.empty()||text.current().voice!=isla::Voice::Player||nav.memory!=memory)return 433;
                island->step();
                if(text.empty()||text.current().voice!=isla::Voice::Other||nav.memory==memory)return 434;
            }
            if(last){
                island->click({160,100});
                if(text.empty()||text.current().voice!=isla::Voice::Other)return 432;
            }
            island->skip();island->draw();
        }
        if(nav.active||nav.pleas!=1||nav.threats!=1||!(nav.memory&nav.Explained))return 430;
    }
    for(char route:{'2','3'}){
        island=create(destinations[CliffStart]);
        auto speak=[&](){island->key('t');island->click({166,193});island->skip();island->draw();};
        auto reply=[&](char n){island->key(n);island->skip();island->draw();};
        auto original=saveGame(*island);
        if(!lookout::loadGame(original.substr(0,original.find(" COLLAR "))))return 194;
        speak();
        if(!island->landing.atlas.navigatorTalk.active||!saveGame(*island).empty())return 195;
        for(char key:std::string("113342")){if(!island->landing.atlas.navigatorTalk.active)speak();reply(key);}
        for(char key:std::string("1123234"))reply(key);
        auto mid=saveGame(*island);
        if(mid.empty()||lookout::loadGame(mid.substr(0,mid.find(" COLLAR "))+" COLLAR 17 2 2 1"))return 196;
        island=lookout::loadGame(mid);
        if(!island)return 197;
        auto& nav=island->landing.atlas.navigatorTalk;
        if(nav.pleas!=2||nav.threats!=2||nav.allowed())return 198;
        speak();reply(route);reply(route);
        if(!nav.allowed()||nav.active||nav.worn)return 199;
        auto& m=island->landing.atlas.caves;
        if(m.equipped||m.handlingGuide())return 917;
        // Volver a sacarla para comprobar el rechazo de llevar ambas cosas.
        island->key('u');island->click({166,193});
        run(m.turnTicks+12);
        if(!m.equipped)return 918;
        if(!inventoryPage(4))return 572;
        island->key('u');island->click({166,157});
        if(nav.worn||island->landing.text.empty())return 200;
        island->skip();
        if(!inventoryPage(3))return 573;
        island->key('u');island->click({166,193});
        run(island->landing.atlas.caves.turnTicks+3);
        if(!inventoryPage(4))return 574;
        island->key('u');island->click({166,157});
        if(nav.worn||!island->landing.atlas.ghosts.busy()||!saveGame(*island).empty())return 201;
        run(66);
        if(!nav.worn||island->landing.atlas.ghosts.busy()||island->landing.text.empty())return 201;
        island->skip();
        auto loaded=lookout::loadGame(saveGame(*island));
        if(!loaded||!loaded->landing.atlas.navigatorTalk.worn)return 202;
        if(!travel(211,77,77)||island->music()!=&lookout::ghostMusic)return 203;
        if(auto fresh=lookout::loadPlayerGame(saveGame(*island));
            !fresh||fresh->music()!=&lookout::ghostMusic||fresh->musicOffset()!=-1)return 203;
        island=lookout::loadGame(saveGame(*island));island->draw();
        island->key('u');
        if(!inventoryPage(4))return 575;
        island->click({166,157});
        if(!island->landing.atlas.navigatorTalk.worn||island->landing.text.empty())return 204;
        island->skip();
        if(!travel(160,63,70)||island->music())return 205;
    }
    for(char excuse:std::string("1234")){
        island=create(destinations[CliffStart]);island->draw();
        island->click({211,77});run(720);
        auto& deck=island->landing.atlas.ghosts;
        if(deck.phase!=lookout::departure::GhostVisit::Excuse||!saveGame(*island).empty())return 206;
        island->key(excuse);run(360);
        if(int(island->location)!=70||!deck.caught||island->hero.pos.x!=114||island->hero.pos.y!=111)return 207;
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.ghosts.caught)return 208;
        if(!travel(211,77,70))return 209;
    }
    if(selector.hit({260,162})!=18)return 210;
    // SC 73/74. Cambiar de sala reinicia el destello sin recargar la partida.
    {
        using L=lookout::Location;
        island=create(destinations[GhostStart]);
        if(!island)return 435;
        auto& shimmer=island->landing.atlas.ghosts.shimmer;
        island->step();island->draw();
        if(shimmer.room!=L::GhostDeck||shimmer.pose!=6||shimmer.frame!=0)return 436;
        // Compara la capa a mitad del ciclo con la celda original sin alterar el reloj de los pies.
        {
            auto& suit=lookout::departure::specter;
            auto actual=std::make_unique<isla::Screen>(island->screen);
            actual->camera=0;actual->mask.pixels=nullptr;actual->composed.clear();
            auto expected=std::make_unique<isla::Screen>(*actual);
            for(bool walking:{false,true}){
                isla::Actor sample{suit,{150,120},isla::Right,{},15};
                if(walking)sample.path={{250,120}};
                auto layer=shimmer;
                layer.pose=walking?7:6;layer.frame=9;
                actual->pixels.fill(0);expected->pixels.fill(0);
                layer.draw(*actual,sample,false);
                sample.render(*expected,0,255,true);
                if(actual->pixels==expected->pixels)return 443;
                expected->draw(suit.atlas,suit.cells.at(walking?29:21),sample.pos,false,255,0,1);
                if(actual->pixels!=expected->pixels)return 444;
            }
        }
        auto cross=[&](isla::Point p,L destination){
            island->click(p);
            for(int t=0;t<200&&island->location!=destination;++t)island->step();
            if(island->location!=destination)return false;
            if(shimmer.room!=destination)island->step();
            island->draw();
            return shimmer.room==destination&&shimmer.pose==6&&shimmer.frame==0;
        };
        if(!cross({258,124},L::Bunks)||!cross({39,70},L::GhostDeck))return 437;
        island=create(destinations[CaptainDoor]);if(!island)return 437;
        island->draw();island->key('o');
        if(!travel(70,80,77))return 437;
        island->click({70,80});
        for(int t=0;t<200&&island->location!=L::CaptainRoom;++t)island->step();
        auto& cabinGlow=island->landing.atlas.ghosts.shimmer;
        if(cabinGlow.room!=L::CaptainRoom||cabinGlow.pose!=6||cabinGlow.frame)return 437;
        // OC 801 y 754. Los pies salen del umbral y avanzan siete ciclos.
        if(island->hero.pos!=isla::Point{288,111}||!saveGame(*island).empty())return 924;
        run(15);
        if(island->hero.pos!=isla::Point{249,113}||island->hero.facing!=lookout::Front)return 925;
        run(6);
        if(island->hero.pos!=isla::Point{249,117}||!island->hero.path.empty())return 926;
        island->click({280,80});
        run(18);
        if(island->location!=L::CaptainRoom||island->hero.pos!=isla::Point{281,111})return 927;
        run(3);
        if(island->hero.pos!=isla::Point{93,116}||island->hero.facing!=lookout::Right)return 928;
        if(cabinGlow.room!=L::GhostDeck||cabinGlow.pose!=6||cabinGlow.frame)return 437;
        decltype(island->landing.atlas.ghosts.shimmer) effect{};
        for(auto room:{L::GhostDeck,L::Bunks,L::Hull,L::Brig,L::CaptainRoom,L::Cellar}){
            effect.step(room,true,false);
            for(bool walking:{false,true}){
                // La marcha se elige al comienzo del ciclo y se conserva hasta el final.
                for(int frame=0;frame<(walking?18:57);++frame){
                    if(effect.room!=room||effect.pose!=(walking?7:6)||effect.frame!=frame)return 438;
                    effect.step(room,true,!walking);
                }
                int pause=0;
                while(!effect.pose&&pause<52){
                    ++pause;
                    effect.step(room,true,!walking);
                }
                if(pause<3||pause>51||pause%3||effect.pose!=(walking?6:7)||effect.frame)return 439;
            }
            effect.step(room,true,false);
            effect.step(room,false,false);
            if(effect.pose||effect.frame||effect.remaining)return 440;
            effect.step(room,true,true);
            if(effect.pose!=7||effect.frame)return 441;
            effect.step(L::Cliff,true,true);
            if(effect.pose||effect.frame||effect.remaining)return 442;
        }
    }
    // Con las semillas de reloj_sonidos.py, observar las órdenes individuales.
    {
        using L=lookout::Location;
        auto starts=[](L where,int count,bool work){
            using namespace lookout::sounds;
            lookout::departure::ShipSounds ship;
            isla::audio::Effects fx;
            std::vector<std::pair<int,int>> sequence;
            const isla::audio::Effect* selected[]={&effect0051,&effect0052,&effect0054,&effect0055,&effect0056,&effect0058};
            const int ids[]={51,52,54,55,56,58};
            for(int t=0;t<count;++t){
                ship.step(where,false,work,fx);
                for(size_t i=0;i<std::size(selected);++i)if(fx.playing(*selected[i])){
                    sequence.emplace_back(t,ids[i]);
                    fx.stop(*selected[i]);
                }
            }
            return sequence;
        };
        using Events=std::vector<std::pair<int,int>>;
        if(starts(L::Brig,300,false)!=Events{{18,51},{48,52},{123,51},{165,52},{252,51},{297,52}})return 445;
        if(starts(L::Hull,150,false)!=Events{{24,58},{27,58},{36,58},{54,58},{63,58},{84,58},{105,58},{111,58},{117,58},{138,58}})return 452;
        Events blows;
        for(int id:{54,55,55,55,55,54,56,56,54,56,56,55,54,56,55})blows.emplace_back(6*int(blows.size()),id);
        if(starts(L::Hull,90,true)!=blows)return 454;
    }
    // LS 201 de la sala 71 y LS 202/205 de la 75.
    {
        using L=lookout::Location;
        lookout::departure::ShipSounds ship;
        isla::audio::Effects fx;
        for(bool talking:{false,true}){
            for(int t=0;t<(talking?27:18);++t){
                ship.step(L::Brig,talking,false,fx);
                if(ship.snores||fx.active())return 445;
            }
            ship.step(L::Brig,false,false,fx);
            if(ship.snores!=1||!fx.playing(effect0051))return 446;
            int peak=1;
            while(fx.playing(effect0051)){
                for(int phase=0;phase<2;++phase){
                    ship.step(L::Brig,false,false,fx);
                    if(ship.snores!=peak||!fx.playing(effect0051))return 447;
                }
                ship.step(L::Brig,false,false,fx);
                if(!fx.playing(effect0051))break;
                if(ship.snores!=++peak||peak>9)return 447;
            }
            if(peak<3||ship.snores!=peak||fx.active())return 448;
            for(int t=1;t<18;++t){
                ship.step(L::Brig,false,false,fx);
                if(ship.snores!=peak||fx.active())return 448;
            }
            ship.step(L::Brig,false,false,fx);
            for(int n=peak-1;n>=0;--n){
                if(ship.snores!=n||!fx.playing(effect0052))return 449;
                if(n)for(int t=0;t<3;++t)ship.step(L::Brig,false,false,fx);
            }
            ship.step(L::GhostDeck,false,false,fx);
            if(fx.active()||ship.snores)return 450;
        }
        const std::array<bool,3> folded{};
        for(int t=0;t<18;++t){
            ship.step(L::Hull,false,false,fx);
            if(ship.birds!=folded||fx.active())return 451;
        }
        std::array<bool,3> seen{};
        for(int t=0;t<300;++t){
            auto before=ship.birds;
            ship.step(L::Hull,false,false,fx);
            if(t%3&&before!=ship.birds)return 452;
            bool cluck=false;
            for(int i=0;i<3;++i)if(!before[i]&&ship.birds[i]){
                seen[i]=true;
                cluck=i!=0;
            }
            if(fx.playing(effect0058)!=cluck)return 452;
            fx.stop(effect0058);
            if(seen[0]&&seen[1]&&seen[2]&&cluck)break;
        }
        if(!seen[0]||!seen[1]||!seen[2])return 453;
        int tools=0;
        for(int t=0;t<240;++t){
            ship.step(L::Hull,false,true,fx);
            if(ship.birds!=folded||fx.playing(effect0058))return 454;
            int hit=fx.playing(effect0054)?1:fx.playing(effect0055)?2:fx.playing(effect0056)?4:0;
            if(bool(hit)!=(t%6==0))return 455;
            tools|=hit;
            // Silenciar el golpe permite detectar si se vuelve a iniciar al paso siguiente.
            fx.stop(effect0054);fx.stop(effect0055);fx.stop(effect0056);
        }
        if(tools!=7)return 456;
        ship.step(L::Hull,false,true,fx);
        if(!fx.active())return 457;
        ship.step(L::GhostDeck,false,false,fx);
        if(fx.active()||ship.birds!=folded)return 458;
        for(int t=0;t<162;++t){
            ship.step(L::Hull,false,false,fx);
            constexpr int animal[]{0,1,2,1};
            if(ship.animal(0)!=785+animal[t/6%4]||ship.animal(1)!=(t<3?0:788+animal[(t-3)/6%4]))return 458;
            if(ship.pigPoseAge()!=t%81-33)return 458;
        }
        using Cargo=lookout::departure::FeatherPuzzle;
        if(Cargo::workLength!=189||Cargo::pause!=18||Cargo::tuneLength!=54)return 458;
        Cargo cargo;
        isla::Dialogue text;
        cargo.work=190;
        for(int t=0;t<243;++t){
            if(!cargo.step(text)||cargo.hammering()!=(t<153)||cargo.crate!=(t>=171)
               ||cargo.fanfare!=(t>=189?243-t:0))return 458;
        }
        if(!cargo.step(text)||cargo.busy())return 458;
    }
    // LF 20. Dentro de la ventana no hay barrido. Al salir por la
    // derecha la cámara sigue avanzando tras llegar a (469,112).
    {
        auto beach=create(destinations[BeachStart]);
        if(!beach||beach->screen.camera!=184)return 930;
        beach->click({470-184,113});
        for(int i=1;i<=48;++i){
            beach->step();
            if(i<3&&beach->hero.pos!=isla::Point{344,105})return 931;
            if(i==3&&beach->hero.pos!=isla::Point{351,105})return 932;
            if(i==33&&beach->screen.camera!=184)return 933;
            if(i==36&&beach->screen.camera!=192)return 934;
        }
        if(beach->hero.pos!=isla::Point{469,112}||beach->screen.camera!=224||!beach->followCamera.moved)return 935;
        auto loaded=lookout::loadGame(saveGame(*beach));
        if(!loaded||loaded->screen.camera!=224||!loaded->followCamera.moved)return 936;
        for(int i=1;i<=33;++i){
            loaded->step();
            beach->step();
            if(loaded->screen.camera!=beach->screen.camera||loaded->followCamera.moved!=beach->followCamera.moved)return 937;
        }
        if(loaded->screen.camera!=304||loaded->followCamera.moved)return 938;
    }
    // OC 995 de la cubierta. El cartel queda fuera del encuadre inicial.
    for(bool secondary:{true,false}){
        island=create(destinations[GhostStart]);
        if(!island)return 41;
        island->draw();
        if(!travel(400-island->screen.camera,134,77))return 42;
        island->draw();
        const int x=464-island->screen.camera;
        if(x<0||x>=320)return 43;
        if(!secondary)island->actions.selected=isla::Verb::Look;
        island->click({x,88},secondary);
        auto& text=island->landing.text;
        for(int tick=0;tick<200&&text.empty();++tick)island->step();
        if(island->hero.facing!=isla::Right||!island->hero.path.empty())return 44;
        for(auto page:{U"Pone: \"HERRAMIENTAS Y MAZMORRAS\"",U"\"PROHIBIDO EL PASO\""}){
            if(text.empty()||text.current().voice!=isla::Voice::Player||text.current().text!=page)return 44;
            island->draw();
            island->click({5,5});
        }
        if(!text.empty()||island->landing.atlas.ghosts.squeaked)return 45;
        if(!travel(369-island->screen.camera,124,73))return 46;
    }
    // OC 760, 761 y 782. El mensaje, los verbos válidos y el silencio
    // al intentar cerrar el pasadizo cambian según el lado de la puerta.
    {
        island=create(destinations[GhostStart]);island->draw();
        if(!travel(258,124,73))return 850;
        auto response=[&](char key,int x,int y,int room,std::u32string_view expected){
            island->draw();island->key(key);island->click({x-island->screen.camera,y});
            auto& text=island->landing.text;
            for(int t=0;t<400&&text.empty();++t){
                island->step();
                if(!island->landing.busy()&&island->hero.path.empty()&&
               !(island->followsIsland()&&island->followCamera.moved))break;
            }
            if(int(island->location)!=room||!island->hero.path.empty())return false;
            if(room==73||x==67){
                auto feet=room==75?isla::Point{74,104}:x==271?isla::Point{267,100}:isla::Point{54,102};
                if(island->hero.pos!=feet||island->hero.facing!=(x==271?isla::Right:isla::Left))return false;
            }
            if(expected.empty())return text.empty();
            if(text.remainingPages()!=1||text.current().voice!=isla::Voice::Player||text.current().text!=expected)return false;
            island->draw();
            if(text.blocksInput())island->click({5,5});
            else island->skip();
            return text.empty();
        };
        for(char key:{'o','c'})for(int x:{271,35})
            if(!response(key,x,72,73,U"Sólo es una apertura, no hay puerta."))return 851;
        if(!response('u',271,72,73,U"Eso no parece funcionar."))return 852;
        if(!travel(271,72,75,true)||island->hero.pos!=isla::Point{74,104})return 853;
        for(char key:{'o','c'})if(!response(key,67,77,75,U""))return 854;
        if(!response('u',67,77,75,U"Eso no parece funcionar."))return 855;
        if(!response('l',174,115,75,U"Parecen pollos.")||!response('l',184,126,75,U"Parecen pollos.")
           ||!response('l',215,115,75,U"Parecen pollos"))return 856;
        if(!travel(67-island->screen.camera,77,73))return 857;
        island->key('u');
        if(!travel(35,72,77)||island->hero.pos!=isla::Point{385,115}||island->hero.facing!=isla::Right)return 858;
    }
    for(int bird:{174,184,200,215}){
        island=create(destinations[GhostStart]);island->draw();
        if(!travel(258,124,73)||!travel(271,72,75))return 211;
        island->key('p');
        if(!travel(bird,bird==184?126:115,75)||!island->landing.atlas.cargo.feather)return 212;
        if(!travel(67-island->screen.camera,77,73))return 213;
        for(int n=1;n<=2;++n){
            island->key('u');island->click({166,165});
            if(island->landing.selectedItem!=780)return 214;
            if(!travel(135,55,73)||island->landing.atlas.cargo.tickles!=n)return 215;
        }
        island->key('p');
        if(!travel(63,95,73)||!island->landing.atlas.cargo.jug)return 216;
        auto good=saveGame(*island);
        if(lookout::loadGame(good.substr(0,good.find(" CARGO "))+" CARGO 1 1 1"))return 217;
        if(!travel(39,70,77)||!island->landing.atlas.cargo.jug)return 218;
    }
    if(selector.hit({195,162})!=19)return 219;
    for(bool reverse:{false,true}){
        island=create(destinations[CaptainDoor]);if(!island)return 220;
        island->draw();island->key('o');
        if(!travel(70,80,77)||!travel(70,80,72))return 221;
        // LS 201. Comprobar la secuencia completa y la restauración de
        // los dos sorteos cuando se intenta recoger la llave a mano.
        auto alarm=[&](){
            auto& landing=island->landing;
            auto& puzzle=landing.atlas.magnet;
            auto expected=landing.atlas.caves.random;
            const auto& pages=lookout::departure::lines.at("captainRoom201");
            const auto& first=pages.at(expected(4));
            const auto& second=pages.at(4+expected(4));
            island->key('p');island->click({149,63});
            run(26);
            if(puzzle.busy()||island->hero.pos!=isla::Point{185,112})return false;
            run(1);
            if(!puzzle.busy()||island->hero.pos!=isla::Point{177,111}||!saveGame(*island).empty())return false;
            int frozen=landing.atlas.ghosts.shimmer.frame;
            run(9);
            if(landing.atlas.ghosts.shimmer.frame!=frozen||!landing.text.empty())return false;
            run(3);
            island->click({175,115},reverse);
            if(landing.text.empty()||landing.text.current().text!=first)return false;
            for(int i=0;i<400&&puzzle.phase!=puzzle.Return;++i)island->step();
            if(puzzle.phase!=puzzle.Return||landing.text.empty()||landing.text.current().text!=second||
               puzzle.captain.pos!=isla::Point{167,116}||!saveGame(*island).empty())return false;
            // LS 201 devuelve la entrada a los nueve ciclos de la segunda frase.
            run(26);
            island->key('l');
            if(!landing.controlsBusy()||island->actions.selected!=isla::Verb::Walk)return false;
            run(1);
            island->key('l');
            if(landing.controlsBusy()||island->actions.selected!=isla::Verb::Look||
               landing.text.empty()||landing.text.current().text!=second)return false;
            for(int i=0;i<200&&landing.busy();++i)island->step();
            island->draw();
            auto copy=lookout::loadGame(saveGame(*island));
            if(!copy||int(copy->location)!=72||copy->hero.pos!=isla::Point{250,116}||
               copy->landing.atlas.caves.random!=expected||copy->landing.atlas.magnet.key)return false;
            island=std::move(copy);
            return true;
        };
        if(!alarm())return 222;
        island->key('u');
        auto keyObject=island->landing.atlas.magnet.hit(island->location,{149,63});
        if(!keyObject||keyObject->id!=759)return 422;
        if(reverse){
            island->click({149,63});
            island->actions.cursor={166,165};
            if(island->islandActions().title(nullptr)!=U"Usar llave en brújula magnética")return 423;
            if(!travel(166,165,72))return 223;
        }else{
            island->click({166,165});
            island->actions.cursor={149,63};
            if(island->islandActions().title(keyObject)!=U"Usar brújula magnética con llave")return 424;
            if(!travel(149,63,72))return 224;
        }
        if(!island->landing.atlas.magnet.key||island->hero.pos.x!=181)return 225;
        if(!travel(280,80,77)||!travel(70,80,72)||!island->landing.atlas.magnet.key)return 226;
        if(!travel(280,80,77)||!travel(273,115,77)||!travel(360-island->screen.camera,124,73)||!travel(270,72,75))return 227;
        island->key('u');island->click({166,182});
        if(!travel(226,99,75)||!island->landing.atlas.magnet.hatch)return 228;
        if(!travel(226-island->screen.camera,99,74))return 229;
        island->key('p');
        if(!travel(270,114,74)||island->landing.atlas.magnet.grease||island->hero.pos.x>70)return 230;
        island->key('u');island->click({166,174});
        if(!travel(reverse?176:114,reverse?118:131,74)||!island->landing.atlas.magnet.fed)return 231;
        // OC 762. Probar la jarra en la tinaja no equivale a coger manteca.
        island->key('u');island->click({166,174});
        if(island->landing.selectedItem!=762)return 618;
        island->click({270,114});
        for(int t=0;t<400&&island->landing.text.empty();++t)island->step();
        if(island->landing.text.empty()||island->landing.text.current().text!=lookout::departure::lines.at("crewJug")[3]
           ||island->landing.atlas.magnet.grease||!island->landing.atlas.cargo.jug)return 619;
        island->click({5,5});
        island->key('p');
        if(!travel(270,114,74)||!island->landing.atlas.magnet.grease)return 232;
        if(!travel(53,78,75)||!island->landing.atlas.magnet.grease)return 233;
        if(!travel(78-island->screen.camera,65,73)||!travel(35,60,77))return 234;
        // OC 803. La hoja entreabierta se retira al terminar la inspección.
        // El actor aún debe volver a su sitio antes de poder guardar.
        auto noisyDoor=[&](){
            auto& deck=island->landing.atlas.ghosts;
            island->key('o');island->click({270,86});
            for(int i=0;i<300&&!deck.patrolling();++i)island->step();
            if(!deck.patrolling()||deck.squeaked||!saveGame(*island).empty())return false;
            auto pixel=[&](){
                return island->screen.pixels[90*320+444-island->screen.camera];
            };
            run(168);
            const auto& [pic,origin]=lookout::departure::ghostDeck::layers.at(802);
            auto ink=pic.pixels[(90-origin.y)*pic.width+444-origin.x];
            if(deck.guard.pos!=isla::Point{421,113}||pixel()!=island->screen.roomPixel(ink))return false;
            run(18);
            if(pixel()==island->screen.roomPixel(ink)||deck.ajar()||!saveGame(*island).empty())return false;
            run(81);
            if(deck.guard.pos!=isla::Point{291,136}||deck.patrolling())return false;
            auto copy=lookout::loadGame(saveGame(*island));
            if(!copy||int(copy->location)!=77||!copy->landing.atlas.ghosts.squeaked||
               copy->landing.atlas.ghosts.rightOpen)return false;
            island=std::move(copy);
            return true;
        };
        if(!noisyDoor())return 235;
        island->key('u');island->click({166,193});
        if(!travel(270,86,77)||!island->landing.atlas.ghosts.oiled)return 236;
        island->key('o');
        if(!travel(270,86,77)||!travel(270,86,71))return 237;
        run(19);
        if(island->landing.atlas.shipSounds.snores!=1||!island->effects.playing(effect0051))return 459;
        island->key('p');
        if(!travel(120,72,71)||!island->landing.atlas.magnet.tools)return 238;
        if(!travel(230,81,77)||!travel(200,124,73)||!travel(270,72,75))return 239;
        island->key('u');island->click({166,157});
        island->click({312,88});
        bool heardTools=false;
        for(int t=0;t<2000&&!island->landing.atlas.cargo.fanfare;++t){
            island->step();
            int work=island->landing.atlas.cargo.work;
            if(work==18&&(!island->landing.atlas.cargo.crate||!island->effects.playing(effect0002)))return 464;
            if(work>=37&&work<=189&&(island->effects.playing(effect0054)
               ||island->effects.playing(effect0055)||island->effects.playing(effect0056)))heardTools=true;
        }
        if(!heardTools)return 460;
        if(island->landing.atlas.cargo.fanfare<=0)return 461;
        for(int t=0;t<2000&&island->landing.atlas.cargo.fanfare>0;++t){
            if(!island->landing.atlas.cargo.crate||island->music()!=&lookout::crateMusic)return 462;
            island->step();
        }
        if(island->landing.atlas.cargo.fanfare||island->music())return 463;
        island=lookout::loadGame(saveGame(*island));
        if(!island||island->location!=lookout::Location::Hull||!island->landing.atlas.cargo.crate)return 240;
        island->draw();
        // OC 781. Repetir las herramientas con el cajón abierto no reinicia el trabajo.
        island->key('u');island->click({166,157});
        if(island->landing.selectedItem!=749)return 620;
        island->click({312-island->screen.camera,88});
        for(int t=0;t<400&&island->landing.text.empty();++t)island->step();
        if(island->landing.text.empty()||island->landing.text.current().text!=lookout::departure::lines.at("hullCrate")[8]
           ||island->landing.atlas.cargo.busy()||island->landing.atlas.cargo.root)return 621;
        island->click({5,5});
        island->key('l');
        if(!travel(321-island->screen.camera,88,75)||!island->landing.atlas.cargo.root)return 241;
        auto good=saveGame(*island);
        if(lookout::loadGame(good.substr(0,good.find(" BRIG "))+" BRIG 1 1 1 0 1 1"))return 242;
    }
    if(selector.hit({132,162})!=20)return 243;
    using Home=lookout::departure::RootReturn;
    {
        // LS 201 inicia la charla automáticamente. Aislamos la salida 0C04
        // de LS 204 sin añadir una opción de despedida al menú del juego.
        using L=lookout::Location;
        using V=isla::Verb;
        island=create(destinations[GhostTalk]);
        if(!island)return 601;
        auto& land=island->landing;
        auto& home=land.atlas.home;
        if(!home.bottle||home.phase!=Home::Greeting||home.church)return 602;
        land.text.clear();home.start(Home::Farewell);run(1);
        if(home.active()||home.learned||island->location!=L::Cliff)return 603;
        const auto& caves=land.atlas.caves;
        auto bob=caves.hit(L::Cliff,{136,48},true);
        auto before=caves.hit(L::Cliff,{136,48});
        if(!bob||bob->id!=923||(before&&before->id==923)||caves.hit(L::Cliff,{168,92},true)
           ||caves.hit(L::Cliff,{167,96},true)||island->suggestedVerb(923)!=V::Talk)return 604;
        island->key('l');island->click({167,95});
        if(land.pending!=923||land.order!=V::Look)return 605;
        run(1);
        if(home.active()||land.text.empty()||land.text.current().text!=U"Es bastante horripilante.")return 606;
        island->click({60,45});island->click({146,72},true);
        if(land.pending!=923||land.order!=V::Talk)return 607;
        for(int i=0;i<100&&!home.active();++i)island->step();
        if(home.phase!=Home::Greeting||land.text.empty()||land.text.current().pose!=6
           ||land.text.current().text!=lookout::departure::lines.at("returnGhost0024").front())return 608;
    }
    {
        island=create(destinations[GhostTalk]);
        if(!island)return 609;
        auto& home=island->landing.atlas.home;
        auto& text=island->landing.text;
        for(int frame=0;frame<27;++frame){
            if(Home::headFrame(text)!=frame/3)return 610;
            island->step();
        }
        if(Home::headFrame(text)!=-1)return 611;
        run(500);
        island->key('3');run(500);
        if(home.topics()!=std::vector<std::string>{"06D9","0715","0825"})return 612;
        island->click({70,90});
        if(!text.empty()||home.phase!=Home::Wedding)return 613;
        island->key('2');
        if(!home.church||home.marriage)return 614;
        for(auto id:{"0715","08F0","094B","097B","0993"}){
            auto key=std::string("returnGhost")+id;
            for(auto& line:lookout::departure::lines.at(key)){
                bool bob=key=="returnGhost08F0"||key=="returnGhost094B";
                if(text.empty()||text.current().text!=line||text.current().pose!=(bob?6:0))return 615;
                island->click({70,90});
            }
        }
        if(!text.empty()||home.topics()!=std::vector<std::string>{"075C","07B8","0825"})return 616;
        island->click({70,90});
        if(home.phase!=Home::Farewell||text.empty()||
           text.current().text!=lookout::departure::lines.at("returnGhost075C").front())return 617;
    }
    for(int path=0;path<6;++path){
        island=create(destinations[GhostTalk]);
        grant(*island,5);
        auto& home=island->landing.atlas.home;
        auto& text=island->landing.text;
        if(!home.withHerman)return 181;
        auto answer=[&](char n){island->key(n);run(1050);};
        run(500);
        if(path>=2){answer('2');answer('2');answer('1');answer('1');}
        else answer('3');
        if(home.phase!=Home::Wedding)return 182;
        answer('1');answer('1');
        island->key('1');
        for(int n=0;n<2000&&home.phase!=Home::CallHerman&&home.phase!=Home::NeedShip;++n)island->step();
        if(path>=2){
            if(home.phase!=Home::NeedShip)return 183;
            run(800);answer('2');
            if(home.options().size()!=1)return 184;
            answer('1');
            if(home.phase!=Home::ExplainShip||home.options().size()!=4)return 185;
            island->key(char('1'+path-2));
            if(text.empty()||!text.current().text.empty())return 185;
            run(3);
            if(text.empty()||text.current().text!=lookout::departure::lines.at("rescue042D").front())return 185;
            run(1050);
        }else{
            if(home.phase!=Home::CallHerman)return 186;
            if(path==0)answer('1');else run(500);
        }
        if(home.phase!=Home::Rescue)return 187;
        if(!home.askedGuide){
            if(home.rescue.herman.pos!=isla::Point{15,116}||home.rescue.bob.pos!=isla::Point{2,122}
               ||home.rescue.herman.facing!=isla::Right||home.rescue.bob.facing!=isla::Right)return 188;
            answer('3');
            if(home.topics()!=std::vector<std::string>{"0547","05AE"})return 188;
        }else answer('1');
        answer('1');
        if(home.options().size()!=1||!home.askedShip||!home.askedRescue||!home.askedGuide)return 188;
        island->key('1');
        if(home.phase!=Home::Depart)return 189;
        island->skip();island->skip();
        if(home.phase!=Home::Arrival||text.empty())return 190;
        text.advance();
        if(text.empty()||text.current().text!=lookout::departure::lines.at("dockReturn00A7").front())return 191;
        run(800);
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.home.withHerman)return 192;
    }
    for(char choice:std::string("1234")){
        island=create(destinations[RootCliff]);if(!island)return 244;
        island->draw();island->click({8,90});run(2000);
        if(island->landing.atlas.home.phase!=Home::Monkey||!saveGame(*island).empty()||
           island->hero.pos!=isla::Point{512,140}||island->hero.facing!=isla::Right)return 245;
        island->key(choice);run(2200);
        if(!island->landing.atlas.home.bottle||int(island->location)!=25)return 246;
        island=lookout::loadGame(saveGame(*island));if(!island||!island->landing.atlas.home.bottle)return 247;
        island->draw();island->click({229,90});run(550);
        if(island->landing.atlas.home.phase!=Home::Greeting||int(island->location)!=70)return 248;
        auto reply=[&](char n){island->key(n);run(1050);};
        if(choice=='1'){reply('1');reply('3');reply('2');}
        if(choice=='2'){reply('2');reply('2');reply('1');reply('2');reply('3');reply('1');}
        if(choice=='3'){reply('2');reply('1');reply('3');reply('3');reply('1');}
        if(choice=='4')reply('3');
        if(island->landing.atlas.home.phase!=Home::Wedding)return 249;
        reply('3');reply('1');reply('1');reply(choice=='4'?'2':'1');
        auto& home=island->landing.atlas.home;
        if(!home.learned||home.phase!=Home::CrewMenu||!saveGame(*island).empty())return 250;
        if(choice=='1'){
            if(!home.chatter())return 252;
            reply('3');
            if(home.chatter()||!home.invited||home.options().size()!=2)return 253;
        }
        if(choice=='2'){
            if(home.chatter()||home.options().size()!=2)return 254;
            reply('2');
            if(home.options().size()!=1)return 255;
        }
        if(choice=='3'){
            reply('2');reply('2');
            if(home.invited||home.options().size()!=1)return 201;
        }
        if(choice=='4'){run(4500);if(!home.invited||home.chatter())return 202;}
        island->key('1');
        if(choice=='4'){
            island->skip();
            if(island->music()!=&lookout::returnMusic)return 206;
            island->skip();
            if(island->music())return 207;
        }
        run(2000);
        if(int(island->location)!=83||home.active()||island->hero.pos.x!=80)return 203;
        if(!travel(173,110,83)||island->hero.pos.x!=173)return 204;
        auto arrival=saveGame(*island);
        if(arrival.empty()||lookout::loadGame(arrival.substr(0,arrival.find(" ROOT "))))return 205;
    }
    island=create(destinations[RootCliff]);island->draw();island->click({8,90});run(140);
    island->skip();island->skip();
    if(!island->landing.atlas.home.bottle||!lookout::loadGame(saveGame(*island)))return 251;
    using W=lookout::departure::Wedding;
    if(selector.hit({82,161})!=21)return 208;
    {
        island=create(destinations[WeddingStreet]);
        if(!island)return 260;
        island->draw();
        auto& wedding=island->landing.atlas.wedding;
        auto& text=island->landing.text;
        island->purse.balance=172;
        auto slots=island->inventorySlots();
        if(slots.size()!=2||slots[0].id!=497||slots[0].end!=243||
           slots[1].id!=783||slots[1].end!=296)return 261;
        island->click({181,163},true);
        if(!text.empty()||island->landing.selectedItem)return 261;
        island->key('l');island->key('2');
        if(text.empty()||text.current().text!=lookout::departure::lines.at("brig783")[1])return 261;
        island->skip();
        for(char first:{'1','2'}){
            island->key('u');island->key(first);island->key(first=='1'?'2':'1');
            if(text.empty()||text.current().text!=lookout::departure::lines.at("brig783")[3])return 261;
            island->skip();
        }
        island->key('g');island->click({242,152});
        if(island->landing.selectedItem!=497)return 262;
        island->key('u');island->click({175,166});island->click({296,166});
        if(island->landing.selectedItem||!text.empty())return 262;
        island->click({295,167});
        if(island->landing.selectedItem!=783)return 262;
        island->click({80,110});
        if(wedding.pending!=116||island->hero.path.empty())return 263;
        for(int i=0;i<120&&wedding.phase==W::Free;++i)island->step();
        if(wedding.phase!=W::StreetExit||!text.empty()||island->hero.pos!=isla::Point{299,128})return 264;
        for(int i=1;i<169;++i){
            run(1);
            if(wedding.phase!=W::StreetExit||wedding.tick!=i||!text.empty())return 265;
        }
        run(1);
        if(!wedding.streetClear||text.empty()||text.current().text!=lookout::departure::lines.at("free0075")[0])return 266;
        island->skip();
        auto copy=lookout::loadGame(saveGame(*island));
        if(!copy||!copy->landing.atlas.wedding.streetClear||!copy->landing.atlas.home.bottle)return 267;
    }
    {
        island=create(destinations[WeddingArch]);
        island->draw();
        island->click({160-island->screen.camera,76});
        auto& wedding=island->landing.atlas.wedding;
        for(int t=0;t<600&&wedding.phase!=W::Arch;++t)island->step();
        // LS 205 y EN 34. El control vuelve antes de terminar el paseo.
        for(int i=0;i<28;++i){
            if(wedding.phase!=W::Arch||island->location!=lookout::Location::ReturnStreet)return 269;
            auto& h=island->hero;
            if(h.pos.y!=88-std::min(i,16)||h.facing!=(i<19?isla::Back:isla::Left))return 269;
            if(wedding.stairs.scale!=(i<18?85-4*std::min(i,16):18))return 269;
            if(i==27&&h.pos.x!=155)return 269;
            for(int j=0;j<3;++j)island->step();
        }
        // Antes de la primera imagen, los dos botones aún señalan la vista anterior.
        if(!wedding.awaitingHighView)return 271;
        island->click({64,95});
        island->click({64,95},true);
        if(wedding.pending||wedding.door)return 271;
        for(isla::Point p: {isla::Point{762,129},{757,128},{752,128},{750,128}}){
            island->draw();
            if(wedding.awaitingHighView||wedding.phase!=W::Free||island->location!=lookout::Location::ReturnHigh||
               island->hero.pos!=p||island->hero.facing!=isla::Left||island->screen.camera!=480)return 270;
            run(3);
        }
    }
    for(char answer:std::string("1234")){
        island=create(destinations[WeddingDock]);if(!island)return 209;
        island->draw();island->click({answer=='1'?4:315,92});run(450);
        auto phase=[&]{return island->landing.atlas.wedding.phase;};
        if(phase()!=W::PierTalk||!saveGame(*island).empty())return 210;
        island->key(answer);run(800);
        if(!island->landing.atlas.wedding.pierClear||!travel(313,90,135))return 211;
        if(island->hero.pos!=isla::Point{437,108})return 211;
        island->draw();
        if(answer=='4'){
            island->click({430-island->screen.camera,81});run(20);
            if(island->landing.atlas.wedding.pending!=459||island->landing.text.empty())return 212;
        }else island->click({80,100});
        run(500);
        if(phase()!=W::Invitation)return 212;
        auto reply=[&](char n){island->key(n);run(1100);};
        if(answer=='2'){
            island->key(answer);
            bool away=false;
            for(int i=0;i<1100;++i){
                island->step();
                if(phase()==W::StepBack&&island->hero.pos==isla::Point{309,128})away=true;
            }
            if(!away||island->hero.pos!=isla::Point{299,128})return 268;
        }else reply(answer);
        if(answer=='1'){if(phase()!=W::Proof)return 213;reply('1');}
        if(answer!='3'){
            if(phase()!=W::Skin)return 214;
            if(answer=='4')reply('3');
            else {reply(answer);reply(answer);reply(answer);if(phase()!=W::Cap)return 215;reply(answer);}
        }
        if(!island->landing.atlas.wedding.streetClear||island->screen.camera!=160||!travel(0,76,134))return 216;
        if(island->music()!=&lookout::churchMusic)return 216;
        if(auto fresh=lookout::loadPlayerGame(saveGame(*island));
            !fresh||fresh->music()!=&lookout::churchMusic||fresh->musicOffset()!=-1)return 216;
        island->draw();
        // OC 447. Ir a sólo atraviesa la puerta abierta. El secundario alterna.
        for(int i=0;i<5;++i){
            bool right=i>=2;
            if(!travel(544-island->screen.camera,95,134,right)
               ||island->landing.atlas.wedding.door!=(i==2||i==4)
               ||island->hero.pos!=isla::Point{544,101})return 217;
            island->draw();
        }
        if(island->music()!=&lookout::churchMusic)return 217;
        island->draw();island->click({544-island->screen.camera,95});run(110);
        if(phase()!=W::Ceremony||island->music()!=&lookout::churchMusic)return 218;
        island->skip();
        if(answer!='4')island->key(answer);
        run(620);
        if(phase()!=W::Challenge||island->music()!=&lookout::shipMusic)return 219;
        reply(answer);
        if(phase()!=W::Governor)return 221;
        if(answer=='1')reply('1');
        reply(answer=='1'?'1':'2');
        if(!island->landing.atlas.wedding.askedMarriage)return 222;
        if(answer=='2')reply('1');
        reply(answer=='1'||answer=='2'?'1':'2');
        run(1500);
        if(phase()!=W::Free||!island->landing.atlas.wedding.revealed||!lookout::loadGame(saveGame(*island)))return 220;
    }
    using F=lookout::departure::Finale;
    {
        island=create(destinations[FinalBeer]);
        auto& f=island->landing.atlas.wedding.finale;
        auto& text=island->landing.text;
        auto& screen=island->screen;
        island->purse.balance=172;
        auto slots=island->inventorySlots();
        if(slots.size()!=2||slots[0].id!=497||slots[1].id!=907||
           slots[0].name!=U"172 doblones"||slots[1].name!=U"cerveza de raíz")return 1820;
        if(!slots[1].contains({176,160})||!slots[1].contains({257,167})||
           slots[1].contains({175,160})||slots[1].contains({258,167})||
           slots[1].contains({180,159})||slots[1].contains({180,168}))return 1821;
        island->key('l');island->key('1');
        if(text.empty()||text.current().text!=island->purse.look())return 1822;
        text.clear();island->key('l');island->key('2');
        if(text.empty()||text.current().text!=F::line("beer003C"))return 1823;
        text.clear();island->key('u');island->click({190,156});island->click({117,91});
        if(f.stage!=F::Ready||text.empty()||text.current().text!=lookout::replies::lines.at("other").front())return 1824;
        text.clear();
        island->key('u');island->click({257,167});
        if(f.selected!=907)return 1825;
        island->click({117,91},true);
        if(f.stage!=F::Spray||island->inventorySlots().at(1).id!=907)return 1826;
        f.start(F::Offer);
        island->draw();
        Navigator{}.draw(*island);
        if(screen.pixels[271]!=0xff121931)return 811;
        f.choose(1,text);
        for(auto key:{"end0263","end030A"}){
            if(text.empty()||text.current().text!=F::line(key))return 812;
            island->draw();
            auto before=std::make_unique<decltype(screen.pixels)>(screen.pixels);
            Navigator{}.draw(*island);
            if(screen.pixels[189*320+271]!=0xff121931||
               !std::equal(before->begin(),before->begin()+320*11,screen.pixels.begin()))return 813;
            text.advance();
        }
        f.start(F::Lesson);
        island->draw();
        Navigator{}.draw(*island);
        if(screen.pixels[271]!=0xff121931)return 814;
    }
    {
        island=create(destinations[FinalBeer]);
        grant(*island,1);
        island=lookout::loadGame(saveGame(*island));
        if(!island||!island->landing.atlas.home.withHerman)return 193;
        auto& ending=island->landing.atlas.wedding.finale;
        ending.start(F::StanCut);
        run(83);
        auto& speech=island->landing.text;
        if(speech.empty()||speech.current().text!=lookout::departure::lines.at("end03B2").front())return 194;
        island->skip();run(38);
        if(ending.stage!=F::HermanCut||speech.empty()||speech.current().pose!=4)return 195;
        run(1300);
        if(ending.stage!=F::Lesson)return 196;
    }
    if(selector.hit({31,162})!=22)return 223;
    for(std::string path:{"1654","21","22","23","24","25","31","32","33","34","4","5"}){
        island=create(destinations[FinalTalk]);if(!island)return 224;
        auto& f=island->landing.atlas.wedding.finale;
        auto old=saveGame(*island);
        auto restored=lookout::loadGame(old.substr(0,old.find(" FINALE ")));
        if(!restored||restored->landing.atlas.wedding.finale.stage!=F::Retort)return 225;
        for(char key:path){
            if(!f.menu()||key-'1'>=int(f.options().size()))return 226;
            island->key(key);run(900);
            if(f.menu()){
                auto reload=lookout::loadGame(saveGame(*island));
                if(!reload||reload->landing.atlas.wedding.finale.options()!=f.options())return 227;
            }
        }
        run(5000);
        auto trapped=lookout::loadGame(saveGame(*island));
        if(f.stage!=F::Trapped||!trapped||island->hero.pos!=isla::Point{247,102}||island->hero.facing!=isla::Back||
           trapped->hero.pos!=island->hero.pos||trapped->hero.facing!=isla::Back)return 228;
        island->click({70,75});run(36);
        if(f.stage!=F::Ready||island->hero.pos!=isla::Point{297,106}||island->hero.facing!=isla::Left)return 229;
        if(island->inventorySlots().size()!=1||island->inventorySlots().front().id!=497)return 1827;
        int previous=island->purse.balance;
        island->purse.spentFlags.fill(true);
        island->key('p');island->click({146,100});
        if(!f.coinsTaken||f.stage!=F::Ready||island->purse.balance!=previous+2)return 251;
        for(bool spent:island->purse.spentFlags)if(spent)return 252;
        auto coinsCopy=lookout::loadGame(saveGame(*island));
        if(!coinsCopy||!coinsCopy->landing.atlas.wedding.finale.coinsTaken)return 253;
        coinsCopy->key('p');coinsCopy->click({146,100});
        if(coinsCopy->purse.balance!=previous+2)return 254;
        // En (110,100) la selección de 924 precede a la de 927.
        coinsCopy->key('p');coinsCopy->click({110,108});
        if(coinsCopy->landing.atlas.wedding.finale.stage!=F::Retry||coinsCopy->purse.balance!=previous+2)return 255;
        if(path=="1654"){
            f.seed=F::initialSeed; // Misma secuencia que el acceso directo F8 Final 5.
            run(285);if(f.stage!=F::Retry)return 230;
            run(f.retryLength());if(f.stage!=F::Ready||f.site!=59)return 231;
            island->click({70,124});run(f.retryLength());
            if(f.stage!=F::Ready||f.site!=43)return 239;
            auto record=saveGame(*island);
            auto copy=lookout::loadGame(record);
            if(!copy||copy->landing.atlas.wedding.finale.site!=43||copy->landing.atlas.wedding.finale.seed!=f.seed)return 240;
            island->click({70,124});run(f.retryLength());
            if(f.stage!=F::Ready||f.site!=59||f.initialYard)return 241;
        }
        island->key('p');island->click({151,107});
        if(!f.beer)return 232;
        island=lookout::loadGame(saveGame(*island));if(!island)return 233;
        auto& last=island->landing.atlas.wedding.finale;
        island->key('u');island->click({190,163});island->click({117,91});
        if(last.stage!=F::Spray||!saveGame(*island).empty())return 234;
        for(int i=0;i<3200;i++){island->step();if(path=="1654"&&i%4==0)island->draw();}
        if(!last.repeated||last.stage!=F::Offer||!lookout::loadGame(saveGame(*island)))return 235;
        auto checkCue=[&](){
            auto record=saveGame(*island);
            auto at=record.find(" @CUE ");
            if(at==std::string::npos)return false;
            auto reloaded=lookout::loadGame(record);
            if(!reloaded||island->music()!=reloaded->music()||island->musicOffset()!=reloaded->musicOffset())return false;
            auto sky=record.find(" @SKY ");
            if(sky==std::string::npos||!lookout::loadGame(record.substr(0,sky)+"\n"))return false;
            if(lookout::loadGame(record.substr(0,sky)+" @SKY 0 0 0 10 0 0 0 0 0 0 0 2 0 0\n"))return false;
            auto player=lookout::loadPlayerGame(record);
            if(!player||island->music()!=player->music()||player->musicOffset()!=0)return false;
            auto legacy=lookout::loadGame(record.substr(0,at)+"\n");
            if(!legacy||legacy->musicOffset()!=0||lookout::loadGame(record.substr(0,at)+" @CUE -1\n"))return false;
            auto copy=last;
            auto rng=island->training.record.scriptRandom;
            auto& again=reloaded->landing.atlas.wedding.finale;
            for(int i=0;i<225;++i){
                std::ostringstream a,b;
                lookout::writePortraitSky(a,copy);lookout::writePortraitSky(b,again);
                if(a.str()!=b.str()||rng!=reloaded->training.record.scriptRandom)return false;
                copy.updateSky(rng);again.updateSky(reloaded->training.record.scriptRandom);
            }
            return true;
        };
        if(!checkCue())return 238;
        island->key(path=="4"?'2':'1');run(2100);
        if(last.stage!=F::Lesson||!checkCue())return 236;
        island->key(path=="4"?'2':path=="5"?'3':'1');run(6500);
        if(last.stage!=F::Complete||!lookout::loadGame(saveGame(*island)))return 237;
    }
    return failed;
}
