#pragma once

namespace lookout::departure {
// LS 206 de la sala 12. La clase 6 del objeto 157 se borra al asignar
// los tres nombres. Basta recordar a cuál se le asignó la clase 142.
struct Pinchos {
    int first=0;
    static bool accepts(int id){return id>=157&&id<=159;}
    int look(int id){
        if(!accepts(id))return -1;
        if(!first)first=id;
        if(id==first)return 0;
        // El guion recorre 157, 158 y 159 en orden y asigna 143 y 144 a los restantes.
        return id==(first==157?158:157)?1:2;
    }
};
}
