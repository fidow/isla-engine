// Sonda de diagnóstico. Se compila aparte contra recursos.hpp de la versión probada.
#include "game/cinematics/sonidos_barco.hpp"
#include <cstdio>
#include <iostream>
#include <string_view>

using namespace isla::audio;
using namespace lookout::sounds;

static int phases() {
    for (auto sound : bank) {
        for (int irq = 0; irq < 4; ++irq) {
            Effects fx;
            int samples = (irq * sampleRate * 2521 + 1193181) / 1193182;
            for (int i = 0; i < samples; ++i) fx.sample();
            if (!fx.play(*sound)) return 1;
            int first = 0;
            while (first < 1024 && std::abs(fx.sample()) <= 1e-8) ++first;
            if (first == 1024) return 2;
            std::printf("%d %d\n", samples, first);
        }
    }
    return 0;
}

static int pour() {
    // SC 67, ambas celdas. La orden de parada llega 45 pasos tras el inicio.
    constexpr int stop = 45*(sampleRate/30);
    for (int irq = 0; irq < 4; ++irq) {
        Effects fx;
        int skip = (irq * sampleRate * 2521 + 1193181) / 1193182;
        for (int i = 0; i < skip; ++i) fx.sample();
        if (!fx.play(effect0047)) return 8;
        int first = -1, last = -1, above = -1, active = 0;
        for (int i = 0; i < stop; ++i) {
            active += fx.playing(effect0047);
            double value = std::abs(fx.sample());
            if (!std::isfinite(value)) return 9;
            if (value > 0) last = i;
            if (value > 1e-8 && first == -1) first = i;
            if (value > 1e-4) above = i;
        }
        fx.stop(effect0047);
        if (fx.active() || fx.sample() != 0) return 10;
        std::printf("%d %d %d %d %d\n", first, above, last, active, stop);
    }
    return 0;
}

static int cycles() {
    // Mismo orden de control que --trace en tests/efectos.cpp. La sonda Python
    // elige cuánto observar según la recurrencia del controlador de referencia.
    int index, count;
    while (std::cin >> index >> count) {
        if (index < 0 || size_t(index) >= std::size(bank) || count <= 0) return 3;
        fx::Group group;
        group.start(*bank[index]);
        unsigned random = 1;
        for (int t = 0; t < count; ++t) {
            group.tick(random);
            if (!group.effect) return 4;
            for (auto& c : group.channels) {
                if (!c.line) std::printf(" -");
                else {
                    std::printf(" %d,%d,%d,%d,%d,%d,%d,%d,%d", c.pending ? 1 : 2,
                        c.values[0], c.patch().high | 32, c.values[1], c.values[2],
                        c.values[3], c.values[4], c.values[5], int(c.age == 0));
                    ++c.age;
                }
            }
            std::puts("");
        }
    }
    return 0;
}

static int ship() {
    using lookout::Location;
    struct Scene { Location room; bool working; int steps; };
    for (auto scene : {Scene{Location::Brig, false, 300},
                       Scene{Location::Hull, false, 150},
                       Scene{Location::Hull, true, 90}}) {
        lookout::departure::ShipSounds ambient;
        Effects fx;
        auto active = [&]() {
            unsigned mask = 0;
            for (int i = 0; i < int(std::size(bank)); ++i)
                if (fx.playing(*bank[i])) {
                    const int id = i < 52 ? i + 1 : i + 2;  // 53 es una partitura.
                    if (id < 51 || id > 58) return 0x100u;
                    mask |= 1u << (id - 51);
                }
            return mask;
        };
        for (int t = 0; t < scene.steps; ++t) {
            ambient.step(scene.room, false, scene.working, fx);
            auto before = active();
            double power = 0, peak = 0;
            for (int i = 0; i < sampleRate/30; ++i) {
                double sample = fx.sample();
                if (!std::isfinite(sample)) return 5;
                power += sample * sample;
                peak = std::max(peak, std::abs(sample));
            }
            std::printf("%u %u %.9g %.9g\n", before, active(), peak, power);
        }
    }
    return 0;
}

int main(int argc, char** argv) {
    if (argc != 2) return 6;
    if (std::string_view(argv[1]) == "--fases") return phases();
    if (std::string_view(argv[1]) == "--vertido") return pour();
    if (std::string_view(argv[1]) == "--ciclos") return cycles();
    if (std::string_view(argv[1]) == "--barco") return ship();
    return 7;
}
