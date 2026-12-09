
import argparse
import os
import sys
import time

# Locals imports
from mk_file_parser.mk_file_parser import *
from output_builders import puml_builder
from output_builders import text_builder
from utils import elog
from utils import utils


class MkFile:

    def __init__(self, name, exists=False, includes=None):
        self.name = name
        self.exists = exists
        self.includes = includes


def is_file_in_work(file, to_parse, parsed):
    if file in to_parse:
        return True
    else:
        for f in parsed:
            if f.name == file:
                return True
    return False


def parse():
    files = []
    files_to_parse = []

    android_dir = utils.get_env_var("ANDROID_BUILD_TOP")

    if android_dir == "":
        print("Error: The script must be run from Android setup environment!")
        print("       Do environment setup, lunch device and then run the script!")
        return None

    wd = os.getcwd()
    os.chdir(android_dir)

    device_mk = get_device_mk()

    if device_mk != "":
        predefined_mks = get_predefined_mks()

        files_to_parse.append(device_mk)

        for m in predefined_mks:
            if is_file_in_work(m, files_to_parse, files) == False:
                files_to_parse.append(m)

        while len(files_to_parse):
            f = files_to_parse.pop(0)

            if os.path.exists(f):
                print(f)
                mk_file = MkFileParser(f)
                err_msg = mk_file.parse()

                if err_msg is None:
                    includes = mk_file.get_includes()
                    files.append(MkFile(f, True, includes))
                    for i in includes:
                        if is_file_in_work(i.name, files_to_parse, files) == False:
                            files_to_parse.append(i.name)
            else:
                files.append(MkFile(f))

        os.chdir(wd)

    return files


def get_device_mk():
    target_product = utils.get_build_var("TARGET_PRODUCT")

    return os.popen("find device -name {target_product}.mk".format(**locals())).read().rstrip()


def get_predefined_mks()-> list[str]:
    predefined_mks_names = ("AndroidBoard.mk", "AndroidProducts.mk", "BoardConfig.mk",)
    predefined_mks = []

    product_device = utils.get_build_var("PRODUCT_DEVICE")

    product_device_folders = os.popen(
        "find device -name {product_device}".format(**locals())).read().rstrip()

    if product_device_folders == "":
        product_device_folders = os.popen(
            "find vendor -name {product_device}".format(**locals())).read().rstrip()

    for m in predefined_mks_names:
        board_config = m
        for d in product_device_folders.splitlines():
            board_config = d + "/" + board_config
            if os.path.exists(board_config):
                predefined_mks.append(board_config)
                break
    return predefined_mks


def time_spent_report(start_time):
    delta_sec = time.time() - start_time

    m = int(delta_sec // 60)
    s = int(delta_sec % 60)

    return "{m}m {s}s".format(**locals())


def main():
    arg_parser = argparse.ArgumentParser(
        description="Parse AOSP mk files dependencies for lunch target.")
    arg_parser.add_argument("--puml", nargs='?', const="",
                            help="optional parameter to specify a file to save the output in PUML format, if omitted, the output will be saved in the working directory")
    arg_parser.add_argument("--text", nargs='?', const="",
                            help="optional parameter to save the output in text format and specify its file, if file not specified, the output will be saved in the working directory")

    args = arg_parser.parse_args(sys.argv[1:])

    print("Parsing make files dependencies...")
    start_time = time.time()
    files = parse()
    time_spent = time_spent_report(start_time)

    if files is None:
        return
    elif len(files):
        print("============================================")
        print("Parsed files: {}, Warnings: {}, Time spent: {}".format(
            len(files), elog.w.count, time_spent))
        print("Generated output:")

        if args.puml is not None and args.puml != "":
            puml_output_file = args.puml
        else:
            path, name = os.path.split(files[0].name)
            puml_output_file = os.path.abspath(
                "./" + name.replace(".mk", ".puml"))

        puml_builder.build(puml_output_file, files)
        print("PUML: {puml_output_file}".format(**locals()))

        if args.text is not None:
            if args.text != "":
                text_output_file = os.path.abspath(args.text)
            else:
                path, name = os.path.split(files[0].name)
                text_output_file = os.path.abspath(
                    "./" + name.replace(".mk", ".txt"))

            text_builder.build(text_output_file, files)
            print("Text: {text_output_file}".format(**locals()))

    else:
        elog.e("Parsing failed!")


if __name__ == "__main__":
    main()
