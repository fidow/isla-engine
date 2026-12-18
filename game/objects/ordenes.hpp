#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include <utility>

namespace lookout {
// SC 2, 0000–003A. Compara los objetos, incluso si cambia el verbo.
struct OrderHistory {
    int reversals=0,first=0,second=0;

    // Devuelve true al encadenar la respuesta genérica de SC 3.
    bool submit(int a,int b){
        if(first!=b||second!=a)reversals=0;
        else if(++reversals>3){
            reversals=0;
            if(first)return true;
        }
        first=a;second=b;
        return false;
    }

    static bool forwardsUse(int id){
        switch(id){
            case 333:case 410:case 497:case 630:case 683:case 889:case 890:return true;
            default:return false;
        }
    }

    // Los dos verbos de objeto solo reenvían la orden con los argumentos invertidos.
    bool mutualUse(int a,int b){
        if(a==b||!forwardsUse(a)||!forwardsUse(b))return false;
        while(!submit(a,b))std::swap(a,b);
        return true;
    }
};

// SC 13. SC 1 lo carga pero no se ha identificado una llamada de inicio.
// El propietario de la escena puede activarlo explícitamente y compartir su azar.
struct OrderReset {
    static constexpr int period=isla::ScriptClock::delay(60);
    int remaining=0;

    void start(){remaining=period;}
    void stop(){remaining=0;}
    void step(OrderHistory& orders,isla::ScriptRandom& random){
        if(!remaining||--remaining)return;
        random(11);
        orders.reversals=0;
        remaining=period;
    }
};
}
