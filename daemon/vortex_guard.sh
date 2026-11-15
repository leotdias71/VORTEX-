while true; do
    # Garante governor de performance em todas as políticas de CPU
    for policy in /sys/devices/system/cpu/cpufreq/policy*; do
        if [ -d "$policy" ] && [ -f "$policy/scaling_governor" ]; then
            if [ "$(cat "$policy/scaling_governor")" != "performance" ]; then
                echo "performance" > "$policy/scaling_governor" 2>/dev/null
            fi
        fi
    done
    
    # Reafirma parâmetros de latência de transição do kernel
    sysctl -w kernel.sched_latency_ns=6000000 &>/dev/null
    sysctl -w vm.swappiness=10 &>/dev/null
    
    sleep 30
done
