#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"

namespace lookout {
// Los menús que consultan Var[193] consumen un valor al abrir la lista
// y tras cada ciclo completo sin respuesta. Seis unidades de 60 Hz.
struct ReplyWait {
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    int remaining=0;
    void open(isla::ScriptRandom& draw){
        draw(2);
        remaining=cycle;
    }
    void step(isla::ScriptRandom& draw){
        if(!remaining||!--remaining)open(draw);
    }
};
}
