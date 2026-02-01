from m5.params import *
from m5.objects.Device import BasicPioDevice

class PimCtrl(BasicPioDevice):
    type = 'PimCtrl'
    cxx_header = "dev/pim_ctrl/pim_ctrl.hh"
    cxx_class = "gem5::PimCtrl"
    #表示设备占用的内存大小
    pio_size = Param.Addr(0x10000, "Device window size")