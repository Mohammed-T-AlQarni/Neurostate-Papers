% MICROSTATELAB (commit 3e142e3) batch run under GNU Octave 11.3.0 (PLAN.md amendment 1).
% For every in_*.mat in `indir`: continuous EEG of one person (runs joined, EEGLAB 'boundary' events at the
% joins), Koenig maps; calls MICROSTATELAB's own AssignMStates + QuantifyMSDynamics, unchanged, with
%   setting 1 'peak':   PeakFit 1 (MICROSTATELAB default: fit at GFP peaks, interpolate between)
%   setting 2 'smooth': PeakFit 0, b 30 ms, lambda 5 (all samples, Pascual-Marqui smoothing)
% and writes out_*.mat with the measures. Usage:
%   octave-cli --eval "msl_batch('<indir>', '<outdir>', '<microstates folder>')"
function msl_batch(indir, outdir, msdir)
  addpath(fullfile(msdir, 'analysis_functions', 'fitting_functions'));
  addpath(fullfile(msdir, 'analysis_functions', 'helper_functions'));
  warning('off', 'all');
  TI.name = 'Koenig2002'; TI.SortedBy = 'N/A'; TI.TemplateLabels = {'A', 'B', 'C', 'D'};
  P(1).PeakFit = 1; P(1).b = 0;  P(1).lambda = 5; names{1} = 'peak';
  P(2).PeakFit = 0; P(2).b = 30; P(2).lambda = 5; names{2} = 'smooth';
  files = dir(fullfile(indir, 'in_*.mat'));
  for f = 1:numel(files)
    S = load(fullfile(indir, files(f).name));
    eeg.data = double(S.data); eeg.srate = double(S.srate);
    eeg.event = struct('type', {}, 'latency', {});
    for b = 1:numel(S.boundaries)
      eeg.event(b).type = 'boundary'; eeg.event(b).latency = double(S.boundaries(b));
    end
    for s = 1:numel(P)
      [MSClass, gfp, IndGEVs] = AssignMStates(eeg, double(S.maps), P(s), true);
      if isempty(MSClass)
        R.(names{s}).ok = 0;
        continue;
      end
      q = QuantifyMSDynamics(MSClass, gfp, eeg.srate, TI, IndGEVs);
      R.(names{s}).ok = 1;
      R.(names{s}).MeanDuration = q.MeanDuration;
      R.(names{s}).MeanOccurrence = q.MeanOccurrence;
      R.(names{s}).Coverage = q.Coverage;
      R.(names{s}).IndExpVar = q.IndExpVar;
      R.(names{s}).TotalExpVar = q.TotalExpVar;
      R.(names{s}).TotalTime = q.TotalTime;
      R.(names{s}).OrgTM = q.OrgTM;
      R.(names{s}).Assigned = mean(MSClass(:) > 0);
    end
    save('-mat7-binary', fullfile(outdir, strrep(files(f).name, 'in_', 'out_')), 'R');
  end
  printf('msl_batch: %d files\n', numel(files));
end
