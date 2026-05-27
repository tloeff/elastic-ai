import cocotb
import pytest
import torch
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from cocotb.types import LogicArray

from pathlib import Path
import numpy as np

from elasticai.creator.testing.cocotb_runner import run_cocotb_sim_for_src_dir
#import elasticai.creator_plugins.windower as test_dut

#import elasticai.creator_plugins.adders as adders
#import elasticai.creator_plugins.multipliers as multipliers
# from elasticai.creator.arithmetic import (
#     FxpArithmetic,
#     FxpParams,
#     int_arithmetic,
#     int_converter,
# )
# from elasticai.creator.nn.fixed_point.math_operations import MathOperations
from elasticai.creator.testing import CocotbTestFixture, eai_testbench


# cocotb_settings = dict(
#     src_files=['shift_register.v'],
#     top_module_name='SHIFT_REGISTER',
#     cocotb_test_module='elasticai.creator_plugins.windower.tests.shift_register_tb',
#     path2src=Path(test_dut.__file__).parent / 'verilog',
#     params={"BITWIDTH": 8, "SAMPLES": 32}
# )


@cocotb.test()
@eai_testbench
async def shift_register(dut):
    period_clk = 5
    print(dir(dut))
    used_bitwidth = int(dut.BITWIDTH.value)
    used_adrwidth = int(dut.SAMPLES.value)
    data_in_array = [np.random.randint(low=0, high=2**used_bitwidth-1) for _ in range(used_adrwidth)]
    #data_in_array = [int(2**(used_bitwidth-1) * (1 + np.cos(2 * np.pi * idx / used_adrwidth))) for idx in range(used_adrwidth)]
    data_in_array = [val if val >= 0 else 0 for val in data_in_array]
    data_in_array = [2**used_bitwidth-1 if val >= 2**used_bitwidth-1 else val for val in data_in_array]
    print(data_in_array)

    dut.CLK_SYS.value = 0
    dut.RSTN.value = 0
    dut.EN.value = 0
    dut.DO_SHIFT.value = 0
    dut.DATA_IN.value = 0

    # Start clock and making reset
    cocotb.start_soon(Clock(dut.CLK_SYS, period_clk, unit='ns').start())
    for _ in range(8):
        await RisingEdge(dut.CLK_SYS)
    for idx in range(4):
        await RisingEdge(dut.CLK_SYS)
        dut.RSTN.value = idx % 2
        await RisingEdge(dut.CLK_SYS)
    dut.RSTN.value = 1
    for _ in range(2):
        await RisingEdge(dut.CLK_SYS)
    await FallingEdge(dut.CLK_SYS)

    # Set Trigger
    ite = 0
    dut.EN.value = 1
    assert dut.DVALID.value == 0
    for idx in range(3 * used_adrwidth):
        ite += 1
        await RisingEdge(dut.CLK_SYS)
        dut.DO_SHIFT.value = 1
        dut.DATA_IN.value = data_in_array[idx % used_adrwidth]
        await RisingEdge(dut.CLK_SYS)
        assert dut.DVALID.value == 0
        dut.DO_SHIFT.value = 0
        for _ in range(2):
            await RisingEdge(dut.CLK_SYS)
        if ite <= used_adrwidth:
            assert dut.DATA_OUT.value == 0
        else:
            assert dut.DATA_OUT.value == data_in_array[(ite-1) % used_adrwidth]
        assert dut.DVALID.value == 1


@pytest.mark.simulation
# @pytest.mark.parametrize("bitwidth", [4, 8, 12, 16])
# @pytest.mark.parametrize("is_signed", [True])
def test_shift_register(
    cocotb_test_fixture: CocotbTestFixture #, bitwidth: int, is_signed: bool
):
    cocotb_test_fixture.set_top_module_name("SHIFT_REGISTER")
    # cocotb_test_fixture.add_srcs_from_package(adders, "verilog/adder_*.v")
    #cocotb_test_fixture.run(params={"BITWIDTH": bitwidth}, defines={})
    cocotb_test_fixture.run(params={}, defines={})
