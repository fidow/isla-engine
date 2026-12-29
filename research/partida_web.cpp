// Ruta reproducible del mirador a la taberna. Se usan órdenes del juego.
#include "game/partida.hpp"
#include "game/cinematics/prologo.hpp"
#include <iostream>
#include <memory>
#include <string_view>

int main(int argc, char** argv) {
    using namespace lookout;
    if (argc == 2 && std::string_view(argv[1]) == "--prologo") {
        prologue::Opening opening;
        opening.start();
        int last = -1;
        while (opening.active()) {
            const int card = opening.current();
            if (card != last && card >= 0)
                std::cout << opening.tick << ' ' << card << ' ' << prologue::cards[card].y << '\n';
            last = card;
            opening.step();
        }
        std::cout << prologue::Opening::length << " -1 -1\n";
        return 0;
    }
    auto owned = std::make_unique<Coast>();
    auto& game = *owned;
    int tick = 0, page = 0;
    std::u32string last;
    auto record = [&](int section, int local) {
        const auto& g = game.hero;
        if (!game.line.empty() && game.line != last) ++page;
        last = game.line;
        int voice = game.speaker == &g ? 1 : (game.speaker == &game.guard ? 2 : 0);
        std::cout << tick << ' ' << section << ' ' << local << ' ' << int(game.location)
                  << ' ' << g.pos.x << ' ' << g.pos.y << ' ' << int(g.facing)
                  << ' ' << g.pose << ' ' << g.walkFrame << ' ' << int(game.guard.facing)
                  << ' ' << game.screen.camera << ' ' << voice << ' ' << game.remaining
                  << ' ' << (game.line.empty() ? 0 : page) << ' ' << game.doorOpen
                  << ' ' << (game.location != Location::Chapter && (game.freeWalk || game.openingScene.done()))
                  << ' ' << (g.path.empty() && !game.pending && !game.talk.active())
                  << '\n';
    };
    auto run = [&](int section, int count) {
        for (int i = 1; i <= count; ++i) {
            game.step();
            ++tick;
            record(section, i);
        }
    };
    auto action = [&](int section,int x,int y,bool secondary,int count) {
        game.click({x,y},secondary);
        run(section, count);
    };
    record(0,0);
    for (int i = 1; game.location == Location::Lookout && i <= 2500; ++i) {
        game.step();
        record(0, ++tick);
    }
    if (game.location != Location::Chapter) return 1;
    run(1, game.chapterTicks);
    if (game.location != Location::Dock) return 2;
    run(2, 450);
    for (int i = 3; i <= 6; ++i) action(i,250,128,false,150);
    action(7,715-game.screen.camera,100,true,100);
    if (!game.doorOpen) return 3;
    action(8,715-game.screen.camera,100,false,180);
    if (game.location != Location::Bar || game.screen.camera != 0) return 4;
    action(9,313,65,false,300);
    return 0;
}
