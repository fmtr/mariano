import textwrap
from gremlin_python.process.traversal import Bytecode, P, T, Pop, Order, Scope
from itertools import chain
UNDERSCORES = {'in', 'as','not','is'}


def to_python(instructions):
    if getattr(instructions, 'bytecode', None) or getattr(instructions, 'step_instructions', None):
        if getattr(instructions, 'bytecode', None):
            instructions = instructions.bytecode.step_instructions
        else:
            instructions = instructions.step_instructions

        return '.'.join([to_python(i) for i in instructions])

    if instructions==[]:
        return '[]'
    if type(instructions) in {P,Pop, Order, Scope, int, bool}:
        return str(instructions)

    command, args = instructions[0], instructions[1:]
    command = f'{command}{"_"*(command in UNDERSCORES)}'
    if command == 'V':
        command = 'g.V'


    if type(args) is not str:
        new_args=[]
        for arg in args:
            if type(arg) is str:
                new_args.append(repr(arg))
            elif type(arg) is P:
                p_args=[(pa) for pa in [arg.other,arg.value] if pa]
                p_args=[repr(pa) for pa in p_args]
                p_args=', '.join(p_args)
                new_args.append(f'P.{arg.operator}({p_args})')
            elif type(arg) is list and not arg:
                new_args.append('[]')
            elif type(arg) in {Pop, Order, Scope, int, bool}:
                new_args.append(str(arg))
            else:
                new_args.append(f'x.{to_python(arg)}')
        args = ',\n'.join(new_args)
        args = textwrap.indent(args, '    ')
    return f'{command}(\n{args}\n)' if args else f'{command}()'

def flatten_instructions(ins):

    if getattr(ins, 'bytecode', None) or getattr(ins, 'step_instructions',
                                                 None):
        if getattr(ins, 'bytecode', None):
            return flatten_instructions(ins.bytecode.step_instructions)
        else:
            return flatten_instructions(ins.step_instructions)

    if type(ins) is str:
        return ins
    elif ins == []:
        return ins
    elif isinstance(ins[0], list):
        return flatten_instructions(ins[0]) + flatten_instructions(ins[1:])

    return ins[:1] + flatten_instructions(ins[1:])


