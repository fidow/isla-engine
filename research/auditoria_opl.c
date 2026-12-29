/* Adaptador de laboratorio para medir efectos puntuales en un emulador OPL.
   Se enlaza solo en la biblioteca de investigación, fuera del motor. */
#include "opl3.h"
#if defined(_WIN32)
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif

static int render(const uint32_t *writes, uint32_t count, uint32_t frames,
                  int16_t *out, int buffered) {
    opl3_chip chip;
    uint32_t cursor = 0;
    OPL3_Reset(&chip, 44100);
    while (count--) {
        uint32_t at = *writes++, reg = *writes++, value = *writes++;
        if (at < cursor || at > frames || reg > 255 || value > 255) return 1;
        if (at != cursor)
            OPL3_GenerateStream(&chip, out + 2 * cursor, at - cursor);
        if (buffered)
            OPL3_WriteRegBuffered(&chip, (uint16_t)reg, (uint8_t)value);
        else
            OPL3_WriteReg(&chip, (uint16_t)reg, (uint8_t)value);
        cursor = at;
    }
    if (cursor < frames)
        OPL3_GenerateStream(&chip, out + 2 * cursor, frames - cursor);
    return 0;
}

EXPORT int measure_effects(const uint32_t *writes, uint32_t count,
                           uint32_t frames, int16_t *out) {
    return render(writes, count, frames, out, 0);
}

/* La vía inmediata agrupa las escrituras de una interrupción. La vía con
   búfer deja que el chip lea los cortes anteriores a un nuevo ataque. */
EXPORT int measure_effects_clocked(const uint32_t *writes, uint32_t count,
                                   uint32_t frames, int16_t *out) {
    return render(writes, count, frames, out, 1);
}
