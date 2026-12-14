# Five attempts by one team. Read 1 for a goal or 0 for a miss.
set $t0, 0
set $t1, 5
set $t2, 1
next_kick:
    kick $t3
    add $t0, $t3
    sub $t1, $t2
    jz $t1, result
    jump next_kick
result:
    show $t0
    whistle
