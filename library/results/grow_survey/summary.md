
### KAPPA = 0.5 (a new skill: squash one axis per slice)


**grow_1x** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)

| part | reset err | relearn err | keep | smooth | sleep_self |
|---|---|---|---|---|---|
| angle_field_s1 | 0.0539 | 0.0217 | +0.65 [+0.64, +0.75] | +0.56 [+0.14, +0.77] | +0.86 [+0.60, +0.90] |
| frelay_L1H3_s3 | 0.0262 | 0.0058 | +0.42 [+0.39, +0.64] | +0.40 [-0.00, +0.47] | +0.85 [+0.85, +0.89] |
| nangle_field_s1 | 0.0392 | 0.0161 | +0.83 [+0.76, +0.89] | +0.54 [+0.29, +0.55] | +0.94 [+0.85, +0.95] |
| seek_v3_field_s1 | 0.0323 | 0.0110 | +0.62 [+0.23, +0.67] | +0.39 [+0.20, +0.42] | +0.85 [+0.84, +0.88] |
| wave_invert_field_s3 | 0.0284 | 0.0069 | +0.68 [+0.63, +0.86] | +0.74 [+0.71, +0.84] | +0.92 [+0.89, +0.97] |
| all (median, count > 0.5) | | | +0.65 (12/15) | +0.47 (7/15) | +0.88 (15/15) |

**grow_2x** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)

| part | reset err | relearn err | keep | smooth | sleep_self |
|---|---|---|---|---|---|
| angle_field_s1 | 0.0459 | 0.0185 | +0.48 [+0.07, +0.69] | +0.09 [-0.06, +0.72] | +0.60 [+0.52, +0.85] |
| frelay_L1H3_s3 | 0.0259 | 0.0055 | +0.47 [+0.45, +0.61] | +0.41 [+0.27, +0.53] | +0.84 [+0.83, +0.90] |
| nangle_field_s1 | 0.0376 | 0.0154 | +0.66 [+0.60, +0.72] | +0.43 [+0.26, +0.54] | +0.88 [+0.78, +0.92] |
| seek_v3_field_s1 | 0.0303 | 0.0100 | +0.46 [+0.19, +0.56] | +0.25 [+0.22, +0.38] | +0.80 [+0.79, +0.84] |
| wave_invert_field_s3 | 0.0282 | 0.0067 | +0.65 [+0.65, +0.83] | +0.74 [+0.72, +0.85] | +0.88 [+0.88, +0.98] |
| all (median, count > 0.5) | | | +0.60 (9/15) | +0.41 (6/15) | +0.84 (15/15) |

**shrink_half** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)

| part | reset err | relearn err | keep | sleep_self |
|---|---|---|---|---|
| angle_field_s1 | 0.0804 | 0.0288 | +0.77 [+0.37, +0.86] | +0.95 [+0.84, +1.07] |
| frelay_L1H3_s3 | 0.0376 | 0.0086 | +0.45 [+0.24, +0.46] | +1.00 [+0.99, +1.00] |
| nangle_field_s1 | 0.0443 | 0.0179 | +0.84 [+0.71, +0.92] | +0.99 [+0.97, +1.00] |
| seek_v3_field_s1 | 0.0326 | 0.0147 | +0.68 [+0.58, +0.75] | +1.03 [+0.87, +1.04] |
| wave_invert_field_s3 | 0.0315 | 0.0086 | +0.75 [+0.16, +0.80] | +0.97 [+0.93, +1.00] |
| all (median, count > 0.5) | | | +0.71 (10/15) | +0.99 (15/15) |

Share of the small cloud's learned gain variance beyond harmonics 0-2: median 0.42 [0.19, 0.75] over 15 lineages


### KAPPA = 1 (nothing new: only the sample's own losses)


**grow_1x** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)

| part | reset err | relearn err | keep | smooth | sleep_self |
|---|---|---|---|---|---|
| angle_field_s1 | 0.0094 | 0.0019 | +0.55 [-0.82, +0.63] | -0.03 [-0.89, +0.49] | +0.59 [-1.46, +0.71] |
| frelay_L1H3_s3 | 0.0050 | 0.0007 | -1.60 [-3.42, -0.42] | -1.71 [-3.15, -0.64] | +0.58 [-0.06, +0.83] |
| nangle_field_s1 | 0.0029 | 0.0006 | +0.16 [-0.59, +0.66] | -0.52 [-1.20, +0.62] | +0.68 [+0.29, +0.72] |
| seek_v3_field_s1 | 0.0071 | 0.0014 | -0.41 [-1.03, +0.20] | -0.05 [-1.45, +0.13] | +0.31 [+0.13, +0.36] |
| wave_invert_field_s3 | 0.0075 | 0.0015 | +0.05 [-1.08, +0.23] | -0.34 [-0.45, +0.31] | +0.39 [+0.35, +0.73] |
| all (median, count > 0.5) | | | -0.41 (3/15) | -0.45 (1/15) | +0.39 (7/15) |

**grow_2x** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)

| part | reset err | relearn err | keep | smooth | sleep_self |
|---|---|---|---|---|---|
| angle_field_s1 | 0.0064 | 0.0007 | -0.26 [-1.75, -0.23] | -0.61 [-1.72, -0.02] | +0.24 [-1.91, +0.54] |
| frelay_L1H3_s3 | 0.0056 | 0.0004 | -0.91 [-1.62, +0.20] | -1.37 [-1.77, +0.28] | +0.43 [+0.28, +0.80] |
| nangle_field_s1 | 0.0015 | 0.0003 | -0.20 [-4.22, +0.45] | -0.82 [-6.06, +0.32] | +0.36 [-2.23, +0.54] |
| seek_v3_field_s1 | 0.0028 | 0.0005 | -0.78 [-6.32, -0.41] | -0.82 [-5.99, -0.68] | -1.84 [-2.64, +0.28] |
| wave_invert_field_s3 | 0.0053 | 0.0011 | -0.78 [-1.18, +0.18] | -0.90 [-1.55, +0.22] | +0.18 [+0.11, +0.49] |
| all (median, count > 0.5) | | | -0.78 (0/15) | -0.82 (0/15) | +0.28 (3/15) |

**shrink_half** (skill kept = (reset - arm) / (reset - relearn at that size); 1 = as good as learning there, 0 = genome only, < 0 worse than genome)

| part | reset err | relearn err | keep | sleep_self |
|---|---|---|---|---|
| angle_field_s1 | 0.0280 | 0.0080 | -0.11 [-0.12, +0.79] | +0.98 [+0.98, +1.00] |
| frelay_L1H3_s3 | 0.0134 | 0.0039 | -0.11 [-0.56, +0.01] | +0.98 [+0.98, +1.05] |
| nangle_field_s1 | 0.0062 | 0.0025 | -0.03 [-3.04, +0.44] | +0.98 [+0.91, +1.02] |
| seek_v3_field_s1 | 0.0201 | 0.0078 | +0.46 [+0.04, +0.51] | +0.95 [+0.94, +1.05] |
| wave_invert_field_s3 | 0.0142 | 0.0051 | +0.01 [-0.96, +0.32] | +0.96 [+0.93, +1.02] |
| all (median, count > 0.5) | | | +0.01 (2/15) | +0.98 (15/15) |

Share of the small cloud's learned gain variance beyond harmonics 0-2: median 0.44 [0.27, 0.93] over 15 lineages
