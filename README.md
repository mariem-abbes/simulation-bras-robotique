# simulation-bras-robotique

## Simulation MATLAB / Simulink (Phase 5)

### Fichiers fournis
- `build_bras_S34.m` : script MATLAB permettant de générer automatiquement le modèle Simulink, de lancer les essais E1 à E5 (dont les variations paramétriques de ±20 %) et d'exporter les courbes.
- `bras_robotise_S34.slx` : modèle graphique Simulink natif (PID avec anti-windup et compensation de gravité).
- `modele_simulink.png` et `S_E1.png` à `S_E5.png` : schéma-blocs et courbes générées par Simulink.

### Comment lancer la simulation
1. Ouvrir **MATLAB** (avec **Simulink**) ou **MATLAB Online**.
2. Ouvrir le dossier contenant `build_bras_S34.m`.
3. Dans la *Command Window*, taper :
   ```matlab
   build_bras_S34
