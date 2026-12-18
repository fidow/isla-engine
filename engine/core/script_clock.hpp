#pragma once

namespace isla {
// El contador original suma una unidad cada cuatro pulsos del reloj.
// En el motor, dos unidades nominales equivalen a un paso de 30 Hz.
struct ScriptClock {
    static constexpr int normal=6;
    static constexpr int cycles(int count,int interval=normal){
        return (count*interval+1)/2;
    }
    // 00423 y 0A3DB. Los mensajes avanzan al llegar a cero.
    static constexpr int message(int characters,int increment=3){
        const int units=60+characters*increment;
        return cycles((units+normal-1)/normal);
    }
    // 07155–07163. Con cero aún se espera. El guion vuelve a estar listo
    // al primer ciclo que deja el contador de 32 bits por debajo de cero.
    static constexpr int delay(int units,int interval=normal){
        return cycles(units/interval+1,interval);
    }
};

// Preferencia de lectura de la sesión, compartida al cambiar de partida o sala.
// El contador ya cargado se conserva hasta que se presenta la página siguiente.
class TextSpeed {
    static inline thread_local int increment=3;
public:
    static int level(){return 9-increment;}
    static void change(int direction){
        if(direction>0&&increment>0)--increment;
        if(direction<0&&increment<9)++increment;
    }
    static int ticks(int characters){return ScriptClock::message(characters,increment);}
};
}
