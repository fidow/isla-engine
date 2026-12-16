// Ejecutar con C++20 y los directorios raíz y build/isla-web en las rutas de inclusión.
#include "game/cinematics/favor.hpp"
#include <cstdio>
#include <set>
#include <tuple>
#include <stdexcept>
using Favor=lookout::departure::VillageFavor;
using isla::Dialogue;
using State=std::tuple<bool,int,int>;
std::set<State> states,active;
std::set<std::u32string> labels;
std::set<int> outcomes;
int transitions=0;

void require(bool ok,const char* why){
    if(!ok)throw std::runtime_error(why);
}
void visit(const Favor& f){
    require(f.valid(),"Estado inválido");
    State key{f.shipLost,f.facts,f.topic};
    require(!active.count(key),"Ciclo de preguntas");
    if(!states.insert(key).second)return;
    if(f.topic==Favor::Finished){
        outcomes.insert(f.facts);
        require(f.menu().empty(),"Opciones tras el final");
        return;
    }
    active.insert(key);
    auto options=f.options();
    require(!options.empty()&&options.size()<=4,"Menú sin salida o sin tecla");
    std::set<std::u32string> unique;
    for(int i=0;i<int(options.size());++i){
        require(unique.insert(options[i]).second,"Opción repetida");
        labels.insert(options[i]);
        Favor next=f;
        Dialogue d;
        next.choose(i,d);
        require(!d.empty()&&d.current().text==options[i]&&d.current().voice==isla::Voice::Player,"Texto elegido");
        d.advance();
        require(!d.empty(),"Falta una respuesta");
        while(!d.empty()){
            require(d.current().duration>0&&!d.current().text.empty(),"Página vacía");
            d.advance();
        }
        require((next.facts&f.facts)==f.facts,"Pérdida de memoria");
        ++transitions;
        visit(next);
    }
    active.erase(key);
}
int main(){
    for(bool lost:{true,false}){
        Favor f;
        Dialogue d;
        f.start(d,lost);
        visit(f);
    }
    require(labels.size()==28,"Faltan preguntas");
    require(outcomes.size()==20,"Faltan finales");
    std::printf("OK %zu estados, %d transiciones, %zu opciones, %zu combinaciones finales\n",
                states.size(),transitions,labels.size(),outcomes.size());
}
