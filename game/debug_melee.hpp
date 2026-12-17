#pragma once
#include "game/debug_inspector.hpp"

namespace lookout::debug {
inline void inspectMelee(const Coast& g,Inspector& out){
    const auto& memory=g.barTalk.memory;
    auto progress=[&](tavern::Trial trial)->std::u32string{
        using enum tavern::Progress;
        switch(memory.trials.at(int(trial))){
            case Unknown:return U"Sin conocer";
            case Explained:return U"Explicada";
            case Acquired:return U"Superada";
            case Accepted:return U"Aceptada";
        }
        return U"?";
    };
    out.page(U"Tres pruebas de Mêlée");
    out.add(U"Doblones",g.purse.balance);
    out.add(U"Aspirante a pirata",memory.applicant);
    out.add(U"Prueba de esgrima",progress(tavern::Trial::Sword));
    out.add(U"Prueba del tesoro",progress(tavern::Trial::Treasure));
    out.add(U"Prueba del ídolo",progress(tavern::Trial::Idol));
    out.add(U"Tres pruebas hechas",memory.allTrials());
    out.add(U"Carta del secuestro",g.plunge.hasLetter);

    out.page(U"Circo y tesoro");
    out.add(U"Circo descubierto",g.circusDiscovered);
    out.add(U"Trato con el circo",g.show.agreed);
    out.add(U"Cobrado en el circo",g.show.paid);
    out.add(U"Mapa comprado",g.vendor.owns);
    out.add(U"Mapa leído",g.vendor.read);
    out.add(U"Pala en inventario",g.shop.spade.held);
    out.add(U"Pala pagada",g.shop.spade.paid);
    out.add(U"Tesoro desenterrado",g.excavation.complete);

    const auto& record=g.training.record;
    out.page(U"Esgrima");
    out.add(U"Peaje pagado",g.toll.paid);
    out.add(U"Espada pagada",g.shop.blade.paid);
    out.add(U"Clases pagadas",g.training.paid);
    out.add(U"Entrenamiento hecho",g.training.trained);
    out.add(U"Insultos aprendidos",int(record.known.attacks.count()));
    out.add(U"Réplicas aprendidas",int(record.known.replies.count()));
    out.add(U"Victorias",record.victories);
    out.add(U"Carla conocida",g.carla.met);
    out.add(U"Retos a Carla",g.carla.attempts);

    out.page(U"Mansión y cárcel");
    out.add(U"Pétalo en inventario",g.forest.petal);
    out.add(U"Carne condimentada",g.estateState.seasoned);
    out.add(U"Perros dormidos",g.estateState.asleep);
    out.add(U"Despacho asaltado",g.estateState.raided);
    out.add(U"Mentas compradas",g.shop.mintBought);
    out.add(U"Otis tomó las mentas",g.prison.fresh);
    out.add(U"Intercambio con Otis",g.prison.exchanged);
    out.add(U"Lleva el ídolo",g.prison.idol);

    out.page(U"Barco y tripulación");
    out.add(U"Nota de crédito",g.shop.hasCredit());
    out.add(U"Crédito canjeado",g.shop.redeemed);
    out.add(U"Oferta a Stan",g.yard.trade.lastOffer());
    out.add(U"Barco comprado",g.yard.bought());
    out.add(U"Otis libre",g.prison.mugs.otisFree);
    out.add(U"Carla reclutada",g.carla.recruited);
    out.add(U"Meathook reclutado",g.house.recruited);
    auto next=departure::destination(memory.allTrials(),g.plunge.hasLetter,g.yard.bought(),
                                     g.prison.mugs.otisFree,g.carla.recruited,g.house.recruited);
    out.add(U"Listos para embarcar",next==departure::Destination::Boarding);
}
}
