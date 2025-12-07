from enum import Enum


class BankEnum(Enum):
    AXIS = 'axis'
    HDFC = 'hdfc'
    ICICI = 'icici'
    SBI = 'sbi'


class MergeStrategyEnum(Enum):
    AHEAD = 'ahead'
    BEHIND = 'behind'

