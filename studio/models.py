from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Protocol

RES=Path(__file__).resolve().parent/'resources'
METHODS={'px_fast':'PX5 fast','px_scalar':'PX5 scalar','auto':'Automatic • verified smallest',
         'shuffle':'Native shuffle • lossless','columns':'Native columns • lossless',
         'native':'Native rows • lossless','v4_scalar':'PHYC v4 scalar','v4_geo':'PHYC v4 geometric','mxb1':'MXB1 • signed strict (80001)'}
TOLS=['0.01','0.1','0.5','1','5']
GROUPS=['Electrons','Muons','Photons','Jets']

@dataclass(frozen=True)
class Scope:
    start:int=0
    count:int=64
    groups:str='1111'
    block:int=64
    tol:str='1'
    factor:str='1.01'
    slope:str='0.001'

    def __post_init__(self):
        if not (0<=self.start and 1<=self.count<=1000 and 1<=self.block<=64
                and self.tol in TOLS and len(self.groups)==4 and '1' in self.groups
                and set(self.groups)<=set('01') and 1<Fraction(self.factor)<=Fraction('1.01')
                and 0<Fraction(self.slope)<=Fraction('0.001')):
            raise ValueError('Invalid range, collections or physical caps')

    def guarantees(self):
        from physcompress.verify_massive import Guarantees
        return Guarantees(Fraction(self.tol)/100,Fraction(self.factor),*([Fraction(self.slope)]*2))

class Backend(Protocol):
    def run(self,request:dict,progress)->dict: ...
