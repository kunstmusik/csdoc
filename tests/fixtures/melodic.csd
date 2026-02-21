<CsoundSynthesizer>
<CsInstruments>

/** Experimental opcode for generating melodic lines given array of durations, pitches, and amplitudes. Durations follow dur_seq practice that negative values are rests. Pitch and amp array indexing wraps according to their array lengths given index of non-rest duration value currently fired. */ 
opcode melodic(itick, kdurs[], kpchs[], kamps[]):(i,i,i)

  idur = 1
  ipch = 60
  iamp = 0.5
  xout idur, ipch, iamp
endop

</CsInstruments>
</CsoundSynthesizer>
