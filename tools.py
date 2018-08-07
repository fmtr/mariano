import textwrap
from gremlin_python.process.traversal import Bytecode, P, T

UNDERSCORES = {'in', 'as','not'}


def to_python(instructions):
    if getattr(instructions, 'bytecode', None) or getattr(instructions, 'step_instructions', None):
        if getattr(instructions, 'bytecode', None):
            instructions = instructions.bytecode.step_instructions
        else:
            instructions = instructions.step_instructions

        return '.'.join([to_python(i) for i in instructions])

    if instructions==[]:
        return '[]'
    if type(instructions) is P:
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
                new_args.append(f'P.{arg.operator}({repr(arg.other)}, {repr(arg.value)})')
            elif type(arg) is list and not arg:
                new_args.append('[]')
            else:
                new_args.append(f'x.{to_python(arg)}')
        args = ',\n'.join(new_args)
        args = textwrap.indent(args, '    ')
    return f'{command}(\n{args}\n)' if args else f'{command}()'
