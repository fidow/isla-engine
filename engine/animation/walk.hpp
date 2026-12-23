#pragma once
#include "engine/animation/actor.hpp"
#include "engine/navigation/stride.hpp"

namespace isla {
// Interpolación de tramos a escala fija. La ruta ya contiene los pasos entre zonas.
struct WalkCycle {
    Stride leg;
    int phase=0;

    int arrival=-1,turnTicks=0;
    bool keepFrame=false;

    // Una nueva orden cambia la trayectoria, pero no reinicia el reloj.
    int elapsedInCycle()const{
        if(turnTicks)return 3-turnTicks;
        return phase<0?3+phase:phase%3;
    }
    void redirect(Actor& actor,int facing,bool stationary,Point speed={8,2}){
        int elapsed=elapsedInCycle();
        bool walking=keepFrame||phase>=3||phase<0;
        *this={};
        arrival=facing;
        // BD0C cambia la meta sin reiniciar la acción si continúa la marcha.
        keepFrame=walking&&!stationary&&actor.walkFrame>=0&&!actor.gesture.sinceWalk;
        if(!keepFrame)actor.walkFrame=-1;
        if(stationary)turnTicks=3-elapsed;
        else if(elapsed&&!actor.path.empty()){
            leg.begin(actor.pos,actor.path.front(),speed);
            if(!keepFrame)actor.walkFrame=0;
            phase=elapsed;
        }
    }

    static Direction heading(Point velocity){
        Direction target=velocity.x>0?Right:Left;
        if(3*std::abs(velocity.y)>std::abs(velocity.x))
            target=velocity.y>0?Front:Back;
        return target;
    }
    static Direction turnToward(Direction facing,Direction target){
        // La media vuelta horizontal pasa por el frente. La vertical es asimétrica.
        if((facing==Left&&target==Right)||(facing==Right&&target==Left))return Front;
        if(facing==Front&&target==Back)return Right;
        if(facing==Back&&target==Front)return Left;
        return target;
    }

    static Direction turn(Direction facing,Point velocity,int flags=0){
        // C96E. Inversiones de los ejes y orientaciones forzadas al caminar.
        if(flags&8)velocity.x=-velocity.x;
        if(flags&16)velocity.y=-velocity.y;
        switch(flags&7){
        case 1:return velocity.x>0?Right:Left;
        case 2:return velocity.y>0?Front:Back;
        case 3:return Left;
        case 4:return Right;
        case 5:return Back;
        case 6:return Front;
        }
        return turnToward(facing,heading(velocity));
    }

    // C014 comprueba el fin del giro un ciclo después de mostrar la pose.
    template<class Scale,class Flags>
    void stepTo(Actor& actor,Scale scale,Point speed,Flags flags){
        if(turnTicks){
            ++actor.tick;
            if(--turnTicks)return;
            if(actor.facing==arrival)return;
            actor.facing=turnToward(actor.facing,Direction(arrival));
            actor.tick=0;
            updateLayers(actor,3);
            turnTicks=3;
            return;
        }
        bool moving=!actor.path.empty();
        stepScaled(actor,scale,true,speed,flags);
        if(moving&&actor.path.empty()&&arrival>=0&&heading(leg.velocity)!=arrival)
            turnTicks=3;
    }

    static void updateLayers(Actor& actor,int action){
        actor.gesture.sinceWalk=false;
        auto found=actor.costume.actions.find(action*4+int(actor.facing));
        if(found==actor.costume.actions.end())return;
        for(const auto& track:found->second){
            if(track.pause)actor.pausedLayers|=1u<<track.layer;
            else if(!track.frames.empty()&&track.frames.front()==-2)
                actor.pausedLayers&=~(1u<<track.layer);
            else if(actor.gesture.action)
                actor.gesture.replaced|=1u<<track.layer;
        }
    }

    void step(Actor& actor,int scale=255){
        stepScaled(actor,[scale]{return scale;},false);
    }
    template<class Scale>
    void stepScaled(Actor& actor,Scale scale,bool waitOnShortLeg=true){
        stepScaled(actor,scale,waitOnShortLeg,{8,2},[]{return 0;});
    }
    template<class Scale,class Flags>
    void stepScaled(Actor& actor,Scale scale,bool waitOnShortLeg,Point speed,Flags flags){
        ++actor.tick;
        if(actor.gesture.action)++actor.gesture.steps;
        if(actor.path.empty()){phase=0;return;}
        // El último tramo resuelto al iniciarse conserva la orden hasta
        // el siguiente ciclo, cuando se selecciona la pose de reposo.
        if(phase<0){
            if(++phase==0){
                actor.path.pop_front();
                actor.walkFrame=-1;actor.tick=0;
                updateLayers(actor,3);
            }
            return;
        }
        if(!phase){
            leg.begin(actor.pos,actor.path.front(),speed);
            if(!keepFrame)actor.walkFrame=0;
        }
        if(++phase%3)return;
        bool firstStep=phase==3,restart=firstStep&&!keepFrame;
        keepFrame=false;
        for(;;){
            auto facing=actor.facing;
            auto factor=scale(); // El cambio de zona afecta también a la orientación.
            actor.facing=turn(actor.facing,leg.velocity,flags());
            if(actor.facing!=facing){
                restart=true;
                actor.gesture.steps=0;
            }
            if(restart)updateLayers(actor,2);
            actor.pos=leg.advance(actor.pos,factor);
            // La última zancada sigue visible hasta la orden de reposo.
            // También se reinicia al girar y completar el tramo en un ciclo.
            auto frame=restart?0:actor.walkFrame+1;
            if(actor.pos!=leg.to){
                actor.walkFrame=frame;
                return;
            }
            if(waitOnShortLeg&&firstStep&&actor.path.size()==1){
                actor.walkFrame=frame;
                phase=-3;
                return;
            }
            actor.path.pop_front();
            if(actor.path.empty()){
                phase=0;actor.walkFrame=-1;actor.tick=0;
                updateLayers(actor,3);
                return;
            }
            if(actor.path.size()==1&&actor.path.front()==actor.pos){
                // Llegada al destino en el propio borde. No hay un giro adicional.
                actor.walkFrame=frame;
                phase=-3;
                return;
            }
            // Al reanudar la ruta, DOS repite la acción de marcha si la última
            // orden de animación fue empezar o terminar una frase.
            if(actor.gesture.sinceWalk)restart=true;
            // Al alcanzar una frontera se da el primer paso del tramo siguiente
            // en el mismo ciclo, con ambos restos reiniciados.
            leg.begin(actor.pos,actor.path.front(),speed);
            firstStep=true;
        }
    }
};
}
