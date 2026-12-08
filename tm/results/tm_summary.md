# Imprecise Turing machine: summary

## Training (one tick, 1,000 random 12-cell tapes, clean inputs)

| arm | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| a | 1.000 | 1.000 | 1.000 |
| b | 1.000 | 1.000 | 1.000 |
| c | 1.000 | 1.000 | 1.000 |

## Long runs, no added noise (first wrong tick; "ok" = none in the run)

| arm s | n=4 | n=6 | n=8 | n=12 | n=16 | n=32 | n=64 |
|---|---|---|---|---|---|---|---|
| a_s1 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| a_s1 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| a_s2 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| a_s2 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| a_s3 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| a_s3 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| b_s1 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| b_s1 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| b_s2 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| b_s2 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| b_s3 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| b_s3 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| c_s1 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| c_s1 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| c_s2 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| c_s2 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| c_s3 soft | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |
| c_s3 clean | ok (halt 57/57) | ok (halt 247/247) | ok (halt 1013/1013) | ok (halt 16369/16369) | ok | ok | ok |

## Noise sweep (soft feedback; first wrong tick in 3 noise seeds, of 5,000; eps = tape blur per tick, sigma = neuron noise)

| n, eps, sigma | a_s1 | a_s2 | a_s3 | b_s1 | b_s2 | b_s3 | c_s1 | c_s2 | c_s3 |
|---|---|---|---|---|---|---|---|---|---|
| 8, 0.3, 0 | 2/2/1 | 2/3/2 | 4/4/4 | 421/801/15 | ok/ok/ok | ok/ok/929 | ok/ok/1426 | ok/ok/ok | ok/ok/ok |
| 8, 0.5, 0 | 1/1/1 | 2/1/1 | 2/1/1 | 2/1/2 | 3/1/2 | 2/1/2 | 2/1/1 | 1/1/1 | 3/6/3 |
| 8, 0.6, 0 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| 8, 0.7, 0 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| 8, 0, 0.1 | 50/57/72 | 8/18/2 | 2/1/10 | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok |
| 8, 0, 0.2 | 2/8/3 | 4/4/1 | 1/1/1 | 58/32/87 | 348/159/45 | 11/94/89 | 41/80/110 | 4699/ok/ok | 194/84/1002 |
| 8, 0, 0.3 | 1/1/2 | 2/1/1 | 1/1/1 | 40/31/4 | 22/1/4 | 2/5/1 | 7/1/3 | 4/5/6 | 76/38/25 |
| 8, 0.5, 0.2 | 1/1/1 | 1/1/1 | 1/1/1 | 2/1/2 | 2/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| 32, 0.3, 0 | 5/6/4 | 7/3/6 | 17/4/15 | 449/765/1547 | ok/ok/ok | 1171/610/2988 | 1827/350/2103 | ok/137/2103 | ok/ok/3776 |
| 32, 0.5, 0 | 1/1/1 | 1/1/2 | 1/1/1 | 1/1/1 | 1/1/2 | 1/1/1 | 1/1/1 | 1/1/1 | 3/2/4 |
| 32, 0.6, 0 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| 32, 0.7, 0 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 |
| 32, 0, 0.1 | 26/78/21 | 4/4/8 | 3/5/1 | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok | ok/ok/ok |
| 32, 0, 0.2 | 2/9/1 | 4/1/3 | 1/1/1 | 18/687/163 | 76/163/142 | 178/80/84 | 18/147/15 | 175/947/216 | 317/146/147 |
| 32, 0, 0.3 | 1/1/1 | 1/1/1 | 1/1/1 | 11/6/3 | 8/39/1 | 2/4/3 | 11/6/5 | 3/2/39 | 30/46/20 |
| 32, 0.5, 0.2 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/1 | 1/1/2 |

## Halt light (OR tree, 3 tree seeds per machine): exact = lit first at the true halt tick, no false alarms, no misses

| machine | sigma | exact cases | false alarms | misses |
|---|---|---|---|---|
| a_s1 | 0 | 12/12 | 0 | 0 |
| a_s1 | 0.1 | 0/12 | 3591 | 1809 |
| a_s2 | 0 | 12/12 | 0 | 0 |
| a_s2 | 0.1 | 0/12 | 0 | 2412 |
| a_s3 | 0 | 12/12 | 0 | 0 |
| a_s3 | 0.1 | 0/12 | 52599 | 0 |
| b_s1 | 0 | 12/12 | 0 | 0 |
| b_s1 | 0.1 | 12/12 | 0 | 0 |
| b_s2 | 0 | 12/12 | 0 | 0 |
| b_s2 | 0.1 | 12/12 | 0 | 0 |
| b_s3 | 0 | 12/12 | 0 | 0 |
| b_s3 | 0.1 | 12/12 | 0 | 0 |
| c_s1 | 0 | 12/12 | 0 | 0 |
| c_s1 | 0.1 | 12/12 | 0 | 0 |
| c_s2 | 0 | 12/12 | 0 | 0 |
| c_s2 | 0.1 | 12/12 | 0 | 0 |
| c_s3 | 0 | 12/12 | 0 | 0 |
| c_s3 | 0.1 | 12/12 | 0 | 0 |
