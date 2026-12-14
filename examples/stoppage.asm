# Show three minutes of stoppage time, including zero.
set $t0, 3
set $t1, 1
tick:
    show $t0
    jz $t0, full_time
    sub $t0, $t1
    jump tick
full_time:
    whistle
