% Regenerate the district breakdown of the hourly power consumption in S2 File of
% Zhang, Kong & Simonovic, PLOS ONE 2018, 13(4): e0195727. Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word); the first two draws
% are then 0.8147 and 0.9058, MATLAB's well-known first values.
%
%   rand(927,1);                      % 927 earlier draws, unused
%   for h = 1:24                      % rows 00:00~00:59 ... 23:00~23:59
%     u = rand(1,11);                 % one draw per district
%     g = u * Total(h) / sum(u);      % shares of the published Total
%   end
%
% A published cell counts as reproduced when it is g cut off (floor) at the number of decimals it
% is printed with, or, for cells stored with 15 significant digits, g within half a unit of the 15th digit
% (plus 4 ulps, since the sum over 11 draws can differ in its last bit between implementations).

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
first = rand(1, 2);                   % check: 0.8147 0.9058 (the first two of the 927 earlier draws)
rand(925, 1);                         % the rest of the 927 earlier draws, discarded

fid = fopen('PLOS-One-2018-PMC5897001-10.1371--journal.pone.0195727-guilin-hourly-consumption.csv', 'r');
fgetl(fid);                           % header
expected = [4 5 4 7 5 9 8 5 4 7 6 4 4 11 9 4 5 4 4 6 9 9 5 8];
counts = zeros(1, 24);
for h = 1:24
  parts = strsplit(fgetl(fid), ',');
  total = str2double(parts{13});
  u = rand(1, 11);
  g = u * total / sum(u);
  for k = 1:11
    txt = parts{k + 1};
    x = str2double(txt);
    digits = strrep(txt, '.', '');
    digits = regexprep(digits, '^0+', '');
    if length(digits) >= 13
      unit = 10^(floor(log10(abs(x))) - 14);   % one unit of the 15th significant digit
      ok = abs(g(k) - x) <= 0.5 * unit + 4 * eps(x);
    else
      dot = strfind(txt, '.');
      d = length(txt) - dot;
      ok = (floor(g(k) * 10^d) / 10^d == x);
    end
    counts(h) = counts(h) + ok;
  end
end
fclose(fid);
printf('first draws: %.4f %.4f\n', first);
printf('cells reproduced per hour: %s\n', mat2str(counts));
if isequal(counts, expected)
  printf('\n%d of %d expected cells reproduced in MATLAB/Octave.\n', sum(counts), sum(expected));
else
  printf('\nMISMATCH: %d of %d expected cells reproduced in MATLAB/Octave.\n', sum(counts), sum(expected));
  exit(1);
end
