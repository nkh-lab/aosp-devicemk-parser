#
# Python implementation of some google custom math functions
#
# from build/make/common/math.mk
#
# Supported values are non-negative integers, like in math.mk:
#   "0", "1", "17", "202505" - OK
#   "-1", "007", "1 2", ""    - error, a warning is reported
#

from utils import elog


def _get_numbers(function, args):
    # Custom functions receive all of their arguments as a single string,
    # for "$(call math_max,1,2)" it is "1,2"
    numbers = [a.strip() for a in args.split(",")]

    if len(numbers) != 2:
        elog.w("{function}: two arguments expected (got \"{args}\")".format(
            **locals()))
        return None

    for n in numbers:
        if n.isdigit() == False:
            elog.w("{function}: only non-negative integers are supported "
                   "(not \"{n}\")".format(**locals()))
            return None

    return numbers


# define math_gt_or_eq
# $(if $(filter $(1),$(call math_max,$(1),$(2))),true)
# endef
#
# Returns true if $1 >= $2, otherwise returns empty.
def math_gt_or_eq(args):
    numbers = _get_numbers("math_gt_or_eq", args)

    if numbers is None:
        return ""

    if int(numbers[0]) >= int(numbers[1]):
        return "true"

    return ""


# Returns the greater of $1 or $2.
# If $1 or $2 is not a positive integer, then an error is generated.
# define math_max
# $(strip \
#   $(if $(filter truetrue,$(call math_is_number_in_100,$(1))$(call math_is_number_in_100,$(2))),\
#     $(lastword $(filter $(1) $(2),$(__MATH_NUMBERS))),\
#     $(if $(filter 1,$(call _math_ext_comp,$(1),$(2))),$(1),$(2))))
# endef
def math_max(args):
    numbers = _get_numbers("math_max", args)

    if numbers is None:
        return ""

    if int(numbers[0]) >= int(numbers[1]):
        return numbers[0]

    return numbers[1]
