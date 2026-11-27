# Prompt para ChatGPT Web — extrair IDs e montar arma híbrida TABS mobile

Cole o texto abaixo no ChatGPT web (pode anexar `scan_mmap_ids.txt` e `Boxer Ice Punch.unit` se quiser).

---

## CONTEXTO

Estou moddando o **Totally Accurate Battle Simulator (TABS) mobile** (package `com.xd.tabs.google`, build IL2CPP, Android 15 root via KernelSU, Termux). As unidades custom são arquivos **JSON** em:

```
/sdcard/Android/data/com.xd.tabs.google/files/CustomContent/CustomUnits/<id>/<id>.unit
```

Estrutura real de um `.unit` (exemplo, já validado):

```json
{
  "m_name": "Demon True",
  "m_id": { "m_modID": -2, "m_ID": 1230547062 },
  "m_unitBase": { "m_modID": -1, "m_ID": 0 },
  "m_rightWeapon": { "m_modID": -1, "m_ID": 1843441908 },
  "m_leftWeapon": { "m_modID": -1, "m_ID": 0 },
  "m_combatMoves": [
    {"m_modID": -1, "m_ID": 2112733077},
    {"m_modID": -1, "m_ID": 231479250}
  ],
  "m_health": 100.0,
  "m_sizeMultiplier": 1.0,
  "m_massMultiplier": 5.0,
  "attackSpeedMultiplier": 1.0,
  "damageMultiplier": 1.0
}
```

Os IDs são `DatabaseID` (`dump.cs:128664-128707`): `int m_modID; int m_ID;` gravados no asset como `m_guid` (`DatabaseEntity`, `dump.cs:128711-128792`). **São aleatórios, não são hash do nome** — não dá para calculá-los.

## OBJETIVO

Criar uma **arma/unidade híbrida**:

- **Visual inteiro e tipo de ataque = Boxer's Glove** (luva de boxe, soco com lunge, cooldown 1,2s, dano 70-140).
- **Efeito ao atacar = explosão do Ice Giant Punch** (dano 250, raio 4 Wobbly Meters, force 900).

A explosão **não é campo serializado no `.unit`** — vem dos componentes do prefab. Pelo dump IL2CPP:

```
Explosion : MonoBehaviour        (dump.cs:37887)
  damage          0x34
  percentDamage   0x38
  radius          0x3C
  force           0x40
  ignoreTeamMates 0x4F
  effects         0x60
  Start()   RVA 0x28359EC
  Explode() RVA 0x2835BD4
ExplosionEffect (abstract)       (dump.cs:37957) DoEffect(GameObject)
AddExplosionEffectToChild        (dump.cs:105663) effect@0x30, DoExplosionEffect@0x2B2A9CC
IsIceGiant : MonoBehaviour       (dump.cs:39049)
IceGiant : MonoBehaviour         (dump.cs:39427)
```

Já existe no gadget JS um hook em `Explosion.Explode @0x2835BD4` que filtra por unidade:

```javascript
function fixWizard(ex) {
  var own = ex.add(0x88).readPointer();       // ownUnit
  var ent = own.add(0x28).readPointer();      // m_entity
  if (ent.add(0x2C).readInt() === 1760500345) { ... }
}
```

Então o plano é: criar a unidade com a luva e, no hook de `Explode`, trocar os campos **só para a ID da nova unidade**:

```javascript
ex.add(0x34).writeFloat(250);  // damage
ex.add(0x38).writeFloat(0);    // percentDamage
ex.add(0x3C).writeFloat(4);    // radius
ex.add(0x40).writeFloat(900);  // force
ex.add(0x4F).writeU8(1);       // ignoreTeamMates
```

## O QUE FALTA (sua tarefa)

Preciso dos **IDs exatos** no build mobile:

1. `m_ID` da arma **Boxer's Glove** (vai em `m_rightWeapon`).
2. `m_ID` de um **combat move da Boxer** (vai em `m_combatMoves`) — o que executa o soco com lunge.
3. `m_ID` de um **`m_unitBase`** adequado (base de unidade "unarmed/human" para a animação de soco).
4. Opcional: ID do prefab/efeito `ExplosionIceGiant` (string encontrada em offset `1125466898` do datapack, contexto `Effects/ExplosionIceGiant`).

### Onde estão

Bundle Unity:
```
/data/data/com.termux/files/home/tabs-work/decoded_v9/assets/bin/Data/datapack.unity3d   (1,2 GB)
```
 Também: `data.unity3d` (24 MB) e `resources.resource` (165 MB) no mesmo diretório.

Já tentei `UnityPy.load(datapack.unity3d)` no aparelho e **derruba o servidor por memória** (o bundle é grande demais para carregar tudo de uma vez no celular). Uma varredura com `mmap` encontrou estas strings e offsets (arquivo anexo `scan_mmap_ids.txt`):

```
Boxer         @1125147464  ctx: ... jLegacy | Boxer | &P-( | uChariot ...
Boxer         @1125265768  ctx: BoxersAndPoa | BOXERSANDPOA | 7-c0ce57cacbffd ...
SuperBoxer    @1123065768, @1122947525, @1123405208
IceGiant      @1125421789  ctx: IceGiant | rICEGIAN | iECRET_ ...
Effects/ExplosionIceGiant @1125466898
IceGiant_144822_282846    @654818269
```

Repare em `IceGiant_144822_282846` — pode ser um nome com números embutidos, não necessariamente o ID.

### O que eu preciso que você faça

Escreva um **script Python (UnityPy) eficiente em memória** que rode no Termux e:

1. Abra o bundle **sem carregar tudo** (use `UnityPy.load(path, dictionary_mode=False)` se ajudar, ou processe objeto a objeto com `env.objects` e faça `gc.collect()`; se ainda pesar, sugira dividir o bundle ou usar `AssetBundle` do Unity via outro método).
2. Filtre objetos `MonoBehaviour`, `TextAsset` e `GameObject`.
3. Para cada um, leia `m_Name`/`m_name`/`name` e selecione os que contêm (case-insensitive): `Boxer`, `IceGiant`, `GiantPunch`, `Glove`, `Move_IceGiant`, `ExplosionIceGiant`.
4. Para cada match, extraia **todos** os campos que pareçam ID: `m_guid`, `m_ID`, `m_modID`, `GUID`, `m_id` (incluindo objetos aninhados com `.m_modID`/`.m_ID`).
5. Imprima: `path_id | type | name | todos os IDs`.
6. Também tente ler os nomes dos **combat moves** (prefabs `Move_*`) e associá-los ao`m_ID`.

Depois, com os IDs reais, **gere o `.unit` final completo** (JSON válido, mesmo esquema do exemplo) e o **trecho de JS** para integrar no hook `Explode`, com o filtro pela `m_ID` escolhida para a nova unidade.

## REGRAS / RESTRIÇÕES

- Não usar `il2cpp_runtime_invoke` no boot; `NativeFunction` só em `prepare()` e chamada em `onEnter`/`onLeave`.
- Não usar `SetActive`, `QualitySettings`, PostProcess.
- GRACE 30s, 1 attach por tick, UnityMain.
- `retval.replace(float)` não funciona em ARM64 — usar `this.context.s0`.
- Não mexer no save `TABSSAVE.TABSProgress`, nas 7 unidades existentes, nem nas 2 facções custom.
- A nova unidade deve ser a **8ª**, com `m_modID: -2` e `m_ID` novo (o nome da pasta segue o padrão `-(20000000000 + m_ID)`).

## FORMATO DA RESPOSTA

1. Script Python completo e pronto para `python3.11`.
2. Tabela com os IDs encontrados (ou "não encontrado" explícito, sem inventar).
3. `.unit` final em JSON.
4. Trecho de JS final com a ID da nova unidade no filtro.
5. Comandos para copiar o `.unit` para `/sdcard/Android/data/com.xd.tabs.google/files/CustomContent/CustomUnits/<pasta>/` e reiniciar o jogo.
