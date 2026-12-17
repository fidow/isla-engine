#pragma once
#include "engine/inventory/actions.hpp"

namespace lookout {
// SC 31. Los guiones de cada objeto deciden si se admite la orden.
constexpr isla::Verb doorAction(bool open){
    return open?isla::Verb::Close:isla::Verb::Open;
}
}
