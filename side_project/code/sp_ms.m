% Side project, section 6 of PLAN.md: MICROSTATELAB (commit 3e142e3) functions, unchanged, under GNU Octave 11.3.0.
%   sp_ms('cluster', indir, outdir, msdir, K, restarts, seed)
%       for every in_*.mat (one person: data [19 x n], seglen = clean-run lengths), GFP peaks of every run as
%       pop_FindMSMaps does (MaxMaps inf), then eeg_kMeans(peaks', K, restarts, [], 'n', []) - the call
%       pop_FindMSMaps makes with its defaults (polarity ignored, normalised) - writes maps_*.mat
%   sp_ms('combine', infile, outfile, msdir, seed)
%       infile holds `all` [nPersons x K x 19]; PermutedMeanMaps(all, false, [], 100, false), as pop_CombMSMaps
%   sp_ms('fit', indir, outdir, msdir, mapsfile)
%       for every in_*.mat (one awakening: data, boundaries), AssignMStates with PeakFit 1 (GFP peaks, as in
%       Paper 3) and QuantifyMSDynamics; writes out_*.mat with GEV, duration, occurrence, coverage per map
function sp_ms(mode, varargin)
  warning('off', 'all');
  switch mode
    case 'cluster'
      [indir, outdir, msdir, K, restarts, seed] = varargin{:};
      add(msdir); rand('seed', seed); randn('seed', seed); rand('state', seed); randn('state', seed);
      files = dir(fullfile(indir, 'in_*.mat'));
      for f = 1:numel(files)
        S = load(fullfile(indir, files(f).name));
        X = double(S.data); L = double(S.seglen(:))'; e = cumsum(L); b = [1, e(1:end-1) + 1];
        P = [];
        for s = 1:numel(L)
          seg = X(:, b(s):e(s));
          gfp = std(seg, 1, 1);
          pk = find([false (gfp(1:end-2) < gfp(2:end-1) & gfp(2:end-1) > gfp(3:end)) false]);
          P = [P seg(:, pk)];
        end
        [maps, ~, ~, ev] = eeg_kMeans(P', K, restarts, [], 'n', []);
        npeaks = size(P, 2);
        save('-mat7-binary', fullfile(outdir, strrep(files(f).name, 'in_', 'maps_')), 'maps', 'ev', 'npeaks');
      end
      printf('cluster: %d persons\n', numel(files));
    case 'combine'
      [infile, outfile, msdir, seed] = varargin{:};
      add(msdir); rand('seed', seed); rand('state', seed);
      S = load(infile);
      [MeanMap, SortedMaps, OldMapFit, SharedVar] = PermutedMeanMaps(double(S.all), false, [], 100, false);
      MeanMap = squeeze(MeanMap); SortedMaps = double(SortedMaps);
      save('-mat7-binary', outfile, 'MeanMap', 'SortedMaps', 'OldMapFit', 'SharedVar');
    case 'fit'
      [indir, outdir, msdir, mapsfile] = varargin{:};
      add(msdir);
      M = load(mapsfile); maps = double(M.maps);
      K = size(maps, 1);
      TI.name = 'side_project'; TI.SortedBy = 'N/A'; TI.TemplateLabels = arrayfun(@(k) sprintf('m%d', k), 1:K, 'UniformOutput', false);
      P.PeakFit = 1; P.b = 0; P.lambda = 5;
      files = dir(fullfile(indir, 'in_*.mat'));
      for f = 1:numel(files)
        S = load(fullfile(indir, files(f).name));
        eeg.data = double(S.data); eeg.srate = double(S.srate);
        eeg.event = struct('type', {}, 'latency', {});
        bb = double(S.boundaries);
        for b = 1:numel(bb)
          eeg.event(b).type = 'boundary'; eeg.event(b).latency = bb(b);
        end
        [MSClass, gfp, IndGEVs] = AssignMStates(eeg, maps, P, true);
        R.ok = ~isempty(MSClass);
        if R.ok
          q = QuantifyMSDynamics(MSClass, gfp, eeg.srate, TI, IndGEVs);
          R.gev = q.IndExpVar; R.duration = q.MeanDuration; R.occurrence = q.MeanOccurrence;
          R.coverage = q.Coverage; R.total_time = q.TotalTime; R.assigned = mean(MSClass(:) > 0);
        end
        save('-mat7-binary', fullfile(outdir, strrep(files(f).name, 'in_', 'out_')), 'R');
      end
      printf('fit: %d files\n', numel(files));
  end
end

function add(msdir)
  addpath(fullfile(fileparts(mfilename('fullpath')), 'octave_compat'));
  addpath(fullfile(msdir, 'analysis_functions', 'clustering_functions'));
  addpath(fullfile(msdir, 'analysis_functions', 'fitting_functions'));
  addpath(fullfile(msdir, 'analysis_functions', 'helper_functions'));
  addpath(fullfile(msdir, 'analysis_functions', 'sorting_functions'));
end
