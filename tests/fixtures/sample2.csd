<CsoundSynthesizer>
<CsOptions>
</CsOptions>
<CsInstruments>

sr = 44100
ksmps = 1
nchnls = 2
0dbfs = 1

#include "inc.udo"

/**
 * A simple oscillator UDO.
 * @param kamp Amplitude
 * @param kcps Frequency
 * @return aout Audio output
 */
opcode MyOsc, a, kk
  kamp, kcps xin
  aout oscil kamp, kcps
  xout aout
endop

/**
 * A reverberator instrument.
 * @param p4 Input gain
 * @param p5 Reverb time
 */
instr Reverb
  ain in
  aout reverb ain, p5
  out aout * p4
endin

/**
 * A simple struct.
 * @param field1 First field
 * @param field2 Second field
 */
struct MyStruct field1:k, field2:k

</CsInstruments>
<CsScore>

</CsScore>
</CsoundSynthesizer>
