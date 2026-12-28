// Pareja de contraste_mirador.py. Tráfico y repintado al cambiar de encuadre.
#include "game/debug.hpp"
#include <algorithm>
#include <iostream>
#include <string_view>

// El fotograma tras el primer desplazamiento debe ser el de la misma
// partida sin texto, incluida la franja que acaba de entrar en pantalla.
static bool movedFrame(bool dock, int dx) {
    using namespace lookout;
    const auto& stop = debug::destinations[dock ? debug::DockStart : debug::StreetStart];
    auto game = debug::create(stop);
    auto clean = debug::create(stop);
    if (!game || !clean) return false;
    const int left = dock ? 144 : 80;
    for (auto* view : {game.get(), clean.get()}) {
        view->screen.camera = left;
        view->hero.pos = {left + (dx > 0 ? 256 : 72), 132};
        view->followCamera = {};
    }
    auto& pages = game->talk.pages;
    pages.say(Voice::Player, U"Primera", 0, 90);
    pages.say(Voice::Player, U"Segunda", 0, 90);
    auto equal = [&]() {
        game->draw();
        clean->draw();
        const auto& pixels = game->screen.pixels;
        return std::equal(pixels.begin(), pixels.begin() + 320*144, clean->screen.pixels.begin());
    };
    if (equal()) return false;
    game->step();
    clean->step();
    return game->screen.camera == left + dx && clean->screen.camera == left + dx
        && game->followCamera.moved && pages.remainingPages() == 1
        && pages.current().text == U"Segunda" && pages.current().duration == 90 && equal();
}

static int poster() {
    using namespace lookout;
    for (int i = 0; i < 128; ++i) {
        auto game = debug::create(debug::destinations[debug::DockStart]);
        if (!game) return 12;
        auto& memory = game->barTalk.memory;
        game->plunge.hasLetter = (i & 1) != 0;
        game->heardAbduction = (i & 2) != 0;
        memory.trials.at(int(tavern::Trial::Idol)) = tavern::Progress((i >> 2) & 3);
        memory.knowsRejection = (i & 16) != 0;
        memory.heardChuck = (i & 32) != 0;
        game->training.trained = (i & 64) != 0;
        game->draw();
        game->click({268 - game->screen.camera, 100}, true);
        auto& pages = game->talk.pages;
        for (int tick = 0; tick < 150 && pages.empty(); ++tick) game->step();
        if (pages.empty()) return 13;
        const char* key = nullptr;
        for (auto k : {"posterRescue", "posterLove", "posterChuck", "posterPirate", "posterElection"})
            if (pages.current().text == pier::lines.at(k).front()) key = k;
        if (!key) return 14;
        for (const auto& text : pier::lines.at(key)) {
            if (pages.empty() || pages.current().text != text || pages.current().voice != Voice::Player)
                return 15;
            game->click({15,15});
            game->step();
        }
        if (!pages.empty()) return 16;
        std::cout << key << '\n';
    }
    return 0;
}

int main(int argc, char** argv) {
    if (argc == 2 && std::string_view(argv[1]) == "--cartel") return poster();
    for (bool dock : {false, true})
        for (int dx : {-8, 8})
            if (!movedFrame(dock, dx)) return 8 + int(dock)*2 + int(dx > 0);
    using lookout::FootTraffic;
    unsigned first, second;
    int trials;
    while (std::cin >> trials >> first >> second) {
        FootTraffic t;
        const bool enabled = trials < 3;
        if (enabled) {
            // Interrumpir una espera con otro peatón aún en ruta.
            t.next = 2;
            t.delay = 1;
            auto& walker = t.walkers[1];
            walker.source = 453;
            walker.target = 459;
            walker.begin();
            for (int i = 0; i < 128 && walker.phase != FootTraffic::Passer::Crossing; ++i)
                walker.step();
            if (walker.phase != FootTraffic::Passer::Crossing) return 1;
        }
        t.rolls = {first, second};
        for (int i = 0; i < 500; ++i) {
            auto age = t.walkers[1].age;
            t.step(enabled, true);
            if (!i && enabled && (t.walkers[1].age <= age || !t.walkers[1].active())) return 2;
            if (t.interrupted != enabled || t.delay || t.next ||
                t.rolls.first != first || t.rolls.second != second) return 3;
        }
        for (const auto& p : t.walkers) if (p.active()) return 4;
        t.step(enabled);
        if (t.interrupted || t.next) return 5;
        int delay = t.delay;
        std::cout << delay << ' ' << t.rolls.first << ' ' << t.rolls.second << ' ';
        if (delay < 0 || delay > 483) return 6;
        for (int i = 0; i < delay; ++i) {
            if (t.walkers[0].active()) return 7;
            t.step(enabled);
        }
        std::cout << (t.walkers[0].active() ? FootTraffic::firstActor : 0) << '\n';
    }
}
