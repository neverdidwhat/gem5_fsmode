from gem5.utils.requires import requires   
from gem5.components.boards.arm_board import ArmBoard   
from gem5.components.memory.single_channel import SingleChannelDDR3_1600   
# 修改 1: 导入 Classic 缓存而不是 Ruby
from gem5.components.cachehierarchies.classic.private_l1_private_l2_cache_hierarchy import PrivateL1PrivateL2CacheHierarchy
from gem5.components.processors.simple_switchable_processor import SimpleSwitchableProcessor   
from gem5.isas import ISA   
from gem5.components.processors.cpu_types import CPUTypes   
  
from gem5.resources.resource import obtain_resource   
from gem5.simulate.simulator import Simulator   
from gem5.simulate.exit_event import ExitEvent   

from pathlib import Path
from gem5.resources.resource import CheckpointResource
from m5.objects import PimCtrl
from gem5.resources.resource import DiskImageResource



command = "m5 checkpoint; m5 readfile > /home/pim_test; echo 'Running Again!!!'; cd /home; ls -l;"  
  
# 修改 3: 移除对 MESI_TWO_LEVEL 的协议依赖检查
requires(   
    isa_required=ISA.ARM, 
)   
  
# 修改 4: 使用 Classic 缓存分级架构
cache_hierarchy = PrivateL1PrivateL2CacheHierarchy(   
    l1d_size="32KiB",   
    l1i_size="32KiB",   
    l2_size="256KiB"
)   
  
memory = SingleChannelDDR3_1600(size="2GiB")   
  
# 保持处理器配置不变
processor = SimpleSwitchableProcessor(   
    starting_core_type=CPUTypes.TIMING,   
    switch_core_type=CPUTypes.O3,         
    num_cores=2,  
    isa=ISA.ARM  
)   
    
board = ArmBoard(   
    clk_freq="3GHz",   
    processor=processor,   
    memory=memory,   
    cache_hierarchy=cache_hierarchy
)   


local_checkpoint = CheckpointResource(
    local_path="m5out/cpt.281146994577" 
)

board.pim_ctrl = PimCtrl(pio_addr=0x2FFF0000)
board.pim_ctrl.pio = cache_hierarchy.membus.mem_side_ports

board.set_kernel_disk_workload(   
    kernel=obtain_resource("arm64-linux-kernel-5.4.49"),         
    # disk_image=obtain_resource(resource_id="arm64-ubuntu-18.04-img"), 
    # disk_image=DiskImageResource("/home/fjc/.cache/gem5/arm64-ubuntu-18.04-img-1.0.0"),   
    disk_image=DiskImageResource(
        local_path="/home/fjc/.cache/gem5/arm64-ubuntu-18.04-img-1.0.0",
        root_partition="1" #得加这个去设置磁盘默认分区，小坑
    ),   
    bootloader=obtain_resource("arm64-bootloader-foundation"),   
    # checkpoint=local_checkpoint,
    readfile="/home/fjc/gem5/pim_api",
    readfile_contents=command,                          
)   


simulator = Simulator(   
    board=board,
    full_system=True,
    on_exit_event={   
        ExitEvent.EXIT : (func() for func in [lambda: print("Simulation finished successfully!")]),  
        ExitEvent.KERNEL_PANIC : (func() for func in [lambda: print("Kernel Panic Detected! Please check m5out/board.workload.dmesg")]), 
    },   
)   

print("Starting simulation from checkpoint using Classic Caches (Hack Mode)...")  
simulator.run()