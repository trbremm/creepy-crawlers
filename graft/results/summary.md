## Whole cycles right, by beat length (TEST pairs; 540 streams per arm)

| arm | 2-4 | 5-16 | 20-50 | 64-97 | all | accent surprise, bits | base surprise, bits |
|---|---|---|---|---|---|---|---|
| no graft | 0.244 | 0.000 | 0.000 | 0.000 | 0.041 | 7.09 | 0.312 |
| value port: perfect 'now' × one shared direction (block 1, 16×) | 0.340 | 0.030 | 0.233 | 0.137 | 0.156 | 3.57 | 0.493 |
| value port told the word (last layer; ceiling, a leak by design) | 0.835 | 0.980 | 1.000 | 0.996 | 0.964 | 0.02 | 0.312 |
| index port, true period | 0.940 | 0.958 | 0.978 | 1.000 | 0.967 | 0.54 | 0.168 |
| **index port, rings 9 + 11 (20 cells)** | 0.940 | 0.958 | 0.978 | 1.000 | 0.967 | 0.54 | 0.168 |
| index port, counter (101 cells) | 0.940 | 0.958 | 0.978 | 1.000 | 0.967 | 0.54 | 0.168 |
| index port, rings 4 + 5 (9 cells, beats to 20) | 0.940 | 0.958 | 0.187 | 0.000 | 0.581 | 5.26 | 0.184 |
| index port, only at the 'now' position | 0.822 | 0.980 | 1.000 | 0.993 | 0.961 | 0.27 | 0.305 |
| index port, every earlier match (a mean) | 0.945 | 0.996 | 1.000 | 1.000 | 0.989 | 0.28 | 0.198 |
| control: scrambled entries | 0.244 | 0.000 | 0.000 | 0.000 | 0.041 | 8.81 | 0.489 |
| control: wrong distance | 0.228 | 0.000 | 0.000 | 0.000 | 0.038 | 8.65 | 0.461 |
| control: random place | 0.131 | 0.040 | 0.000 | 0.000 | 0.037 | 9.83 | 0.892 |

## Bits per cycle: what the model still has to guess

| beat d | log2 d | no graft | rings | value port told the word |
|---|---|---|---|---|
| 2 | 1.00 | 2.26 | 0.77 | 1.16 |
| 3 | 1.58 | 3.78 | 1.01 | 1.72 |
| 4 | 2.00 | 5.24 | 1.22 | 1.97 |
| 5 | 2.32 | 6.28 | 1.38 | 2.12 |
| 6 | 2.58 | 6.99 | 1.52 | 2.09 |
| 7 | 2.81 | 7.34 | 1.60 | 2.14 |
| 8 | 3.00 | 7.70 | 1.70 | 2.13 |
| 10 | 3.32 | 8.70 | 1.96 | 2.26 |
| 12 | 3.58 | 9.33 | 2.16 | 2.38 |
| 16 | 4.00 | 10.39 | 2.62 | 2.54 |
| 20 | 4.32 | 11.17 | 3.10 | 2.78 |
| 24 | 4.58 | 11.79 | 3.65 | 2.96 |
| 32 | 5.00 | 12.65 | 4.77 | 3.27 |
| 40 | 5.32 | 13.43 | 5.84 | 3.55 |
| 50 | 5.64 | 14.18 | 7.09 | 3.99 |
| 64 | 6.00 | 15.18 | 8.63 | 4.50 |
| 81 | 6.34 | 16.21 | 9.45 | 5.17 |
| 97 | 6.60 | 16.94 | 9.30 | 5.65 |

Rings and counter give identical scores on 540 of 540 streams.

## Trained LoRA (rank 8, 1,200 steps, periods 2-16), whole cycles right on the TEST pairs

| run | numbers trained | 2-4 | 5-16 | 20-50 | 64-97 |
|---|---|---|---|---|---|
| pool seed 0 | 294912 | 0.386 | 0.092 | 0.000 | 0.000 |
| pool seed 1 | 294912 | 0.288 | 0.061 | 0.000 | 0.000 |
| pool seed 2 | 294912 | 0.318 | 0.129 | 0.002 | 0.000 |
| calib seed 0 | 294912 | 0.616 | 0.022 | 0.000 | 0.000 |

## Probe: window

- arm bare, d 8, window 9, tokens_right 0.712, cycles 0.000, accent_right 0.100
- arm graft, d 8, window 9, tokens_right 1.000, cycles 1.000, accent_right 1.000
- arm bare, d 16, window 17, tokens_right 0.919, cycles 0.000, accent_right 0.000
- arm graft, d 16, window 17, tokens_right 1.000, cycles 1.000, accent_right 1.000
- arm bare, d 40, window 41, tokens_right 0.965, cycles 0.000, accent_right 0.000
- arm graft, d 40, window 41, tokens_right 1.000, cycles 1.000, accent_right 1.000
