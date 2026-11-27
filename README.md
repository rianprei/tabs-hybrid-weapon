# TABS mobile — arma híbrida Boxer's Glove + Ice Giant Punch

Trabalho preparado para o ChatGPT Web extrair os IDs reais do bundle do TABS mobile e gerar a unidade híbrida.

- **Visual + ataque:** Boxer's Glove (luva de boxe, soco com lunge, 70–140 dmg, cooldown 1,2 s).
- **Efeito ao atacar:** explosão do Ice Giant Punch (`damage=250`, `radius=4 WM`, `force=900`).

## Conteúdo
- `PROMPT_CHATGPT_WEB.md` — prompt completo para o ChatGPT Web.
- `unit_TEMPLATE.json` — template da unidade custom (IDs em `0`, preencher).
- `explosion_hook_TEMPLATE.js` — trecho do hook de explosão (sem attach novo).
- `scan_mmap.out` / `scan_mmap.py` — varredura de strings no datapack.
- `find_ids.py` / `find_ids.out` — tentativa com UnityPy (derruba por memória no aparelho).

## Bundle binário
O zip completo com `bundles/` (datapack.unity3d 1,2 GB, data.unity3d, resources.resource) e `dump/` (dump.cs, script.json) está no **Release** deste repo: [tabs_hybrid.zip](https://github.com/rianprei/tabs-hybrid-weapon/releases/download/v1.0/tabs_hybrid.zip) (1,4 GB).

Download direto via `gh release download v1.0 --repo rianprei/tabs-hybrid-weapon`.

## Estado
Nada aplicado no jogo. JS final `e76d7d15...`, save `ef380586...`, 7 unidades e 2 facções intactas.
