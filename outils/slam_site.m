% Images et video du SLAM pour le site (circuit 46). Copie instrumentee de slam/mapping_circuits.m : meme chaine,
% mais on garde les poses avant optimisation (P) et les fermetures de boucle, puis on dessine.
% Usage (depuis n'importe quel dossier) :  matlab -batch "run('../site/outils/slam_site.m')"
% Sorties : site/medias/*.png, *.mp4 et site/outils/slam46_extra.mat (poses avant optimisation + boucles)
C = 46;
sd = fileparts(mfilename('fullpath')); root = fileparts(fileparts(sd)); here = fullfile(root, 'slam'); outM = fullfile(root, 'site', 'medias'); outO = fullfile(root, 'site', 'outils');
D = load(fullfile(here, 'data', sprintf('circuit_%d.mat', C)));
RES = 50; PORTEE = 8; PAS = 3;
idx = 1:PAS:size(D.ranges, 1); n = numel(idx); scans = cell(n, 1);
for q = 1:n
    k = idx(q); r = D.ranges(k, :); ok = ~isnan(r) & r < PORTEE;
    scans{q} = transformScan(lidarScan(r(ok), D.angles(ok)), [D.lidar_x 0 0]);
end
rel = @(a, b) [cos(a(3))*(b(1)-a(1)) + sin(a(3))*(b(2)-a(2)), -sin(a(3))*(b(1)-a(1)) + cos(a(3))*(b(2)-a(2)), wrapToPi(b(3)-a(3))];
pg = poseGraph; info = [400 0 0 400 0 2000]; P = zeros(n, 3);
for q = 2:n
    guess = rel(D.pose_odo(idx(q-1), :), D.pose_odo(idx(q), :));
    m = matchScansGrid(scans{q}, scans{q-1}, 'MaxRange', PORTEE, 'Resolution', RES, 'InitialPose', guess, ...
                       'TranslationSearchRange', [0.15 0.15], 'RotationSearchRange', 0.15);
    m = matchScans(scans{q}, scans{q-1}, 'InitialPose', m);
    if norm(m(1:2) - guess(1:2)) > 0.15, m = guess; end
    addRelativePose(pg, m, info); nds = nodeEstimates(pg); P(q, :) = nds(end, :);
end
boucles = zeros(0, 2); derniere = -inf;
for q = 1:n
    if q - derniere < 5 || q <= 40, continue; end
    cand = find(vecnorm(P(1:q-40, 1:2) - P(q, 1:2), 2, 2) < 0.6);
    if isempty(cand), continue; end
    [~, b] = min(vecnorm(P(cand, 1:2) - P(q, 1:2), 2, 2)); p = cand(b);
    [m, st] = matchScansGrid(scans{q}, scans{p}, 'MaxRange', PORTEE, 'Resolution', RES, 'InitialPose', rel(P(p, :), P(q, :)), ...
                             'TranslationSearchRange', [0.6 0.6], 'RotationSearchRange', 0.3);
    m = matchScans(scans{q}, scans{p}, 'InitialPose', m);
    if st.Score / scans{q}.Count > 0.5, addRelativePose(pg, m, info, p, q); boucles(end+1, :) = [p q]; derniere = q; end %#ok<SAGROW>
end
poses = nodeEstimates(optimizePoseGraph(pg));
p0 = D.pose_vraie(1, :); R = [cos(p0(3)) -sin(p0(3)); sin(p0(3)) cos(p0(3))];
toW = @(Q) [(R * Q(:, 1:2)')' + p0(1:2), Q(:, 3) + p0(3)];
Pw = toW(P); Ew = toW(poses); V = D.pose_vraie(idx, :); O = D.pose_odo(idx, :);
err = vecnorm(Ew(:, 1:2) - V(:, 1:2), 2, 2); eodo = vecnorm(O(:, 1:2) - V(:, 1:2), 2, 2);
fprintf('circuit %d : %d boucles, erreur SLAM %.3f m, odometrie %.3f m\n', C, size(boucles, 1), mean(err), mean(eodo));
save(fullfile(outO, 'slam46_extra.mat'), 'P', 'boucles', '-v7');
pts = @(q, Q) pointsMonde(D, idx(q), Q(q, :));

% 1) carte d'occupation propre
map = buildMap(scans, poses, RES, PORTEE);
f = figure('Visible', 'off', 'Position', [0 0 1000 800], 'Color', 'w');
theme(f, 'light'); show(map); hold on; plot(poses(:,1), poses(:,2), 'r-', 'LineWidth', 1);
title(sprintf('Carte du circuit %d construite par le SLAM (%d boucles fermées)', C, size(boucles, 1)));
xlabel('x (m)'); ylabel('y (m)'); grid off; xlim([min(poses(:,1))-1.5 max(poses(:,1))+1.5]); ylim([min(poses(:,2))-1.5 max(poses(:,2))+1.5]);
exportgraphics(f, fullfile(outM, 'matlab_carte_slam_46.png'), 'Resolution', 300); close(f);

% 2) comparaison des trajectoires
f = figure('Visible', 'off', 'Position', [0 0 1000 800], 'Color', 'w'); theme(f, 'light'); hold on; axis equal; grid on;
W = D.murs; plot([W(:,1) W(:,3)]', [W(:,2) W(:,4)]', '-', 'Color', [.75 .75 .7], 'HandleVisibility', 'off');
plot(V(:,1), V(:,2), 'Color', [0.23 0.49 0.27], 'LineWidth', 2.5, 'DisplayName', 'vraie');
plot(O(:,1), O(:,2), ':', 'Color', [0.64 0.23 0.23], 'LineWidth', 2, 'DisplayName', sprintf('odométrie seule (erreur moyenne %.2f m)', mean(eodo)));
plot(Ew(:,1), Ew(:,2), '-', 'Color', [0.16 0.44 0.59], 'LineWidth', 1.8, 'DisplayName', sprintf('SLAM (erreur moyenne %.2f m)', mean(err)));
legend('Location', 'southoutside'); xlabel('x (m)'); ylabel('y (m)'); title(sprintf('Circuit %d : trajectoires', C));
exportgraphics(f, fullfile(outM, 'matlab_trajectoires_46.png'), 'Resolution', 300); close(f);

% 3) nuage de points d'un scan
k = idx(round(n * 0.3)); r = D.ranges(k, :); ok = ~isnan(r);
f = figure('Visible', 'off', 'Position', [0 0 900 800], 'Color', 'w'); theme(f, 'light'); hold on; axis equal; grid on;
x = D.lidar_x + r(ok) .* cos(D.angles(ok)); y = r(ok) .* sin(D.angles(ok));
plot([0 0.4 0.4 0 0] - 0.1, [-.095 -.095 .095 .095 -.095], 'k-', 'LineWidth', 2);
scatter(x, y, 10, 'filled', 'MarkerFaceColor', [0.16 0.44 0.59]); plot(D.lidar_x, 0, 'o', 'MarkerFaceColor', [0.9 0.6 0], 'MarkerEdgeColor', 'k');
xlabel('x vers l''avant (m)'); ylabel('y vers la gauche (m)'); title(sprintf('Un scan lidar du circuit %d (%d points, ±140°)', C, nnz(ok)));
exportgraphics(f, fullfile(outM, 'matlab_nuage_scan_46.png'), 'Resolution', 300); close(f);

% 4) video : la carte se construit (poses avant optimisation), puis recalage final par le graphe de poses
vw = VideoWriter(fullfile(outM, 'matlab_slam_construction_46.mp4'), 'MPEG-4'); vw.FrameRate = 12; vw.Quality = 75; open(vw);
f = figure('Visible', 'off', 'Position', [0 0 1280 720], 'Color', 'w'); theme(f, 'light'); ax = axes(f); hold(ax, 'on'); axis(ax, 'equal'); grid(ax, 'on');
xl = [min(W(:,[1 3]), [], 'all') max(W(:,[1 3]), [], 'all')] + [-1 1]; yl = [min(W(:,[2 4]), [], 'all') max(W(:,[2 4]), [], 'all')] + [-1 1];
xlim(ax, xl); ylim(ax, yl);
acc = zeros(0, 2);
for q = 1:n
    acc = [acc; pts(q, Pw)]; %#ok<AGROW>
    cla(ax); plot(ax, acc(:,1), acc(:,2), '.', 'Color', [.35 .35 .35], 'MarkerSize', 3);
    plot(ax, V(1:q,1), V(1:q,2), 'Color', [0.23 0.49 0.27], 'LineWidth', 2.5);
    plot(ax, O(1:q,1), O(1:q,2), ':', 'Color', [0.64 0.23 0.23], 'LineWidth', 2);
    plot(ax, Pw(1:q,1), Pw(1:q,2), '-', 'Color', [0.16 0.44 0.59], 'LineWidth', 1.8);
    nbq = nnz(boucles(:,2) <= q);
    title(ax, sprintf('Construction de la carte, circuit %d : scan %d/%d, %d fermetures de boucle', C, q, n, nbq));
    legend(ax, {'points des scans', 'vraie', 'odométrie seule', 'SLAM (avant optimisation)'}, 'Location', 'northeastoutside');
    writeVideo(vw, getframe(f));
end
acc = zeros(0, 2); for q = 1:n, acc = [acc; pts(q, Ew)]; end %#ok<AGROW>
for rep = 1:18
    cla(ax); plot(ax, acc(:,1), acc(:,2), '.', 'Color', [.35 .35 .35], 'MarkerSize', 3);
    plot(ax, V(:,1), V(:,2), 'Color', [0.23 0.49 0.27], 'LineWidth', 2.5); plot(ax, O(:,1), O(:,2), ':', 'Color', [0.64 0.23 0.23], 'LineWidth', 2);
    plot(ax, Ew(:,1), Ew(:,2), '-', 'Color', [0.16 0.44 0.59], 'LineWidth', 1.8);
    title(ax, sprintf('Après optimisation du graphe de poses : erreur moyenne %.2f m (odométrie seule %.2f m)', mean(err), mean(eodo)));
    legend(ax, {'points des scans', 'vraie', 'odométrie seule', 'SLAM (optimisé)'}, 'Location', 'northeastoutside');
    writeVideo(vw, getframe(f));
end
close(vw); close(f);

function Pm = pointsMonde(D, k, pose)
    r = D.ranges(k, :); ok = ~isnan(r) & r < 8;
    lx = D.lidar_x + r(ok) .* cos(D.angles(ok)); ly = r(ok) .* sin(D.angles(ok));
    c = cos(pose(3)); s = sin(pose(3));
    Pm = [pose(1) + c*lx - s*ly; pose(2) + s*lx + c*ly]';
end
