% Paper 3 Q1: MICROSTATELAB (commit 3e142e3) under GNU Octave 11.3.0 on the inputs written by
% p3_q1_crosscheck.py prep. Calls only MICROSTATELAB's own fitting functions, unchanged:
%   AssignMStates (labels) and QuantifyMSDynamics (measures).
% Settings: all samples without smoothing (PeakFit 0, b 0); all samples with Pascual-Marqui smoothing
% (PeakFit 0, b 30 ms, lambda 5 = MICROSTATELAB defaults); GFP-peak fitting (PeakFit 1, its default).
% Usage: octave-cli --eval "p3_q1_microstatelab('<work folder>', '<microstates folder>')"
function p3_q1_microstatelab(work, msdir)
  addpath(fullfile(msdir, 'analysis_functions', 'fitting_functions'));
  addpath(fullfile(msdir, 'analysis_functions', 'helper_functions'));
  files = dir(fullfile(work, 'p*_in.mat'));
  TI.name = 'Koenig2002'; TI.SortedBy = 'N/A'; TI.TemplateLabels = {'A', 'B', 'C', 'D'};
  for f = 1:numel(files)
    S = load(fullfile(work, files(f).name));
    runs = S.runs; Maps = S.maps;
    nr = numel(runs);
    msl_raw = cell(1, nr); msl_pm = cell(1, nr); msl_peak = cell(1, nr);
    longest = 1; best = 0;
    for r = 1:nr
      eeg.data = double(runs{r}); eeg.srate = 128; eeg.event = struct('type', {}, 'latency', {});
      p0.PeakFit = 0; p0.b = 0; p0.lambda = 5;
      msl_raw{r} = AssignMStates(eeg, Maps, p0, true);
      p1.PeakFit = 0; p1.b = 30; p1.lambda = 5;
      msl_pm{r} = AssignMStates(eeg, Maps, p1, true);
      p2.PeakFit = 1; p2.b = 0; p2.lambda = 5;
      msl_peak{r} = AssignMStates(eeg, Maps, p2, true);
      if size(eeg.data, 2) > best; best = size(eeg.data, 2); longest = r; end
    end
    % measures with MICROSTATELAB's own definitions, on Pycrostates-identical labels of the longest run
    % (the no-smoothing labels; identical to ours if Q1 passes)
    eeg.data = double(runs{longest});
    [MSClass, gfp, IndGEVs] = AssignMStates(eeg, Maps, p0, true);
    quant = QuantifyMSDynamics(MSClass, gfp, 128, TI, IndGEVs);
    quant = rmfield(quant, {'DurationDist', 'GFPDist', 'MSClass', 'GFP'});
    out = strrep(files(f).name, '_in.mat', '_out.mat');
    save('-mat7-binary', fullfile(work, out), 'msl_raw', 'msl_pm', 'msl_peak', 'quant');
    printf('%s done (%d runs)\n', files(f).name, nr);
  end
end
