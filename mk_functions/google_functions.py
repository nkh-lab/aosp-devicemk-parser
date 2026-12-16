#
# Python implementation of some custom functions
#
# From:
#  - build/core/config.mk
#  - build/core/product_config.mk
#  - device/google/coral/utils.mk

from utils import utils
from utils import elog

# $(call match-word,w1,w2)
# checks if w1 == w2
# returns true or empty
def match_word(w1, w2):
    if w1 == w2:
        return "true"

    return ""

# $(call match-word-in-list,w,wlist)
# does an exact match of word w in word list wlist
# returns true or empty
def match_word_in_list(w, wlist):
    for i in wlist.split():
        if w == i:
            return "true"
    return ""

# $(call is-board-platform,bp)
# returns true or empty
def is_board_platform(bp):
    return match_word(bp, utils.get_build_var("TARGET_BOARD_PLATFORM"))


# $(call is-board-platform-in-list,bpl)
# returns true or empty
def is_board_platform_in_list(bpl):
    bp = utils.get_build_var("TARGET_BOARD_PLATFORM")

    return match_word_in_list(bp, bpl)


# $(call get-vendor-board-platforms,v)
# returns list of board platforms for vendor v
def get_vendor_board_platforms(v):

    return utils.get_build_var("{v}_BOARD_PLATFORMS".format(**locals()))

# $(call is-vendor-board-platform,vendor)
# returns true or empty
def is_vendor_board_platform(vendor):
    bp = utils.get_build_var("TARGET_BOARD_PLATFORM")

    return match_word_in_list(bp, get_vendor_board_platforms(vendor))

# $(call is-product-in-list,pl)
# returns true or empty
def is_product_in_list(tpl):
    tp = utils.get_build_var("TARGET_PRODUCT")

    return match_word_in_list(tp, tpl)

# $(call is-platform-sdk-version-at-least,version)
# returns true or empty
def is_platform_sdk_version_at_least(version):
    cur_version = utils.get_build_var("PLATFORM_SDK_VERSION")

    if cur_version >= version:
        return "true"

    return ""

# Return empty unless the board is QCOM
# define is-vendor-board-qcom
# $(if $(strip $(TARGET_BOARD_PLATFORM) $(QCOM_BOARD_PLATFORMS)),$(filter $(TARGET_BOARD_PLATFORM),$(QCOM_BOARD_PLATFORMS)),\
#   $(error both TARGET_BOARD_PLATFORM=$(TARGET_BOARD_PLATFORM) and QCOM_BOARD_PLATFORMS=$(QCOM_BOARD_PLATFORMS)))
# endef
def is_vendor_board_qcom(args):
    bp = utils.get_build_var("TARGET_BOARD_PLATFORM")
    qcom_bps = utils.get_build_var("QCOM_BOARD_PLATFORMS")

    if (bp + qcom_bps).strip() == "":
        # Make builds fail here, but for parsing purposes the condition is
        # treated as "false" and a warning is reported.
        elog.w("is-vendor-board-qcom: both TARGET_BOARD_PLATFORM and "
               "QCOM_BOARD_PLATFORMS are empty!")
        return ""

    return match_word_in_list(bp, qcom_bps)

# Return empty unless the board is in the list
# define is-board-platform-in-list2
# $(filter $(1),$(TARGET_BOARD_PLATFORM))
# endef
#
# Returns true or empty, like is-board-platform-in-list(), but with the
# arguments swapped, so the first argument is the list of boards.
def is_board_platform_in_list2(bpl):
    bp = utils.get_build_var("TARGET_BOARD_PLATFORM")

    return match_word_in_list(bp, bpl)

# Return empty unless the board matches
# define is-board-platform2
# $(filter $(1), $(TARGET_BOARD_PLATFORM))
# endef
#
# Returns true or empty, like is-board-platform(), but the build variable is
# treated as a list, so $(1) is checked against each of its words.
def is_board_platform2(bpl):
    bp = utils.get_build_var("TARGET_BOARD_PLATFORM")

    for b in bpl.split():
        if match_word_in_list(b, bp) == "true":
            return "true"

    return ""

# soong_config_get gets the value of the variable in the given Soong config
# namespace. If the namespace or variables does not exist, an
# empty string will be returned.
# $1 is the namespace, $2 is the variable name
# define soong_config_get
# $(SOONG_CONFIG_$(strip $1)_$(strip $2))
# endef
def soong_config_get(args):
    # $(call soong_config_get,namespace,variable)
    ns, _, name = args.partition(",")

    soong_config_var = "SOONG_CONFIG_{ns}_{name}".format(
        ns=ns.strip(), name=name.strip())

    return utils.get_build_var(soong_config_var)
