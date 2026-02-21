<CsoundSynthesizer>
<CsInstruments>

/** 
 * A detached docblock with no matching definition after it.
 */
 
; some random code
; this file ends without any valid definition for the block above

/**
 * An opcode with typeless arguments and a trailing/empty comma.
 * @param karg The k-rate arg
 * @param aarg The a-rate arg
 */
opcode TypelessOp(karg, , aarg):k
  xout karg
endop

/**
 * An opcode with typed arguments.
 */
opcode TypedOp(karg:k, aarg:a):k
  xout karg
endop

</CsInstruments>
</CsoundSynthesizer>
