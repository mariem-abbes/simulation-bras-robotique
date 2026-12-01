%% build_bras_S34.m
% Construction automatique du modele Simulink (bras_robotise_S34.slx)
% et lancement des essais E1 a E5 (PID + anti-windup + compensation de gravite).

function build_bras_S34()
    close all;
    clc;
    
    nom_modele = 'bras_robotise_S34';
    if bdIsLoaded(nom_modele)
        close_system(nom_modele, 0);
    end
    
    dossier_fig = 'figures5';
    if ~exist(dossier_fig, 'dir')
        mkdir(dossier_fig);
    end

    %% 1. Parametres nominaux et gains retenus (G3)
    params_nom = struct('J', 0.02, 'b', 0.05, 'K', 0.5, 'm', 0.5, 'l', 0.15);
    gains_G3   = struct('Kp', 40, 'Ki', 20, 'Kd', 2, 'Kaw', 1);
    
    g0    = 9.81;
    Umax  = 12;
    thmin = deg2rad(0);
    thmax = deg2rad(150);

    assignin('base', 'g0', g0);
    assignin('base', 'Umax', Umax);
    assignin('base', 'thmin', thmin);
    assignin('base', 'thmax', thmax);

    %% 2. Creation et configuration du modele Simulink
    new_system(nom_modele);
    open_system(nom_modele);
    
    set_param(nom_modele, ...
        'SolverType', 'Fixed-step', ...
        'Solver', 'ode4', ...
        'FixedStep', '1e-3', ...
        'StopTime', '5', ...
        'ReturnWorkspaceOutputs', 'on', ...
        'SaveTime', 'on', ...
        'SaveOutput', 'off');

    % Raccourcis pour ajouter et relier les blocs
    ajouter = @(lib, bloc, pos, varargin) add_block(lib, [nom_modele '/' bloc], 'Position', pos, varargin{:});
    relier  = @(src, dst) add_line(nom_modele, src, dst, 'autorouting', 'on');

    LIB_SUM   = 'simulink/Math Operations/Sum';
    LIB_GAIN  = 'simulink/Math Operations/Gain';
    LIB_INT   = 'simulink/Continuous/Integrator';
    LIB_FW    = 'simulink/Sources/From Workspace';
    LIB_FCN   = 'simulink/User-Defined Functions/Fcn';
    LIB_TRIG  = 'simulink/Math Operations/Trigonometric Function';
    LIB_SW    = 'simulink/Signal Routing/Switch';
    LIB_MEM   = 'simulink/Discrete/Memory';
    LIB_MUX   = 'simulink/Signal Routing/Mux';
    LIB_CMP   = 'simulink/Logic and Bit Operations/Compare To Constant';
    LIB_LOGIC = 'simulink/Logic and Bit Operations/Logical Operator';

    % --- Signaux d'entree (consigne, perturbation, gel capteur) ---
    ajouter(LIB_FW, 'Consigne', [20 100 100 130], ...
        'VariableName', 'ref_ts', 'SampleTime', '0', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');
    ajouter(LIB_FW, 'Perturbation_tau_d', [20 600 100 630], ...
        'VariableName', 'tau_ts', 'SampleTime', '0', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');
    ajouter(LIB_FW, 'Perte_capteur', [20 480 100 510], ...
        'VariableName', 'frz_ts', 'SampleTime', '0', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');

    % --- Chaine de mesure avec blocage capteur (Switch + Memory) ---
    ajouter(LIB_SW,  'Sw_theta',  [620 450 660 500], 'Criteria', 'u2 >= Threshold', 'Threshold', '0.5');
    ajouter(LIB_MEM, 'Mem_theta', [560 520 600 550]);
    ajouter(LIB_SW,  'Sw_omega',  [620 380 660 430], 'Criteria', 'u2 >= Threshold', 'Threshold', '0.5');
    ajouter(LIB_MEM, 'Mem_omega', [560 340 600 370]);

    % --- Correcteur PID + anti-windup + compensation de gravite ---
    ajouter(LIB_SUM,  'Erreur',        [160 100 190 130], 'Inputs', '+-');
    ajouter(LIB_GAIN, 'Gain_Kp',       [240 60 290 90],   'Gain', 'Kp');
    ajouter(LIB_GAIN, 'Gain_Ki',       [240 140 290 170], 'Gain', 'Ki');
    ajouter(LIB_SUM,  'Somme_I',       [330 140 360 170], 'Inputs', '++');
    ajouter(LIB_INT,  'Integrateur_I', [390 140 430 170]);
    ajouter(LIB_GAIN, 'Gain_Kd',       [240 330 290 360], 'Gain', 'Kd');
    
    expr_comp = sprintf('(%g*%g*%g/%g)*cos(u(1))', params_nom.m, g0, params_nom.l, params_nom.K);
    ajouter(LIB_FCN,  'Comp_gravite',  [240 230 340 260], 'Expr', expr_comp);
    
    ajouter(LIB_SUM,  'Somme_u_brut',  [470 90 510 200],  'Inputs', '++-+');
    ajouter('simulink/Discontinuities/Saturation', 'Saturation_12V', [540 130 580 160], ...
        'UpperLimit', 'Umax', 'LowerLimit', '-Umax');
    ajouter(LIB_SUM,  'Ecart_AW',      [470 230 500 260], 'Inputs', '+-');
    ajouter(LIB_GAIN, 'Gain_Kaw',      [400 230 440 260], 'Gain', 'Kaw');

    % --- Modele physique du bras robotise ---
    ajouter(LIB_GAIN, 'Moteur_K',     [700 100 740 130], 'Gain', 'Kt');
    ajouter(LIB_TRIG, 'Cos_theta',    [690 260 720 290], 'Operator', 'cos');
    ajouter(LIB_GAIN, 'Gravite_bras', [740 260 790 290], 'Gain', 'mt*g0*lt');
    ajouter(LIB_GAIN, 'Frottement_b', [700 200 740 230], 'Gain', 'bt');
    ajouter(LIB_SUM,  'Bilan_couples',[810 100 840 230], 'Inputs', '+---');
    ajouter(LIB_GAIN, 'Inverse_J',    [870 150 910 180], 'Gain', '1/Jt');
    
    ajouter(LIB_INT, 'Integrateur_omega', [940 150 980 180], 'ExternalReset', 'level');
    ajouter(LIB_INT, 'Integrateur_theta', [1020 150 1060 180], 'InitialCondition', 'th0', ...
        'LimitOutput', 'on', 'UpperSaturationLimit', 'thmax', 'LowerSaturationLimit', 'thmin');
        
    % --- Logique des butees mecaniques (blocs logiques natifs) ---
    ajouter(LIB_CMP,   'Test_th_max',   [980 240 1020 265],  'relop', '>=', 'const', num2str(thmax));
    ajouter(LIB_CMP,   'Test_w_pos',    [980 275 1020 300],  'relop', '>',  'const', '0');
    ajouter(LIB_LOGIC, 'Butee_haute',   [1045 255 1075 285], 'Operator', 'AND');

    ajouter(LIB_CMP,   'Test_th_min',   [980 315 1020 340],  'relop', '<=', 'const', num2str(thmin));
    ajouter(LIB_CMP,   'Test_w_neg',    [980 350 1020 375],  'relop', '<',  'const', '0');
    ajouter(LIB_LOGIC, 'Butee_basse',   [1045 330 1075 360], 'Operator', 'AND');

    ajouter(LIB_LOGIC, 'Logique_butee', [1095 290 1125 325], 'Operator', 'OR');
    ajouter(LIB_MEM,   'Mem_butee',     [1145 292 1175 322]);

    % --- Enregistrement et visualisation ---
    ajouter(LIB_SUM, 'Erreur_vraie', [1120 60 1150 90], 'Inputs', '+-');
    ajouter(LIB_MUX, 'Mux_log',      [1220 100 1225 300], 'Inputs', '7');
    ajouter('simulink/Sinks/To Workspace', 'Log', [1260 190 1330 220], ...
        'VariableName', 'logsig', 'SaveFormat', 'Array');
    ajouter(LIB_MUX, 'Mux_scope',    [1220 330 1225 370], 'Inputs', '2');
    ajouter('simulink/Sinks/Scope', 'Scope', [1280 330 1320 420]);
    set_param([nom_modele '/Scope'], 'NumInputPorts', '4');

    % --- Cablage des blocs ---
    relier('Consigne/1', 'Erreur/1');
    relier('Perte_capteur/1', 'Sw_theta/2');
    relier('Perte_capteur/1', 'Sw_omega/2');
    relier('Integrateur_theta/1', 'Sw_theta/3');
    relier('Integrateur_omega/1', 'Sw_omega/3');
    
    relier('Sw_theta/1', 'Mem_theta/1');
    relier('Mem_theta/1', 'Sw_theta/1');
    relier('Sw_omega/1', 'Mem_omega/1');
    relier('Mem_omega/1', 'Sw_omega/1');
    
    relier('Sw_theta/1', 'Erreur/2');
    relier('Sw_theta/1', 'Comp_gravite/1');
    relier('Sw_omega/1', 'Gain_Kd/1');
    
    relier('Erreur/1', 'Gain_Kp/1');
    relier('Erreur/1', 'Gain_Ki/1');
    relier('Gain_Ki/1', 'Somme_I/1');
    relier('Gain_Kaw/1', 'Somme_I/2');
    relier('Somme_I/1', 'Integrateur_I/1');
    
    relier('Gain_Kp/1', 'Somme_u_brut/1');
    relier('Integrateur_I/1', 'Somme_u_brut/2');
    relier('Gain_Kd/1', 'Somme_u_brut/3');
    relier('Comp_gravite/1', 'Somme_u_brut/4');
    
    relier('Somme_u_brut/1', 'Saturation_12V/1');
    relier('Somme_u_brut/1', 'Ecart_AW/2');
    relier('Saturation_12V/1', 'Ecart_AW/1');
    relier('Ecart_AW/1', 'Gain_Kaw/1');
    
    relier('Saturation_12V/1', 'Moteur_K/1');
    relier('Moteur_K/1', 'Bilan_couples/1');
    relier('Integrateur_omega/1', 'Frottement_b/1');
    relier('Frottement_b/1', 'Bilan_couples/2');
    relier('Integrateur_theta/1', 'Cos_theta/1');
    relier('Cos_theta/1', 'Gravite_bras/1');
    relier('Gravite_bras/1', 'Bilan_couples/3');
    relier('Perturbation_tau_d/1', 'Bilan_couples/4');
    
    relier('Bilan_couples/1', 'Inverse_J/1');
    relier('Inverse_J/1', 'Integrateur_omega/1');
    relier('Integrateur_omega/1', 'Integrateur_theta/1');
    
    % Cablage butees
    relier('Integrateur_theta/1', 'Test_th_max/1');
    relier('Integrateur_omega/1', 'Test_w_pos/1');
    relier('Test_th_max/1', 'Butee_haute/1');
    relier('Test_w_pos/1',  'Butee_haute/2');

    relier('Integrateur_theta/1', 'Test_th_min/1');
    relier('Integrateur_omega/1', 'Test_w_neg/1');
    relier('Test_th_min/1', 'Butee_basse/1');
    relier('Test_w_neg/1',  'Butee_basse/2');

    relier('Butee_haute/1', 'Logique_butee/1');
    relier('Butee_basse/1', 'Logique_butee/2');
    relier('Logique_butee/1', 'Mem_butee/1');
    relier('Mem_butee/1', 'Integrateur_omega/2');
    
    % Cablage observation
    relier('Consigne/1', 'Erreur_vraie/1');
    relier('Integrateur_theta/1', 'Erreur_vraie/2');
    relier('Consigne/1', 'Mux_log/1');
    relier('Integrateur_theta/1', 'Mux_log/2');
    relier('Integrateur_omega/1', 'Mux_log/3');
    relier('Erreur_vraie/1', 'Mux_log/4');
    relier('Saturation_12V/1', 'Mux_log/5');
    relier('Somme_u_brut/1', 'Mux_log/6');
    relier('Perturbation_tau_d/1', 'Mux_log/7');
    relier('Mux_log/1', 'Log/1');
    
    relier('Consigne/1', 'Mux_scope/1');
    relier('Integrateur_theta/1', 'Mux_scope/2');
    relier('Mux_scope/1', 'Scope/1');
    relier('Erreur_vraie/1', 'Scope/2');
    relier('Saturation_12V/1', 'Scope/3');
    relier('Integrateur_omega/1', 'Scope/4');

    note = Simulink.Annotation(nom_modele, ...
        'Bras robotise S34 : J*th'''' + b*th'' + m*g*l*cos(th) + tau_d = K*u | PID + anti-windup + comp. gravite');
    note.Position = [20 20];
    
    save_system(nom_modele, [nom_modele '.slx']);

    %% 3. Execution des cinq essais (E1 a E5)
    rad = @(deg) deg2rad(deg);
    signal_nul = creer_signal([0 100], [0 0]);

    % Variations parametriques pour E4
    params_E4   = varier_params(params_nom, 1.5, 0.5, 0.85, 1.3);
    params_pire = varier_params(params_nom, 1.2, 0.8, 0.8, 1.2);
    params_inv  = varier_params(params_nom, 0.8, 1.2, 1.2, 0.8);

    % Essai E1 : consigne fixe 0 -> 60 deg
    res_E1 = lancer_simu(nom_modele, 5, creer_signal(0, rad(60)), signal_nul, signal_nul, rad(0), gains_G3, params_nom, params_nom);

    % Essai E2 : changement de consigne (avec et sans anti-windup)
    consigne_E2 = creer_signal([0 1 4], [rad(30) rad(120) rad(60)]);
    res_E2_aw   = lancer_simu(nom_modele, 7, consigne_E2, signal_nul, signal_nul, rad(30), gains_G3, params_nom, params_nom);
    gains_sans_aw     = gains_G3;
    gains_sans_aw.Kaw = 0;
    res_E2_noaw = lancer_simu(nom_modele, 7, consigne_E2, signal_nul, signal_nul, rad(30), gains_sans_aw, params_nom, params_nom);

    % Essai E3 : rejet de perturbation (avec et sans action integrale)
    pert_E3     = creer_signal([0 3 5], [0 0.4 0]);
    res_E3_pid  = lancer_simu(nom_modele, 7, creer_signal(0, rad(60)), pert_E3, signal_nul, rad(60), gains_G3, params_nom, params_nom);
    gains_pd    = gains_G3;
    gains_pd.Ki = 0;
    res_E3_pd   = lancer_simu(nom_modele, 7, creer_signal(0, rad(60)), pert_E3, signal_nul, rad(60), gains_pd, params_nom, params_nom);

    % Essai E4 : robustesse aux incertitudes du modele
    res_E4_init = lancer_simu(nom_modele, 5, creer_signal(0, rad(60)), signal_nul, signal_nul, rad(0), gains_G3, params_E4, params_nom);
    res_E4_pire = lancer_simu(nom_modele, 5, creer_signal(0, rad(60)), signal_nul, signal_nul, rad(0), gains_G3, params_pire, params_nom);
    res_E4_inv  = lancer_simu(nom_modele, 5, creer_signal(0, rad(60)), signal_nul, signal_nul, rad(0), gains_G3, params_inv, params_nom);

    % Essai E5 : perte temporaire du capteur de position (gel de 0.5 s)
    pert_E5     = creer_signal([0 2 4], [0 0.1 0]);
    gel_E5      = creer_signal([0 2 2.5], [0 1 0]);
    res_E5_ok   = lancer_simu(nom_modele, 6, creer_signal(0, rad(60)), pert_E5, signal_nul, rad(60), gains_G3, params_nom, params_nom);
    res_E5_gel  = lancer_simu(nom_modele, 6, creer_signal(0, rad(60)), pert_E5, gel_E5, rad(60), gains_G3, params_nom, params_nom);

    %% 4. Affichage des indicateurs dans la console
    fprintf('\n=== E1 ===\n');
    afficher_echelon(mesurer_echelon(res_E1, 0, 5, 0, rad(60)));
    
    fprintf('=== E2 (1er echelon) ===\n');
    afficher_echelon(mesurer_echelon(res_E2_aw, 1, 4, rad(30), rad(120)), 'avec AW');
    afficher_echelon(mesurer_echelon(res_E2_noaw, 1, 4, rad(30), rad(120)), 'sans AW');
    fprintf('  theta_max E2 = %.2f deg\n', rad2deg(max(res_E2_aw.th)));
    
    fprintf('=== E3 ===\n');
    afficher_pert(mesurer_pert(res_E3_pid, 3, 5), 'avec Ki');
    afficher_pert(mesurer_pert(res_E3_pd, 3, 5), 'Ki = 0');
    
    fprintf('=== E4 ===\n');
    afficher_echelon(mesurer_echelon(res_E1, 0, 5, 0, rad(60)), 'nominal');
    afficher_echelon(mesurer_echelon(res_E4_init, 0, 5, 0, rad(60)), 'E4 initial');
    afficher_echelon(mesurer_echelon(res_E4_pire, 0, 5, 0, rad(60)), '-20/+20 pire');
    afficher_echelon(mesurer_echelon(res_E4_inv, 0, 5, 0, rad(60)), '+20/-20 inverse');
    
    fprintf('=== E5 ===\n');
    afficher_pert(mesurer_pert(res_E5_ok, 2, 4), 'sans gel');
    afficher_pert(mesurer_pert(res_E5_gel, 2, 4), 'gel 0,5 s');
    idx_reprise = find(res_E5_gel.t >= 2.5, 1);
    fprintf('  theta_min E5 (gel) = %.2f deg ; e(t=2,5 s) = %.2f deg\n', ...
        rad2deg(min(res_E5_gel.th)), rad2deg(res_E5_gel.e(idx_reprise)));

    %% 5. Generation des figures PNG
    tracer_courbes({res_E1}, {'G3 nominal'}, 'E1 - Consigne fixe 60 deg (Simulink)', fullfile(dossier_fig, 'S_E1.png'), false);
    tracer_courbes({res_E2_aw, res_E2_noaw}, {'avec anti-windup', 'sans anti-windup'}, 'E2 - Changement de consigne (Simulink)', fullfile(dossier_fig, 'S_E2.png'), false);
    tracer_courbes({res_E3_pid, res_E3_pd}, {'G3', 'Ki = 0'}, 'E3 - Rejet de perturbation (Simulink)', fullfile(dossier_fig, 'S_E3.png'), true);
    tracer_courbes({res_E1, res_E4_init}, {'nominal', 'E4 initial (J x1,5...)'}, 'E4 - Robustesse (Simulink)', fullfile(dossier_fig, 'S_E4.png'), false);
    tracer_courbes({res_E1, res_E4_pire, res_E4_inv}, {'nominal', 'pire cas \pm20 %', 'cas inverse \pm20 %'}, 'E4 - Variations de 20 % (Simulink)', fullfile(dossier_fig, 'S_E4_pm20.png'), false);
    tracer_courbes({res_E5_ok, res_E5_gel}, {'sans perte capteur', 'perte capteur 0,5 s'}, 'E5 - Perte du capteur (Simulink)', fullfile(dossier_fig, 'S_E5.png'), true);
    
    print(['-s' nom_modele], '-dpng', '-r200', fullfile(dossier_fig, 'modele_simulink.png'));
    fprintf('\nSimulation terminee : %s.slx et courbes enregistres dans %s/\n', nom_modele, dossier_fig);
    close_system(nom_modele, 0);
end

%% ===================== Fonctions utilitaires =====================

function P = varier_params(P0, coeff_J, coeff_b, coeff_K, coeff_m)
    P = P0;
    P.J = coeff_J * P0.J;
    P.b = coeff_b * P0.b;
    P.K = coeff_K * P0.K;
    P.m = coeff_m * P0.m;
end

function sig = creer_signal(temps, valeurs)
    temps = temps(:);
    valeurs = valeurs(:);
    if numel(temps) == 1
        temps = [temps; temps + 100];
        valeurs = [valeurs; valeurs(end)];
    end
    sig = struct('T', temps, 'V', valeurs);
end

function res = lancer_simu(mdl, duree, sig_ref, sig_tau, sig_gel, th_init, gains, P_reel, P_nom)
    if numel(sig_ref.T) == 1
        sig_ref.T = [0 100];
        sig_ref.V = [sig_ref.V sig_ref.V];
    end
    
    maj_base = @(nom, val) assignin('base', nom, val);
    maj_base('Kp', gains.Kp);
    maj_base('Ki', gains.Ki);
    maj_base('Kd', gains.Kd);
    maj_base('Kaw', gains.Kaw);
    
    maj_base('Jt', P_reel.J);
    maj_base('bt', P_reel.b);
    maj_base('Kt', P_reel.K);
    maj_base('mt', P_reel.m);
    maj_base('lt', P_reel.l);
    
    maj_base('Kn', P_nom.K);
    maj_base('mn', P_nom.m);
    maj_base('ln', P_nom.l);
    maj_base('th0', th_init);
    
    maj_base('ref_ts', timeseries(sig_ref.V(:), sig_ref.T(:)));
    maj_base('tau_ts', timeseries(sig_tau.V(:), sig_tau.T(:)));
    maj_base('frz_ts', timeseries(sig_gel.V(:), sig_gel.T(:)));
    
    sortie = sim(mdl, 'StopTime', num2str(duree));
    donnees = sortie.get('logsig');
    t = sortie.get('tout');
    
    res = struct( ...
        't',    t, ...
        'ref',  donnees(:, 1), ...
        'th',   donnees(:, 2), ...
        'w',    donnees(:, 3), ...
        'e',    donnees(:, 4), ...
        'u',    donnees(:, 5), ...
        'uraw', donnees(:, 6), ...
        'tau',  donnees(:, 7));
end

function metriques = mesurer_echelon(res, t_debut, t_fin, ref_init, ref_fin)
    idx = res.t >= t_debut & res.t < t_fin;
    t_loc = res.t(idx) - t_debut;
    y = res.th(idx);
    amplitude = ref_fin - ref_init;
    
    fin_fenetre = t_loc >= t_loc(end) - 0.5;
    metriques.ess = rad2deg(ref_fin - mean(y(fin_fenetre)));
    
    hors_bande = find(abs(y - ref_fin) > 0.05 * abs(amplitude));
    if isempty(hors_bande)
        metriques.ts = 0;
    elseif hors_bande(end) == numel(y)
        metriques.ts = NaN;
    else
        metriques.ts = t_loc(hors_bande(end) + 1);
    end
    
    metriques.ov   = max(0, max(sign(amplitude) * (y - ref_fin))) / abs(amplitude) * 100;
    metriques.umax = max(abs(res.u(idx)));
    metriques.tsat = sum(abs(res.u(idx)) >= 12 - 1e-9) * 1e-3;
end

function metriques = mesurer_pert(res, t_debut, t_fin)
    idx = res.t >= t_debut & res.t < t_fin;
    err_abs = rad2deg(abs(res.e(idx)));
    t_loc = res.t(idx) - t_debut;
    
    [metriques.dev, pos_max] = max(err_abs);
    metriques.tdev = t_loc(pos_max);
    
    hors_bande = find(err_abs > 0.5);
    if isempty(hors_bande)
        metriques.trec = 0;
    elseif hors_bande(end) == numel(err_abs)
        metriques.trec = NaN;
    else
        metriques.trec = t_loc(hors_bande(end) + 1);
    end
    
    metriques.umax = max(abs(res.u(idx)));
    metriques.emin = rad2deg(min(res.e(idx)));
end

function afficher_echelon(m, etiquette)
    if nargin < 2, etiquette = ''; end
    fprintf('  %-16s e_ss=%.3f deg | ts5%%=%.3f s | D=%.2f %% | u_max=%.2f V | t_sat=%.3f s\n', ...
        etiquette, m.ess, m.ts, m.ov, m.umax, m.tsat);
end

function afficher_pert(m, etiquette)
    fprintf('  %-12s ecart max=%.3f deg (a %.3f s) | retour +-0,5 deg=%.3f s | e_min=%.3f deg | u_max=%.2f V\n', ...
        etiquette, m.dev, m.tdev, m.trec, m.emin, m.umax);
end

function tracer_courbes(liste_res, legendes, titre, fichier_png, afficher_tau)
    nb_graphes = 4 + afficher_tau;
    fig = figure('Visible', 'off', 'Position', [100 100 900 220 * nb_graphes]);
    styles = {'-', '--', '-.', ':'};
    
    for i = 1:numel(liste_res)
        r = liste_res{i};
        subplot(nb_graphes, 1, 1); hold on;
        plot(r.t, rad2deg(r.th), 'LineStyle', styles{i}, 'LineWidth', 1.5, 'DisplayName', legendes{i});
        
        subplot(nb_graphes, 1, 2); hold on;
        plot(r.t, r.w, 'LineStyle', styles{i}, 'LineWidth', 1.3);
        
        subplot(nb_graphes, 1, 3); hold on;
        plot(r.t, rad2deg(r.e), 'LineStyle', styles{i}, 'LineWidth', 1.3);
        
        subplot(nb_graphes, 1, 4); hold on;
        plot(r.t, r.u, 'LineStyle', styles{i}, 'LineWidth', 1.3);
    end
    
    subplot(nb_graphes, 1, 1);
    plot(liste_res{1}.t, rad2deg(liste_res{1}.ref), 'k--', 'LineWidth', 1.2, 'DisplayName', 'consigne');
    yline(150, ':', 'HandleVisibility', 'off');
    ylabel('\theta [deg]');
    legend('show', 'Location', 'best');
    title(titre);
    
    subplot(nb_graphes, 1, 2);
    ylabel('\omega [rad/s]');
    
    subplot(nb_graphes, 1, 3);
    ylabel('erreur [deg]');
    yline(0, 'k', 'HandleVisibility', 'off');
    
    subplot(nb_graphes, 1, 4);
    ylabel('u saturee [V]');
    yline(12, 'r:', 'HandleVisibility', 'off');
    yline(-12, 'r:', 'HandleVisibility', 'off');
    
    if afficher_tau
        subplot(nb_graphes, 1, 5);
        plot(liste_res{1}.t, liste_res{1}.tau, 'm', 'LineWidth', 1.5);
        ylabel('\tau_d [N.m]');
    end
    
    for k = 1:nb_graphes
        subplot(nb_graphes, 1, k);
        grid on;
    end
    xlabel('temps [s]');
    
    print(fig, fichier_png, '-dpng', '-r200');
    close(fig);
    fprintf('  -> %s\n', fichier_png);
end