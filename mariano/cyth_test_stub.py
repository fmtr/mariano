COMPILE = True

if COMPILE:
    import pyximport

    pyximport.install(
        pyimport=True,
        load_py_module_on_import_failure=True
    )

from mariano import cyth_test
