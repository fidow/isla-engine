// Sonda para medir efectos AD clásicos. No vuelca muestras ni admite partituras.
#include "game/debug.hpp"
#include <cstdio>
#include <memory>
#include <string_view>

using namespace lookout;
using namespace isla::audio;

constexpr int stepSamples = sampleRate / 30;
static_assert(stepSamples == 1470);

static int soundId(int index) {
    return index < 52 ? index + 1 : index + 2;
}

static void active(const Effects& fx) {
    int ids[3]{};
    for (int i = 0; i < int(std::size(sounds::bank)); ++i) {
        auto effect = sounds::bank[i];
        if (fx.playing(*effect)) ids[effect->group] = soundId(i);
    }
    for (int id : ids) std::printf("%d ", id);
}

static void measure(Effects& fx) {
    active(fx);
    int first = -1, last = -1, crossings = 0;
    double peak = 0, prior = 0;
    double energy[10]{};
    for (int i = 0; i < stepSamples; ++i) {
        double value = fx.sample(), level = std::abs(value);
        if (!std::isfinite(level)) std::exit(3);
        if (level > 1e-4) {
            if (first < 0) first = i;
            last = i;
        }
        if (i && (value > 0) != (prior > 0)) ++crossings;
        prior = value;
        peak = std::max(peak, level);
        energy[i / 147] += value * value;
    }
    active(fx);
    std::printf("%d %d %d %.10g", first, last, crossings, peak);
    for (auto bin : energy) std::printf(" %.10g", std::sqrt(bin / 147));
    std::puts("");
}

static int replay() {
    int steps, commands;
    while (std::scanf("%d%d", &steps, &commands) == 2) {
        if (steps < 1 || steps > 9000 || commands < 0 || commands > 90000) return 1;
        Effects effects;
        int now = 0;
        while (commands--) {
            int at, id;
            if (std::scanf("%d%d", &at, &id) != 2 || at < now || at >= steps ||
                id < -71 || id > 71 || !id || std::abs(id) == 53) return 2;
            for (; now < at; ++now) measure(effects);
            int index = std::abs(id) - 1 - (std::abs(id) > 53);
            auto& effect = *sounds::bank[index];
            if (id > 0) effects.play(effect);
            else effects.stop(effect);
        }
        for (; now < steps; ++now) measure(effects);
    }
    return 0;
}

static void flight(int jump, int steps) {
    auto game = std::make_unique<Coast>();
    game->key('v');
    game->location = Location::Kitchen;
    game->food.enter();
    game->food.jumps = jump;
    game->food.gullSeen = game->food.outside = true;
    game->hero.path.clear();
    game->hero.pos = galley::approach902;
    game->training.record.scriptRandom = {};
    for (int t = 0; t < steps; ++t) {
        game->step();
        measure(game->effects);
    }
}

static int ambient() {
    auto game = std::make_unique<Coast>();
    game->key('v');
    game->location = Location::Kitchen;
    game->food.enter();
    game->hero.path.clear();
    game->hero.pos = galley::approach894;
    auto& rng = game->training.record.scriptRandom;
    int delay, cycles;
    if (std::scanf("%u%u%d%d", &rng.first, &rng.second, &delay, &cycles) != 4 ||
        cycles < 1 || cycles > 5000 || delay < 0 || delay > 24 || delay % 6) return 4;
    game->food.bubbleDelay = 1 + delay / 2;
    for (int t = 0; t < 3 * cycles; ++t) {
        game->step();
        std::printf("%u %u %d ", rng.first, rng.second, game->food.bubbleDelay);
        measure(game->effects);
    }
    return 0;
}

// La propia sala selecciona la pista que ya tiene instalada el juego. La sonda
// solo devuelve duración y niveles agregados, sin exportar audio ni eventos.
static int measureBar() {
    auto game = std::make_unique<Coast>();
    game->key('v');
    game->location = Location::Bar;
    const auto* score = game->music();
    if (score != &barMusic || !score->loop) return 5;
    Synth playback;
    playback.start(score);
    auto first = score->at(Score::lead + score->period);
    auto both = score->at(Score::lead + 2 * score->period);
    int start = -1;
    double peak = 0, power = 0;
    float block[256];
    for (int i = 0; i < both; i += 256) {
        int samples = std::min(256, int(both - i));
        game->effects.render(playback, std::span<float>(block, samples));
        for (int j = 0; j < samples; ++j) {
            double level = std::abs(block[j]);
            if (start < 0 && level > 0.0003) start = i + j;
            peak = std::max(peak, level);
            power += level * level;
        }
    }
    if (start < 0 || !std::isfinite(power)) return 6;
    std::printf("%d %lld %lld %.10g %.10g\n", start, first, both - first, peak,
                std::sqrt(power / both));
    return 0;
}

int main(int argc, char** argv) {
    if (argc != 2) return 1;
    std::string_view mode = argv[1];
    if (mode == "--effects") return replay();
    if (mode == "--ambient") return ambient();
    if (mode == "--bar") return measureBar();
    if (mode == "--kitchen") {
        int jump = 0;
        for (int cycles : {11, 22, 46, 68, 90}) flight(jump++, 1 + 3 * (cycles - 1));
        return 0;
    }
    return 1;
}
