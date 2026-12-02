# T22: gold-contract violations per checked schema, by round

```
kind          too_strong:Inclusion  too_strong:Key  too_strong:NotNull  too_weak:Inclusion  too_weak:Key  too_weak:NotNull
run    round                                                                                                              
C2-F1  0                     0.197           1.482               9.679               0.218         0.395             0.084
       1                     0.189           1.629               9.789               0.242         0.409             0.072
       2                     0.180           1.633               9.829               0.234         0.402             0.073
       3                     0.184           1.630               9.823               0.241         0.411             0.073
       4                     0.180           1.633               9.829               0.234         0.402             0.073
C2-F1R 0                     0.197           1.482               9.679               0.218         0.395             0.084
       1                     0.186           1.616               9.770               0.239         0.475             0.069
       2                     0.175           1.629               9.803               0.244         0.473             0.073
       3                     0.175           1.635               9.790               0.244         0.460             0.070
       4                     0.182           1.637               9.828               0.245         0.462             0.073
C2-F2  0                     0.197           1.482               9.679               0.218         0.395             0.084
       1                     0.199           0.527               7.981               0.262         0.448             0.164
       2                     0.255           0.636               8.303               0.297         0.448             0.133
       3                     0.239           0.704               7.915               0.493         0.535             0.070
       4                     0.230           0.951               8.115               0.443         0.426             0.098
C2-F3  0                     0.197           1.482               9.679               0.218         0.395             0.084
       1                     0.195           0.544               8.047               0.233         0.443             0.173
       2                     0.241           0.628               8.221               0.303         0.434             0.110
       3                     0.266           0.750               8.078               0.453         0.578             0.094
       4                     0.184           0.939               7.918               0.510         0.551             0.082
```

Schemas checked per round:

```
run    C2-F1  C2-F1R  C2-F2  C2-F3
round                             
0        380     380    380    380
1        318     318    317    318
2        316     315    165    145
3        316     315     71     64
4        316     314     61     49
```

# Revisions: toward or away from gold (violations without NotNull)

- C2-F1: 1265 revisions; toward 15, away 14, same 1236
  - too_strong:Inclusion:down 4, too_strong:Inclusion:up 2, too_strong:Key:down 12, too_strong:Key:up 5, too_strong:NotNull:down 8, too_strong:NotNull:up 8, too_weak:Inclusion:down 4, too_weak:Inclusion:up 6, too_weak:Key:down 5, too_weak:Key:up 8, too_weak:NotNull:down 1
- C2-F1R: 1261 revisions; toward 18, away 24, same 1219
  - too_strong:Inclusion:down 7, too_strong:Inclusion:up 6, too_strong:Key:down 15, too_strong:Key:up 5, too_strong:NotNull:down 12, too_strong:NotNull:up 11, too_weak:Inclusion:down 3, too_weak:Inclusion:up 7, too_weak:Key:down 4, too_weak:Key:up 18, too_weak:NotNull:down 4, too_weak:NotNull:up 3
- C2-F2: 613 revisions; toward 253, away 60, same 300
  - too_strong:Inclusion:down 2, too_strong:Inclusion:up 8, too_strong:Key:down 239, too_strong:Key:up 37, too_strong:NotNull:down 166, too_strong:NotNull:up 146, too_weak:Inclusion:down 9, too_weak:Inclusion:up 8, too_weak:Key:down 27, too_weak:Key:up 30, too_weak:NotNull:down 22, too_weak:NotNull:up 24
- C2-F3: 575 revisions; toward 261, away 67, same 247
  - too_strong:Inclusion:down 5, too_strong:Inclusion:up 9, too_strong:Key:down 248, too_strong:Key:up 41, too_strong:NotNull:down 160, too_strong:NotNull:up 134, too_weak:Inclusion:down 7, too_weak:Inclusion:up 6, too_weak:Key:down 26, too_weak:Key:up 35, too_weak:NotNull:down 21, too_weak:NotNull:up 22
