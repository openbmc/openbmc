# Exclude tests that fail to configure
ZEPHYRTESTS:remove = " condvar \
    events \
    fatal \
    fifo \
    fpu_sharing \
    lifo \
    mbox \
    mem_heap \
    mem_pool \
    mem_protect \
    mem_slab \
    msgq \
    mutex \
    pipe \
    profiling \
    sched \
    semaphore \
    stack \
    threads \
    tickless \
    timer \
    usage \
    workq"

# Exclude tests that are not currently compiling
ZEPHYRTESTS:remove = "spinlock sleep_convert"

ZEPHYRTESTS:remove:96b-avenger96 = "common device poll queue sleep"
ZEPHYRTESTS:remove:stm32mp157c-dk2 = "common device poll queue sleep"

# List of all available kernel tests
ZEPHYRTESTS = " \
    cleanup \
    common \
    condvar \
    context \
    device \
    early_sleep \
    events \
    fatal \
    fifo \
    fpu_sharing \
    lifo \
    mbox \
    mem_heap \
    mem_protect \
    mem_slab \
    msgq \
    mutex \
    obj_tracking \
    pending \
    pipe \
    poll \
    profiling \
    queue \
    sched \
    semaphore \
    sleep \
    sleep_convert \
    spinlock \
    stack \
    threads \
    tickless \
    timeout \
    timeout_pending \
    timer \
    usage \
    workq \
    "
