#pragma once
#include <algorithm>
#include "engine/core/script_clock.hpp"

namespace isla {
// El borde izquierdo y la posición del actor se expresan en píxeles de sala.
struct FollowCamera {
    static constexpr int strip=8,center=160,period=ScriptClock::cycles(1);
    bool tracking=false;
    int wait=0;
    // A2DD y 4442. El último avance también ocupa un ciclo completo.
    bool moved=false;

    static int initial(int x,int width){
        return std::clamp(x/strip*strip-center,0,width-2*center);
    }
    void step(int& left,int x,int width){
        stepWithin(left,x,0,width-2*center);
    }
    void stepWithin(int& left,int x,int minLeft,int maxLeft){
        if(wait){--wait;return;}
        moved=false;
        // 157E–159D. Al cambiar RoomScroll se avanza hacia el nuevo
        // límite, incluso si el actor ya está dentro de la ventana.
        if(left<minLeft||left>maxLeft){
            left+=std::clamp(std::clamp(left,minLeft,maxLeft)-left,-strip,strip);
            moved=true;
            wait=period-1;
            return;
        }
        int column=x/strip-left/strip;
        if(!tracking&&column>=10&&column<=30)return;
        int target=std::clamp(x/strip*strip-center,minLeft,maxLeft);
        int delta=std::clamp(target-left,-strip,strip);
        left+=delta;
        moved=delta!=0;
        tracking=(left+center)/strip!=x/strip;
        wait=period-1;
    }
    // Un desplazamiento ordenado espera un ciclo tras mostrar la última franja.
    static bool pan(int& left,int target,int tick){
        if(tick%period)return false;
        if(left==target)return true;
        left+=std::clamp(target-left,-strip,strip);
        return false;
    }
};
}
