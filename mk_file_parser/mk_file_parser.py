import os
import re

from mk_functions import gnu_functions
from mk_functions import google_functions
from mk_functions import google_math_functions
from utils import utils
from utils import elog


class MkFileInclude:

    TYPE_INCLUDE = 0
    TYPE_INCLUDE_IF_EXIST = 1
    TYPE_INHERIT = 2
    TYPE_INHERIT_IF_EXISTS = 3

    PATTERN_TYPE = [
        # Keep order!
        # "include"/"-include" must start the line, otherwise flag arguments
        # with an "-I" prefix (e.g. "-I/usr/include") are taken for includes.
        [r"^\s*-include (.*)",                           TYPE_INCLUDE_IF_EXIST],
        [r"^\s*include (.*)",                            TYPE_INCLUDE],
        [r"\$\(call inherit-product,(.*)\)",             TYPE_INHERIT],
        [r"\$\(call inherit-product-if-exists,(.*)\)",   TYPE_INHERIT_IF_EXISTS]
    ]

    def __init__(self, name, type):
        self.name = name
        self.type = type


class MkFileCondition:
    TYPE_IFEQ = 0
    TYPE_IFNEQ = 1
    TYPE_ELSEIF = 2
    TYPE_ELSE = 3
    TYPE_ENDIF = 4
    TYPE_IFDEF = 5
    TYPE_IFNDEF = 6

    PATTERN_TYPE = [
        # Keep order!
        [r"else *(if.*\(.*\))",      TYPE_ELSEIF],
        [r"ifeq *\((.*)\)",          TYPE_IFEQ],
        [r"ifneq *\((.*)\)",         TYPE_IFNEQ],
        [r"ifdef (.*)",              TYPE_IFDEF],
        [r"ifndef (.*)",             TYPE_IFNDEF],
        [r"else",                    TYPE_ELSE],
        [r"endif",                   TYPE_ENDIF],
    ]

    def __init__(self, state):
        self.state = state


class MkFileParseError:

    def __init__(self):
        self.message = None


class MkFileParser:

    def __init__(self, file):
        self.file = file
        self.includes = []

        self._conditions = []
        self._local_path, name = os.path.split(file)
        self._android_dir_slash = utils.get_env_var("ANDROID_BUILD_TOP") + "/"

    def parse(self):
        ret_err_msg = None

        file_abs_path = self._android_dir_slash + self.file

        with open(file_abs_path) as f:
            for line in f.readlines():
                ret_err_msg = self._parse_line(line)
                if ret_err_msg is not None:
                    break

        return ret_err_msg

    def get_includes(self):

        return self.includes

    def _parse_line(self, line):
        ret_err = MkFileParseError()

        if self._is_comment(line) == True:
            return ret_err.message

        if self._is_condition(line, ret_err) == True:
            return ret_err.message

        if len(self._conditions) and self._conditions[-1].state == False:
            return ret_err.message

        if self._is_include(line, ret_err) == True:
            return ret_err.message

    def _is_comment(self, line):
        return line.strip().startswith("#")

    def _is_condition(self, line, o_err):

        for row in MkFileCondition.PATTERN_TYPE:
            if row[1] == MkFileCondition.TYPE_IFEQ or row[1] == MkFileCondition.TYPE_IFNEQ:
                p = re.compile(row[0])
                res = p.search(line)

                if res is not None:
                    cond_body = res.group(1)

                    cond_body = self._resolve_build_vars(cond_body)
                    cond_body = self._resolve_make_functions(cond_body)
                    #print("cond_body: {cond_body}".format(**locals()))

                    p = re.compile("(.*),(.*)")
                    res = p.search(cond_body)

                    if res is not None:
                        arg1 = res.group(1).strip()
                        arg2 = res.group(2).strip()

                        condition_state = False
                        if arg1 == arg2:
                            condition_state = True

                        if row[1] == MkFileCondition.TYPE_IFNEQ:
                            condition_state = not condition_state

                        self._conditions.append(
                            MkFileCondition(condition_state))
                        return True
            
            if row[1] == MkFileCondition.TYPE_IFDEF or row[1] == MkFileCondition.TYPE_IFNDEF:
                p = re.compile(row[0])
                res = p.search(line)

                if res is not None:
                    build_var_name = res.group(1)
                    build_var_value = utils.get_build_var(build_var_name)

                    condition_state = False
                    if build_var_value:
                        condition_state = True

                    if row[1] == MkFileCondition.TYPE_IFNDEF:
                        condition_state = not condition_state

                    self._conditions.append(
                        MkFileCondition(condition_state))
                    return True

            if row[1] == MkFileCondition.TYPE_ELSEIF:
                p = re.compile(row[0])
                res = p.search(line)

                if res is not None:
                    else_state = not self._conditions[-1].state
                    self._conditions.pop()
                    if (else_state == False):
                        self._conditions.append(MkFileCondition(else_state))
                        return True
                    else:
                        return self._is_condition(res.group(1), o_err)

            if row[1] == MkFileCondition.TYPE_ELSE:
                p = re.compile(row[0])
                res = p.search(line)

                if res is not None:
                    else_state = not self._conditions[-1].state
                    self._conditions.pop()
                    self._conditions.append(MkFileCondition(else_state))
                    return True

            if row[1] == MkFileCondition.TYPE_ENDIF:
                p = re.compile(row[0])
                res = p.search(line)

                if res is not None:
                    if len(self._conditions):
                        self._conditions.pop()
                    return True

        return False

    def _is_include(self, line, o_err):

        for row in MkFileInclude.PATTERN_TYPE:
            p = re.compile(row[0])
            res = p.search(line)

            if res is not None:
                include_path = self._resolve_build_vars(
                    res.group(1).strip().rstrip())

                for i in self._intellisense_include_path(include_path):
                    self.includes.append(MkFileInclude(i, row[1]))
                return True

        return False

    def _resolve_build_vars(self, line):
        p_build_var = re.compile(r"\$\(([A-Za-z0-9_]*)\)")

        while True:
            res = p_build_var.search(line)

            if res is not None:
                found_match = res.group(0)
                build_var_name = res.group(1)

                if build_var_name == "LOCAL_PATH":
                    build_var_value = self._local_path
                else:
                    build_var_value = utils.get_build_var(build_var_name)
                line = line.replace(found_match, build_var_value)
            else:
                break

        return line

    def _resolve_make_functions(self, line):
        # Resolves a two arguments make functions and custom functions:
        #   $(filter a,b)
        #   $(call some-function,arg1,arg2)
        # Only the supported ones are resolved, everything else is left as is
        # and a warning is reported for unknown custom functions.
        # Function arguments are resolved first, so nested calls like
        #   $(call math_gt_or_eq,$(call math_max,1,2),3)
        # are supported.

        p_function = re.compile(r"\$\(([a-z-]+) ")
        resolved = ""
        pos = 0

        while True:
            res = p_function.search(line, pos)

            if res is None:
                return resolved + line[pos:]

            resolved = resolved + line[pos:res.start()]

            args_end = self._find_matching_paren(line, res.end())

            if args_end is None:
                # No closing parenthesis, nothing to resolve
                return resolved + line[res.start():]

            # Resolve nested calls in arguments first
            args = self._resolve_make_functions(line[res.end():args_end])

            resolved = resolved + self._call_function(res.group(1), args)
            pos = args_end + 1

    def _find_matching_paren(self, line, start):
        # Returns a position of the parenthesis matching the one that opens
        # right before "start", or None if it is not found.
        depth = 1

        for pos in range(start, len(line)):
            if line[pos] == "(":
                depth = depth + 1
            elif line[pos] == ")":
                depth = depth - 1
                if depth == 0:
                    return pos

        return None

    def _call_function(self, name, args):
        # Calls a two arguments make function or a custom one.
        # Arguments are passed as they are comma separated, for example:
        #   "filter", "test1,test1"
        #   "call", "some-function,arg1,arg2"
        if name.strip() == "call":
            return self._call_custom_function(args)

        function = getattr(gnu_functions, name.replace("-", "_"), None)

        if function is None:
            # Not implemented, leave the function call as is
            return "$({name} {args})".format(**locals())

        arg1, _, arg2 = args.partition(",")

        return function(arg1, arg2)

    def _call_custom_function(self, func_args):
        # Resolves custom function call, where "func_args" is everything
        # between "$(call " and ")" — a comma separated function name and
        # arguments, for example:
        #   "inherit-product,device/generic/car/car.mk"
        #   "is-board-platform-in-list,PLATFORM1 PLATFORM2"
        #   "is-platform-sdk-version-at-least,31"
        name, _, args = func_args.partition(",")

        name = name.strip().replace("-", "_")

        for module in (google_functions, google_math_functions):
            function = getattr(module, name, None)

            if function is not None:
                return function(args.strip())

        # Not implemented, leave the call as is
        elog.w("Custom function: \"{name}\" not specified!".format(**locals()))

        return "$(call {func_args})".format(**locals())

    def _intellisense_include_path(self, found_include):
        includes = []
        # Do relative path if it is absolute
        rel_path = self._do_relative_path(found_include)

        if "*" in rel_path:
            path, name = os.path.split(rel_path)
            for i in os.popen("find {path} -name {name}".format(**locals())).read().splitlines():
                includes.append(i)
        else:
            includes.append(rel_path)

        return includes

    def _do_relative_path(self, path):
        return path.replace(self._android_dir_slash, "")
