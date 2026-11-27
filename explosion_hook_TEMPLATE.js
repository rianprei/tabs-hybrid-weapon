// HYBRID BOXER + ICE GIANT — hook de explosao (NAO APLICADO; template)
// Estrategia: sem attach novo. Reaproveita o hook wizard-explode @0x2835BD4
// (Explosion.Explode) ja instalado no JS final e so troca os campos da
// explosao para os valores do Ice Giant Punch APENAS na unidade hibrida.
//
// Valores Ice Giant Punch (wiki):
//   Explosion damage = 250, radius = 4 WM, force = 900
// Campos Explosion (dump.cs:37887):
//   damage 0x34, percentDamage 0x38, radius 0x3C, force 0x40
//
// Filtro: Unit.m_entity @0x28 -> DatabaseEntity.m_ID @0x2C
//   (mesmo padrao fixWizard: ent.add(0x2C).readInt() === <ID da unidade>,
//    ex.add(0x88).readPointer() = ownUnit)
//
// (function(){ ... })()  -> integrar dentro do IIFE principal, funcao com
// nome UNICO (ex: hybridExplode) para nao colidir com wait/prepare.

function hybridExplode(ex) {
  try {
    if (!alive(ex)) return;
    var own = ex.add(0x88).readPointer(); if (!alive(own)) return;
    var ent = own.add(0x28).readPointer(); if (ent.isNull()) return;
    // >>> TROCAR <ID_UNIDADE_HIBRIDA> pelo m_ID escolhido no .unit <<<
    if (ent.add(0x2C).readInt() !== <ID_UNIDADE_HIBRIDA>) return;
    ex.add(0x34).writeFloat(250);   // damage (Ice Giant explosion)
    ex.add(0x38).writeFloat(0);     // percentDamage
    ex.add(0x3C).writeFloat(4);     // radius (4 WM)
    ex.add(0x40).writeFloat(900);   // force
    ex.add(0x4F).writeU8(1);        // ignoreTeamMates
  } catch (e) {}
}

// Integracao (sem novo attach): dentro de wizardExplodeMerged(a),
// depois de fixWizard(ex), chamar hybridExplode(ex).
