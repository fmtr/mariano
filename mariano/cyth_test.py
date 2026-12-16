# cython: language_level=3
import cython
from cython.parallel import *
import attr
import typing

#import pandas as pd
#cython.cimport_module('pandas')

#pd.DataFrame([1,2,3])
#import numpy as np

@cython.cfunc
@cython.nogil
def _func(i: cython.int) -> cython.int:
    #i: cython.int=0
    #l: cython.array[cython.int]
    #test = np.ones(3)
    for i in prange(40):
        (i)#i+=1
    return i+10
    #return cython.array(i,i)

class A:
    pass
    if cython.compiled:
        print("Yep, I'm compiled.")
    else:
        print("Just a lowly interpreted script.")







@attr.s
class B:
    #a: cython.double = attr.ib(convert=cython.double)
    a: cython.int = attr.ib()
    pass
    if cython.compiled:
        print("Yep, I'm compiled.")
    else:
        print("Just a lowly interpreted script.")

    def __attrs_post_init__(self):
        i: cython.int=1
        print(f'b is {i}, {type(i)}')
        # r=list(range(20))
        # for i in r:
        #     print(i, type(i))

        if cython.compiled:
            print("Yep, I'm compiled.")
        else:
            print("Just a lowly interpreted script.")


B(1)
print(_func(1))