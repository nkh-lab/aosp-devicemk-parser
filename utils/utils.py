import os
import subprocess

from utils import elog


def get_env_var(name):
    cached_value = get_env_var.dict.get(name)
    if cached_value is None:
        value = os.popen("echo ${name}".format(**locals())).read().rstrip()
        get_env_var.dict[name] = value
        # print("name: {name}, value: {value}".format(**locals()))
        return value
    return cached_value


get_env_var.dict = {}


# get_build_var may fail intermittently, for example when its bazel
# module-finder hits a stale sandbox cache:
#   Could not create module-finder: finder encountered N errors: ...
# A retry usually succeeds, so failing the whole parsing run because of
# that is not worth it.
GET_BUILD_VAR_ATTEMPTS = 3


def get_build_var(name):
    cached_value = get_build_var.dict.get(name)
    if cached_value is None:
        value = None

        for attempt in range(GET_BUILD_VAR_ATTEMPTS):
            try:
                with open(os.devnull, 'w') as DEVNULL:
                    value = subprocess.check_output(
                        ["get_build_var", name], text=True,
                        stderr=DEVNULL).rstrip()
                break
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                if attempt == GET_BUILD_VAR_ATTEMPTS - 1:
                    # Treat as unset, like "get_build_var" does for a variable
                    # that is not defined for the current build config.
                    elog.w("get_build_var \"{name}\" failed after "
                           "{attempts} attempts, assuming it is empty".format(
                               name=name, attempts=GET_BUILD_VAR_ATTEMPTS))
                    value = ""

        get_build_var.dict[name] = value
        # Debug
        #print("name: {name}, value: {value}".format(**locals()))
        return value
    return cached_value


get_build_var.dict = {}
