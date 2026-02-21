<CsoundSynthesizer>
<CsInstruments>

/**
 * A UDO with too many params.
 * @param a1 the first arg
 * @param a2 the extra arg
 */
opcode MissingArg, a, kk
  kamp, kcps xin
  xout a
endop

/**
 * A UDO with too many returns.
 * @return out1 first out
 * @return out2 extra out
 */
opcode MissingRet, a, kk
  kamp, kcps xin
  xout a
endop

/**
 * A new style UDO missing a param.
 * @param a1 the first arg
 */
opcode MissingParamNew(a1:a, k1:k):a
  xout a1
endop

</CsInstruments>
</CsoundSynthesizer>
