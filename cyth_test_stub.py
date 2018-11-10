COMPILE = True

if COMPILE:
    import pyximport

    pyximport.install(
        pyimport=True,
        load_py_module_on_import_failure=True
    )

import cyth_test
