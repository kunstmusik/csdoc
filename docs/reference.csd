/**
 * This opcode generates a sine wave using the sin() function.
 * It is a simple example of a UDO documentation.
 * 
 * @param kamp Amplitude (0-1 usually)
 * @param kcps Frequency in Hz
 * @return aout Audio signal
 */
opcode sine_wave, a, kk
  kamp, kcps xin
  aout = sin(kcps * 2 * 3.14159 / sr) * kamp
  xout aout
endop

/**
 * Simple Reverb Instrument.
 * 
 * Uses the `reverb` opcode.
 * 
 * @param p4 Input gain
 * @param p5 Reverb time (k-rate)
 */
instr SimpleReverb
  ain in
  aout reverb ain, p5
  out aout * p4
endin

/**
 * Filter configuration structure.
 * 
 * @param cut Cutoff frequency
 * @param res Resonance
 */
struct FilterConfig
  k cut
  k res
endstruct
#include "lib/math.inc"

/**
 * Multiple returns UDO.
 * 
 * Documents how to handle multiple output arguments.
 * 
 * @param kamp Amplitude
 * @param kcps Frequency
 * @return aLeft Left channel audio
 * @return aRight Right channel audio
 */
opcode multi_out, aa, kk
  kamp, kcps xin
  a1 oscil kamp, kcps
  xout a1, a1
endop

/**
 * Overloaded oscillator (Mono).
 * @param kamp Amplitude
 * @param kcps Frequency
 * @return aout Mono audio
 */
opcode my_osc, a, kk
  ka, kf xin
  xout oscil(ka, kf)
endop

/**
 * Overloaded oscillator (Stereo).
 * @param kamp Amplitude
 * @param kcps Frequency
 * @return aL Left audio
 * @return aR Right audio
 */
opcode my_osc, aa, kk
  ka, kf xin
  asig oscil(ka, kf)
  xout asig, asig
endop

/**
 * Csound 7 new-style UDO (Simple).
 * @param kamp Amplitude
 * @param kcps Frequency
 * @return aout Mono audio
 */
opcode test7_1(kamp:k, kcps:k):a
  asig oscil kamp, kcps
  xout asig
endop

/**
 * Csound 7 new-style UDO (Complex/Struct).
 * @param i1 Integer param
 * @param m1 MyStruct param
 * @return iout Result
 */
opcode test7_2(i1:i, m1:MyStruct):i
  xout i1
endop

/**
 * Process a filter configuration.
 * 
 * @param {FilterConfig} config The configuration object to process
 * @return {FilterConfig} updated_config The modified configuration
 */
opcode process_filter, 0, S
  Sconfig xin
  ; logical processing here
  xout
endop
