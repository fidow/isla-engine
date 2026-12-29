// Reproduce únicamente el estado visual de una muestra de la partida real.
#include "game/partida.hpp"
#include <iostream>
#include <memory>
#include <string_view>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

namespace {
using namespace lookout;
struct Sample {
    int active=0, x=0, y=0, facing=0, pose=0, frame=0, box=0;
    void read(isla::Actor& actor) {
        std::cin >> active >> x >> y >> facing >> pose >> frame >> box;
        actor.pos={x,y};
        actor.facing=isla::Direction(facing);
        actor.pose=pose>5 ? pose : 0;
        actor.tick=0;
        actor.walkFrame=frame;
        actor.path.clear();
        if (pose==2) actor.path.push_back({x,y});
    }
};
}

int main(int argc, char** argv) {
#ifdef _WIN32
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    using namespace lookout;
    auto world=std::make_unique<Coast>();
    auto& g=*world;
    g.key('v');
    if (argc==2 && std::string_view(argv[1])=="--puerta") {
        g.location=Location::Bar;
        g.screen.camera=320;
        g.hero.pos={475,138};
        g.hero.facing=Left;
        g.service.reset(0,0);
        g.service.phase=2;
        g.service.open=true;
        g.service.cook.pos={266,135};
        g.service.waitBehindCurtain();
        g.click({284,92});
        for (int t=1;t<=90;++t) {
            g.step();
            if (t%3==0 || g.location!=Location::Bar)
                std::cout << t << ' ' << int(g.location) << ' ' << g.hero.pos.x << ' '
                          << g.hero.pos.y << ' ' << int(g.hero.facing) << ' '
                          << g.hero.walkFrame << ' ' << g.service.crossing << '\n';
            if (g.location==Location::Kitchen) return 0;
        }
        return 3;
    }
    int room=0, tick=0, epoch=0;
    while (std::cin >> room >> g.screen.camera >> tick >> epoch) {
        if (room==79 || room==81 || room==82) {
            g.barTalk={};
            const auto guest=room==79 ? tavern::Guest::Mancomb :
                             room==81 ? tavern::Guest::Estevan : tavern::Guest::Vendor;
            g.barTalk.begin(guest,g.town);
            if (tick==0) {
                for (int i=0;i<600 && !g.barTalk.pages.empty();++i) g.barTalk.step();
                if (!g.barTalk.pages.empty()) return 4;
                for (int i=0;i<12;++i) g.barTalk.step();
            } else {
                g.barTalk.pages.clear();
                g.barTalk.pages.say(Voice::Other,U"",tick,3,-1);
                g.barTalk.estevanLayer=epoch!=0;
            }
            g.barTalk.drawPortrait(g.screen);
            std::cout.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*144*4);
            g.barTalk.close();
            continue;
        }
        if (room!=28 && room!=41) return 1;
        g.location=Location(room);
        Sample player, cook, bird, leaders;
        player.read(g.hero);
        cook.read(g.service.cook);
        bird.read(g.food.bird);
        leaders.read(g.town.pirates);
        std::array<int,903> on{};
        int count=0;
        std::cin >> g.food.elevation >> count;
        for (int i=0,id=0;i<count;++i) {
            std::cin >> id;
            on.at(id)=1;
        }
        if (!std::cin) return 2;
        g.doorOpen=on[322];
        g.service.open=room==28 ? on[323] : on[894];
        g.service.phase=cook.active ? 2 : 0;
        g.service.cookPath.trail.current=cook.box==255 ? -1 : cook.box;
        g.service.crossing=player.box==10;
        g.service.player.trail.current=player.box;
        g.town.fire=on[325] ? 325 : on[326] ? 326 : 327;
        g.town.diners.pirate=on[368] ? 368 : 369;
        for (int i=0;i<9;++i)
            g.town.diners.poses[i]=on[342+3*i]+2*on[343+3*i];
        g.town.pirates.tick=tick;
        g.town.leadersAt=epoch;
        g.food.place={on[331],on[333],on[378]};
        g.food.time=3*(on[899]+2*on[900]);
        g.food.outside=on[324];
        g.food.air=on[902] ? 1 : 0;
        g.food.gullSeen=bird.active;
        g.food.leaving=bird.active && on[378];
        g.food.bird.tick=std::max(0,bird.frame)*3;
        g.draw();
        std::cout.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*144*4);
    }
}
