import textwrap

UNDERSCORES = {'in', }


def to_python(instructions):
    if getattr(instructions, 'bytecode', None) or getattr(instructions, 'step_instructions', None):
        if getattr(instructions, 'bytecode', None):
            instructions = instructions.bytecode.step_instructions
        else:
            instructions = instructions.step_instructions

        return '.'.join([to_python(i) for i in instructions])

    command, args = instructions[0], instructions[1:]
    command = f'{command}{"_"*(command in UNDERSCORES)}'
    if command == 'V':
        command = 'g.V'

    if type(args) is not str:
        args = [repr(arg) if type(arg) is str else f'x.{to_python(arg)}' for arg in args]
        args = ',\n'.join(args)
        args = textwrap.indent(args, '    ')
    return f'{command}(\n{args}\n)' if args else f'{command}()'
