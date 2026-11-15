% Regenerate values published in S1 Data of "Screw analysis and experimental study of spatial
% noncircular gear compound transmission" (PLOS ONE 2022) from MATLAB's default random stream
% (Mersenne Twister, seed 5489), and compare them with the published values.
% Runs in MATLAB and in GNU Octave (Octave loads the MATLAB-equivalent state from the text file).
% Same recipe and stream positions as replay.py; positions here are 1-based (MATLAB), so
% replay.py's position p is u(p+1).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(59727, 1);
reltol = 1e-12;
ok = 0; n = 0;

% ---- Fig 30: Maximum = a + b*u, Minimum = c + d*u  (name, max start, min start, first tooth, n, a, b, c, d)
fig30 = {
  'SCFG',   928,  964, 1, 36, 19, -3, -16, 3;
  'EHCFG',  1000, 1036, 1, 36, 19, -3, -16, 3;
  'ECCFG',  1072, 1107, 2, 35, 19, -3, -16, 3;
  'EHBCFG', 1142, 1178, 1, 36, 19, -3, -16, 3;
  'SCG',    1214, 1232, 1, 18, 16, -3, -14, 3;
  'HNCG',   1250, 1268, 1, 18, 16, -3, -14, 3;
  'CNCG',   1286, 1303, 2, 17, 16, -3, -14, 3;
  'HBNCG',  1320, 1338, 1, 18, 16, -3, -14, 3};
fid = fopen('PMC9524653-fig30.csv');
C = textscan(fid, '%s%f%f%f%f', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
for g = 1:size(fig30, 1)
  sel = strcmp(C{1}, fig30{g, 1}) & C{3} >= fig30{g, 4};
  pubmax = C{4}(sel); pubmin = C{5}(sel);
  assert(numel(pubmax) == fig30{g, 5});
  i = (0:numel(pubmax) - 1)';
  genmax = fig30{g, 6} + fig30{g, 7} * u(fig30{g, 2} + 1 + i);
  genmin = fig30{g, 8} + fig30{g, 9} * u(fig30{g, 3} + 1 + i);
  k = abs(pubmax - genmax) <= reltol * abs(pubmax); ok = ok + nnz(k); n = n + numel(k);
  k = abs(pubmin - genmin) <= reltol * abs(pubmin); ok = ok + nnz(k); n = n + numel(k);
end
fprintf('Fig 30: %d of %d reproduced so far\n', ok, n);

% ---- Fig 32 and Fig 33: experimental = theory .* (a + b*u)
% column spec: {file, number of value columns, start of the curve's row 0 (0-based position),
%               step between published rows, first row index, [a b] per column}
% Fig 32 publishes every second row of the curve; Fig 33 every row (theta = 0 rows carry no information).
spec = {
  'fig32a', 1, [16983],               2, 0, [0.957 0.110];
  'fig32b', 3, [30182 31439 32696],   2, 2, [0.950 0.115; 0.955 0.105; 0.962 0.093];
  'fig33a', 1, [59098],               1, 0, [0.945 0.122];
  'fig33b', 3, [49037 50294 51551],   1, 0, [0.950 0.113; 0.955 0.096; 0.960 0.094]};
for s = 1:size(spec, 1)
  nc = spec{s, 2};
  fid = fopen(['PMC9524653-' spec{s, 1} '.csv']);
  C = textscan(fid, repmat('%f', 1, 3 + nc), 'Delimiter', ',', 'HeaderLines', 1);
  fclose(fid);
  theory = C{3};
  for c = 1:nc
    pub = C{3 + c};
    j = (0:numel(pub) - 1)';
    pos = spec{s, 3}(c) + spec{s, 5} + spec{s, 4} * j;
    gen = theory .* (spec{s, 6}(c, 1) + spec{s, 6}(c, 2) * u(pos + 1));
    keep = theory ~= 0;
    k = abs(pub(keep) - gen(keep)) <= reltol * abs(pub(keep));
    ok = ok + nnz(k); n = n + numel(k);
  end
end
fprintf('%d of %d claimed values reproduced in MATLAB/Octave.\n', ok, n);
if ok ~= n
  exit(1);
end
