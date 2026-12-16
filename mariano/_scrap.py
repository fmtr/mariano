import shutil, os
from os import chdir as cd
from pathlib import Path

CMAKE_PATH = Path(${...}['ProgramFiles']) / 'CMake/bin/cmake.exe'
MSBUILD_PATH = Path(${...}['ProgramFiles(x86)']) / 'MSBuild/14.0/Bin/MSBuild.exe'
TEMP_DIR = Path($TEMP)

class BuilderInstaller(object):
    GIT = 'git'
    PYPI = 'pypi'

    CLONE_SOURCE = GIT

    name = 'package'
    repo_uri = None
    submodule_update = True
    tag = None
    setup_py_subdir = None
    patch_path = None

    WORK_DIR = None

    def setup(self):

        self_path = os.path.abspath(__file__)
        self.patch_path = (Path(self_path).parent / self.name).with_suffix('.patch')

        self.WORK_DIR = TEMP_DIR / self.name

        for method in [
            self.setup_workdir,
            self.set_env,
            self.clone,
            self.patch,
            self.build,
            self.setup_py,
            self.teardown_workdir
        ]:
            method()
            if self.WORK_DIR.exists():
                cd(self.WORK_DIR)

    def set_env(self):

        pass

    def setup_workdir(self):

        self.teardown_workdir()
        self.WORK_DIR.mkdir(parents=True, exist_ok=True)

    def teardown_workdir(self):
        cd('/')
        if self.WORK_DIR.exists():
            # self.WORK_DIR.rmdir()
            # shutil.rmtree(str(self.WORK_DIR), ignore_errors=True)
            rd / q / s @ (self.WORK_DIR)

    def clone(self):

        if self.CLONE_SOURCE == BuilderInstaller.GIT:
            self.clone_git()
        elif self.CLONE_SOURCE == BuilderInstaller.PYPI:
            self.clone_pypi()

    def clone_git(self):

        git
        clone - -depth = 1 - -branch @ (self.tag) @ (self.repo_uri) @ (self.WORK_DIR)
        if self.submodule_update:
            git
            submodule
            init
            git
            submodule
            update

    def clone_pypi(self):

        pip
        download
        f'{self.name}=={self.tag}'

    def patch(self):

        if self.patch_path.exists():
            git
            apply @ (self.patch_path) - p0

    def build(self):

        pass

    def setup_py(self):

        if self.setup_py_subdir:
            cd(self.setup_py_subdir)
        python
        setup.py
        install


class BuilderInstallerSanic(BuilderInstaller):
    name = 'sanic'
    repo_uri = 'https://github.com/channelcat/sanic.git'
    tag = '0.7.0'

    def set_env(self):
        $SANIC_NO_UVLOOP = 'true'


class BuilderInstallerXG(BuilderInstaller):
    name = 'xgboost'
    repo_uri = 'https://github.com/dmlc/xgboost.git'
    tag = 'v0.60'
    setup_py_subdir = 'python-package'

    def build(self):
        build_dir = self.WORK_DIR / 'build'
        build_dir.mkdir()
        cd(build_dir)

        @(CMAKE_PATH)

        ..

        @('-G' + 'Visual Studio 14 2015 Win64')
        @(MSBUILD_PATH)

        / t: Clean, Rebuild / p: Configuration = Release
        xgboost.sln

        win_x64_dir = self.WORK_DIR / 'windows/x64/Release'
        win_x64_dir.mkdir(parents=True, exist_ok=False)

        dll_path = next(self.WORK_DIR.glob('**/libxgboost.dll'))
        shutil.copy(dll_path, win_x64_dir)


# 'https://github.com/channelcat/sanic.git'
bi = BuilderInstallerXG()
bi.setup()
