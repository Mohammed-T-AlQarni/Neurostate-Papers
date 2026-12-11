% Stand-in for MATLAB's contains(str, pattern), which GNU Octave 11.3.0 lacks; only the toolbox's use
% (a character flag string and one pattern) is supported. MICROSTATELAB itself is not changed.
function tf = contains(str, pattern)
  tf = ~isempty(strfind(str, pattern));
end
