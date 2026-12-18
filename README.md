# ROBOCTRL — Commande en position d'un bras robotisé (Sujet 34)

Mini-projet de 1re année du cycle ingénieur **Génie Informatique Industrielle (1GII)** — ENET'Com Sfax, 2026/2027.

| | |
|---|---|
| **Équipe** | Arij Louati · Mariem Abbes · Doua Arous |
| **Encadrante** | Dr-Ing Ferdaous Masmoudi |
| **Période** | du 2 novembre au 17 décembre 2026 |
| **Version finale** | tag `v1.0` (release contenant le rapport final) |
| **Rapport final** | `docs/Rapport_final_Sujet34.pdf` |
| **Suivi de projet** | [GitHub Projects – Suivi Sujet 34](https://github.com/users/douaarous/projects/1) |

> ⚠️ Tous les résultats de ce dépôt sont des **simulations numériques**. Les paramètres sont des valeurs de travail, non identifiées sur un banc réel.

---

## 1. Présentation

On commande la position angulaire θ d'une articulation de bras robotisé à un degré de liberté, entraînée par un motoréducteur à courant continu (12 V). Le bras pivote dans un plan vertical ; θ est mesuré depuis l'horizontale.

La loi de commande retenue est un **PID avec anti-windup par back-calculation et compensation de gravité** :

```
e      = θref − θ
u_brut = Kp·e + I − Kd·θ̇ + m·g·ℓ·cos θ / K
u      = sat(u_brut, ±12 V)
İ      = Ki·e + Kaw·(u − u_brut)
```

Réglage retenu (G3) : `Kp = 40 V/rad`, `Ki = 20 V/(rad·s)`, `Kd = 2 V·s/rad`, `Kaw = 1 s⁻¹`.
Résultat principal (simulation, essai E1 0° → 60°) : temps de réponse 0,130 s, dépassement 2,46 %, erreur −0,099° ; 17 vérifications sur 17 satisfaites.

| Phase | Dates | Contenu |
|---|---|---|
| 1–2 | 02/11 → 06/11 | Cahier des charges, état de l'art, choix de la commande |
| 3–4 | 09/11 → 12/11 | Modélisation (fonctions de transfert, état), simulation Python P / PI |
| 5 | 23/11 → 02/12 | PID + anti-windup + compensation de gravité, essais E1–E5, Simulink |
| 6–7 | 07/12 → 17/12 | CAO FreeCAD, schéma KiCad, BOM ; rapport final, archivage |

## 2. Contenu du dépôt

```
simulation-bras-robotique/
├── README.md                          ce fichier
├── requirements.txt                   dépendances Python
├── .gitignore
├── simulation_bras.py                 Phase 4 : boucle ouverte, P, PI, perturbation (Python)
├── build_bras_S34.m                   Phase 5 : construit le modèle Simulink et lance E1–E5
├── bras_robotise_S34.slx              Phase 5 : modèle Simulink généré
├── S_E1.png … S_E5.png, S_E4_pm20.png Phase 5 : courbes des essais
├── modele_simulink.png                Phase 5 : capture du modèle Simulink
├── Bras_Robotise_Sujet34 (1).FCMacro  Phase 6 : macro FreeCAD paramétrique
├── Schema_electrique_sujet34.drawio   Phase 6 : schéma électrique (diagrams.net)
├── cao/3d1.0.FCStd                    Phase 6 : document FreeCAD
├── kicad/                             Phase 6 : gen_sujet34.py + Sujet34_Bras_Robotise.kicad_pro/sch/pcb
├── bom/BOM_sujet34.xlsx               Phase 6 : nomenclature (prix indicatifs)
├── results/figures_phase4/            Phase 4 : courbes produites par simulation_bras.py
└── docs/
    ├── Rapport_final_Sujet34.pdf      rapport final (30 pages)
    ├── references.bib                 bibliographie (export Zotero)
    ├── gantt_final.png                diagramme de Gantt
    └── livrables/                     rapports des phases 1–2, 3–4, 5 et 6 (PDF)
```

## 3. Prérequis

| Outil | Usage |
|---|---|
| Python ≥ 3.8 + NumPy, Matplotlib (`requirements.txt`) | Phase 4, générateur KiCad |
| MATLAB + Simulink (MATLAB Online convient) | Phase 5 |
| FreeCAD 1.1 | Phase 6 (CAO) |
| KiCad | Phase 6 (schéma, PCB) |

```bash
git clone https://github.com/mariem-abbes/simulation-bras-robotique.git
cd simulation-bras-robotique
git checkout v1.0
python -m pip install -r requirements.txt
```

## 4. Exécution

### 4.1 Phase 4 — Simulation Python (P / PI)

```bash
python simulation_bras.py
```

Méthode d'Euler, pas de 1 ms, durée 20 s, consigne 45°. Le script produit `fig1_boucle_ouverte.png` à `fig4_perturbation_P_vs_PI.png` et affiche le tableau des performances.
Résultats attendus : dépassement 0 / 12,7 / 26,2 % et temps de montée 4,03 / 0,32 / 0,20 s pour Kp = 0,1 / 1 / 4 ; sous perturbation, erreur ≈ 14,3° avec P et ≈ 0,07° avec PI.

### 4.2 Phase 5 — MATLAB / Simulink (PID + anti-windup)

Dans MATLAB (ou MATLAB Online), avec ce dossier comme dossier courant :

```matlab
build_bras_S34
```

Le script construit `bras_robotise_S34.slx` (solveur fixe `ode4`, pas 1 ms), lance les essais **E1** (0 → 60°), **E2** (30 → 120 → 60°, avec et sans anti-windup), **E3** (couple de 0,4 N·m de 3 à 5 s), **E4** (paramètres modifiés et ±20 %) et **E5** (perte du capteur pendant 0,5 s), affiche les métriques et enregistre les courbes dans `figures5/`.

### 4.3 Phase 6 — CAO FreeCAD

FreeCAD 1.1 → *Macro › Macros…* → `Bras_Robotise_Sujet34 (1).FCMacro` → *Exécuter*. Toutes les cotes sont pilotées par la section *PARAMÈTRES* de la macro. On peut aussi ouvrir directement `cao/3d1.0.FCStd`.

### 4.4 Phase 6 — Schéma et PCB KiCad

```bash
cd kicad
python gen_sujet34.py .
```

Puis ouvrir `Sujet34_Bras_Robotise.kicad_pro` dans KiCad.

## 5. Reproductibilité

| Résultat du rapport | Script | Paramètres |
|---|---|---|
| Chapitre 4 (P / PI) | `simulation_bras.py` | J = 0,02 ; b = 0,12 ; K = 0,6 ; u ∈ [−1 ; 1] |
| Chapitre 5 (E1–E5, G1–G4) | `build_bras_S34.m` | J = 0,020 ; b = 0,050 ; K = 0,50 ; m = 0,50 ; ℓ = 0,15 ; Umax = 12 V |
| Chapitre 6 (CAO) | `Bras_Robotise_Sujet34 (1).FCMacro` | section PARAMÈTRES de la macro |

Les simulations sont déterministes (pas fixe, sans aléa) : relancer un script à la version `v1.0` redonne les mêmes valeurs.

## 6. Limites

Bruit de mesure, frottement sec, jeu du réducteur et retards de commande ne sont pas modélisés. Les gains ont été réglés sur un jeu de paramètres de travail, différent de celui calculé à partir de la CAO : ils doivent être revalidés avant tout essai matériel.
