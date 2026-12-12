#pragma once

#ifdef __cplusplus
extern "C" {
#endif

typedef struct Board Board;
const char* field_identity(void);
Board* field_create(int batch);
void field_destroy(Board* board);
void field_reset(Board* board);
/* One tick. Caller owns contiguous double arrays [batch, declared ports, components].
   The manifest specifies 1 component for a dip relay or 2 for a fly arrow.
   Mixed boards pack ports in order per batch item. Sum input_widths or
   output_widths from the manifest for the corresponding stride in doubles.
   Use separate input and output buffers and serialize calls on each handle. */
void field_step(Board* board, const double* drives, double* output);

#ifdef __cplusplus
}
#endif
