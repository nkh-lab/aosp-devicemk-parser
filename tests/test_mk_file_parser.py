from mk_file_parser.mk_file_parser import *
from utils import elog


def mocked_get_env_var(name):
    ret = ""

    if name == "ANDROID_BUILD_TOP":
        ret = os.getcwd()

    return ret


def mocked_get_build_var_for_test_conditions_parsing(name):
    ret = ""

    if name == "DEFINED_VAR":
        ret = "1"

    return ret


def assert_wrong_include(include):
    if "/NOK" in include:
        return False
    else:
        return True


def test_conditions_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)
    mocker.patch('utils.utils.get_build_var', mocked_get_build_var_for_test_conditions_parsing)

    EXPECTED_OK_INCLUDES = 13

    mk_f = MkFileParser("tests/data/TestConditions.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        assert len(mk_f.get_includes()) == EXPECTED_OK_INCLUDES

        for i in mk_f.get_includes():
            assert assert_wrong_include(i.name)


def test_gnu_functions_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)

    EXPECTED_OK_INCLUDES = 3

    mk_f = MkFileParser("tests/data/TestGnuFunctions.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        assert len(mk_f.get_includes()) == EXPECTED_OK_INCLUDES

        for i in mk_f.get_includes():
            assert assert_wrong_include(i.name)


def mocked_get_build_var_for_test_google_functions_parsing(name):

    elog.d(name)

    if name == "TEST_BOARD_PLATFORM_LIST":
        return "PLATFORM1 PLATFORM2 PLATFORM3"

    if name == "TEST_VENDOR_BOARD_PLATFORMS":
        return "PLATFORM2 PLATFORM3"

    if name == "TARGET_BOARD_PLATFORM":
        return "PLATFORM3"

    if name == "TARGET_PRODUCT":
        return "PRODUCT1"

    if name == "PLATFORM_SDK_VERSION":
        return "32"

    return ""


def test_google_functions_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)
    mocker.patch('utils.utils.get_build_var', mocked_get_build_var_for_test_google_functions_parsing)

    EXPECTED_OK_INCLUDES = 10

    mk_f = MkFileParser("tests/data/TestGoogleFunctions.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        assert len(mk_f.get_includes()) == EXPECTED_OK_INCLUDES

        for i in mk_f.get_includes():
            assert assert_wrong_include(i.name)


def mocked_get_build_var_for_test_vendor_board_qcom_parsing(name):

    elog.d(name)

    if name == "TARGET_BOARD_PLATFORM":
        return "PLATFORM2"

    if name == "QCOM_BOARD_PLATFORMS":
        return "PLATFORM1 PLATFORM2 PLATFORM3"

    return ""


def test_vendor_board_qcom_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)
    mocker.patch('utils.utils.get_build_var', mocked_get_build_var_for_test_vendor_board_qcom_parsing)

    EXPECTED_OK_INCLUDES = 4

    mk_f = MkFileParser("tests/data/TestVendorBoardQcom.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        includes = [i.name for i in mk_f.get_includes()]

        assert len(includes) == EXPECTED_OK_INCLUDES

        for i in includes:
            assert assert_wrong_include(i)


def mocked_get_build_var_for_test_board_platform_in_list2_parsing(name):

    elog.d(name)

    if name == "TARGET_BOARD_PLATFORM":
        return "PLATFORM2"

    if name == "TEST_BOARD_PLATFORM_LIST":
        return "PLATFORM1 PLATFORM2 PLATFORM3"

    if name == "TEST_OTHER_BOARD_PLATFORM_LIST":
        return "PLATFORM1 PLATFORM3"

    return ""


def test_board_platform_in_list2_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)
    mocker.patch('utils.utils.get_build_var', mocked_get_build_var_for_test_board_platform_in_list2_parsing)

    EXPECTED_OK_INCLUDES = 6

    mk_f = MkFileParser("tests/data/TestBoardPlatformInList2.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        includes = [i.name for i in mk_f.get_includes()]

        assert len(includes) == EXPECTED_OK_INCLUDES

        for i in includes:
            assert assert_wrong_include(i)


def mocked_get_build_var_for_test_board_platform2_and_soong_config_parsing(name):

    elog.d(name)

    if name == "TARGET_BOARD_PLATFORM":
        return "PLATFORM2"

    if name == "SOONG_CONFIG_test_ns_test_var":
        return "CONFIG_VALUE"

    return ""


def test_board_platform2_and_soong_config_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)
    mocker.patch('utils.utils.get_build_var', mocked_get_build_var_for_test_board_platform2_and_soong_config_parsing)

    EXPECTED_OK_INCLUDES = 6

    mk_f = MkFileParser("tests/data/TestBoardPlatform2AndSoongConfig.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        includes = [i.name for i in mk_f.get_includes()]

        assert len(includes) == EXPECTED_OK_INCLUDES

        for i in includes:
            assert assert_wrong_include(i)


def mocked_get_build_var_for_test_google_math_functions_parsing(name):

    elog.d(name)

    if name == "TEST_SHIPPING_API_LEVEL":
        return "36"

    if name == "TEST_OLD_SHIPPING_API_LEVEL":
        return "29"

    return ""


def test_google_math_functions_parsing(mocker):

    mocker.patch('utils.utils.get_env_var', mocked_get_env_var)
    mocker.patch('utils.utils.get_build_var', mocked_get_build_var_for_test_google_math_functions_parsing)

    EXPECTED_OK_INCLUDES = 10

    mk_f = MkFileParser("tests/data/TestGoogleMathFunctions.mk")

    err_msg = mk_f.parse()

    assert err_msg is None

    if err_msg is None:
        includes = [i.name for i in mk_f.get_includes()]

        assert len(includes) == EXPECTED_OK_INCLUDES

        for i in includes:
            assert assert_wrong_include(i)
